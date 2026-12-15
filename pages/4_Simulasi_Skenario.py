"""Validasi numerik, sensitivitas derajat polinomial, dan uji keterbatasan ekstrapolasi."""

from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from core.calculus import (
    compare_methods,
    compute_analytical_integral,
    compute_numeric_integrals,
    convert_integral_units,
)
from core.fitting import evaluate_polynomial, fit_polynomial
from core.plotting import build_comparison_bar_chart, build_extrapolation_chart
from core.state_manager import get_active_state, validate_dataset
from core.ui import render_editorial_card, render_page_header

state = get_active_state()
is_valid, status_msg = validate_dataset(state.df)

render_page_header(
    "Validasi & Simulasi",
    "Bandingkan integral analitis dengan metode numerik, uji sensitivitas derajat, dan kaji keterbatasan model.",
)

if not is_valid:
    st.error(status_msg)
    st.info("Muat atau perbaiki dataset di halaman 1 · Data terlebih dahulu.")
    st.stop()

t_obs = state.df["waktu"].to_numpy(dtype=float)
b_obs = state.df["bandwidth"].to_numpy(dtype=float)
a_val, b_val = state.domain_a, state.domain_b
degree = state.poly_degree

fit_res = fit_polynomial(t_obs, b_obs, degree=degree)
analytical_res = compute_analytical_integral(fit_res.coefficients, a=a_val, b=b_val)
numeric_res = compute_numeric_integrals(t_obs, b_obs, a=a_val, b=b_val)
comp = compare_methods(
    analytical_res.value_raw, numeric_res.trapezoid_raw, numeric_res.simpson_raw
)

u_ana = convert_integral_units(comp.analytical_raw, state.time_unit, state.rate_unit)
u_trap = convert_integral_units(comp.trapezoid_raw, state.time_unit, state.rate_unit)
u_simp = convert_integral_units(comp.simpson_raw, state.time_unit, state.rate_unit)

c1, c2, c3 = st.columns(3, gap="medium")
with c1:
    render_editorial_card(
        label="Analitis (acuan)",
        value=f"{u_ana.megabytes:,.2f} MB",
        subtitle=f"Polinomial derajat d = {degree} · [{a_val:g}, {b_val:g}] {state.time_unit}",
        tone="sage",
    )
with c2:
    render_editorial_card(
        label="Trapesium",
        value=f"{u_trap.megabytes:,.2f} MB",
        subtitle=f"Galat relatif {comp.trapezoid_rel_error_pct:.3f}%",
        tone="stone",
    )
with c3:
    render_editorial_card(
        label="Simpson",
        value=f"{u_simp.megabytes:,.2f} MB",
        subtitle=f"Galat relatif {comp.simpson_rel_error_pct:.3f}%",
        tone="peach",
    )

st.write("")
view_mode = st.segmented_control(
    "Sub-tampilan validasi",
    options=["Perbandingan", "Sensitivitas derajat", "Keterbatasan model"],
    default="Perbandingan",
    label_visibility="collapsed",
)
if view_mode is None:
    view_mode = "Perbandingan"

st.write("")

if view_mode == "Perbandingan":
    col_chart, col_tbl = st.columns([1.25, 1], gap="medium")
    with col_chart:
        with st.container(border=True):
            st.subheader("Total transfer data per metode (MB)")
            bar_fig = build_comparison_bar_chart(
                u_ana.megabytes, u_trap.megabytes, u_simp.megabytes, show_title=False
            )
            st.plotly_chart(bar_fig, width="stretch")

    with col_tbl:
        with st.container(border=True):
            st.subheader("Tabel ringkas")
            comp_df = pd.DataFrame(
                [
                    {
                        "Metode": f"Analitis (d={degree})",
                        "Nilai (MB)": round(u_ana.megabytes, 2),
                        "Selisih": 0.00,
                        "Galat": "0.000%",
                    },
                    {
                        "Metode": "Trapesium",
                        "Nilai (MB)": round(u_trap.megabytes, 2),
                        "Selisih": round(u_trap.megabytes - u_ana.megabytes, 2),
                        "Galat": f"{comp.trapezoid_rel_error_pct:.3f}%",
                    },
                    {
                        "Metode": "Simpson",
                        "Nilai (MB)": round(u_simp.megabytes, 2),
                        "Selisih": round(u_simp.megabytes - u_ana.megabytes, 2),
                        "Galat": f"{comp.simpson_rel_error_pct:.3f}%",
                    },
                ]
            )
            st.dataframe(comp_df, width="stretch", hide_index=True)
            st.caption(
                f"Integrasi numerik dihitung dari {numeric_res.n_points_used} titik data diskrit "
                f"pada selang [{a_val:g}, {b_val:g}] {state.time_unit}. Galat relatif diukur terhadap hasil analitis."
            )

elif view_mode == "Sensitivitas derajat":
    with st.container(border=True):
        st.subheader("Evaluasi Derajat Polinomial (R², RMSE, dan Total Analitis)")
        max_deg = max(1, min(6, len(t_obs) - 1))
        deg_rows = []
        for d in range(1, max_deg + 1):
            res_d = fit_polynomial(t_obs, b_obs, degree=d)
            ana_d = compute_analytical_integral(res_d.coefficients, a=a_val, b=b_val)
            conv_d = convert_integral_units(
                ana_d.value_raw, state.time_unit, state.rate_unit
            )
            deg_rows.append(
                {
                    "Derajat (d)": d,
                    "R²": round(res_d.r_squared, 5),
                    f"RMSE ({state.rate_unit})": round(res_d.rmse, 4),
                    "Total Analitis (MB)": round(conv_d.megabytes, 2),
                }
            )
        st.dataframe(pd.DataFrame(deg_rows), width="stretch", hide_index=True)
        st.caption(
            "Derajat yang lebih tinggi selalu menurunkan RMSE pada titik sampel, tetapi berisiko menimbulkan osilasi berlebih di luar titik observasi."
        )

else:
    with st.container(border=True):
        st.subheader("Uji Ekstrapolasi di Luar Domain Pengamatan")
        max_deg = max(1, min(6, len(t_obs) - 1))
        span = float(t_obs.max() - t_obs.min())
        default_extra = max(1.0, round(span * 0.25, 2))

        ex_c1, ex_c2 = st.columns(2, gap="medium")
        extrap_degree = ex_c1.slider(
            "Derajat polinomial uji",
            min_value=1,
            max_value=max_deg,
            value=degree,
        )
        extra_horizon = ex_c2.slider(
            f"Tambahan waktu setelah t = {t_obs.max():g} ({state.time_unit})",
            min_value=round(max(span * 0.05, 0.5), 2),
            max_value=round(max(span * 0.8, 5.0), 2),
            value=default_extra,
        )

        extrap_fit = fit_polynomial(t_obs, b_obs, degree=extrap_degree)
        t_out = np.linspace(float(t_obs.max()), float(t_obs.max()) + float(extra_horizon), 120)
        b_out = evaluate_polynomial(extrap_fit.coefficients, t_out)

        if np.any(b_out < 0):
            min_pred = float(np.min(b_out))
            st.warning(
                f"Terdeteksi nilai bandwidth negatif (minimum {min_pred:.2f} {state.rate_unit}) "
                "pada proyeksi ekstrapolasi. Model polinomial tidak memiliki batas fisik non-negatif."
            )
        else:
            st.info(
                f"Proyeksi tetap non-negatif hingga t = {t_obs.max() + extra_horizon:g} {state.time_unit}, "
                "namun akurasi di luar domain observasi tetap tidak dijamin."
            )

        extrap_fig = build_extrapolation_chart(
            t_obs=t_obs,
            b_obs=b_obs,
            coefficients=extrap_fit.coefficients,
            extra_horizon=float(extra_horizon),
            time_unit=state.time_unit,
            rate_unit=state.rate_unit,
            degree=extrap_degree,
            show_title=False,
        )
        st.plotly_chart(extrap_fig, width="stretch")

    st.write("")
    with st.container(border=True):
        st.subheader("Asumsi dan Keterbatasan Model")
        st.markdown(
            """
            1. **Asumsi kekontinuan:** Model mengasumsikan laju bandwidth $B(t)$ berubah mulus sepanjang selang $[a, b]$, padahal trafik jaringan nyata bersifat diskrit per paket dan dapat mengalami lonjakan mendadak (*burst*).
            2. **Risiko overfitting polinomial derajat tinggi:** Menambah derajat polinomial menaikkan $R^2$ pada titik observasi, tetapi memicu osilasi tajam di antara titik sampel maupun saat ekstrapolasi (fenomena Runge).
            3. **Validitas ekstrapolasi:** Polinomial tidak memiliki batas fisik non-negatif; proyeksi di luar $[a, b]$ dapat menghasilkan nilai bandwidth negatif atau melonjak melampaui kapasitas tautan fisik.
            4. **Keterbatasan interval sampling:** Pada Aturan Trapesium dan Simpson, akurasi bergantung pada kerapatan waktu pengambilan sampel. Interval terlalu jarang dapat melewatkan puncak trafik singkat.
            """
        )
