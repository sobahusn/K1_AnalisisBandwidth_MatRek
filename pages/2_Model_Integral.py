"""Pemodelan kurva B(t) dan perhitungan integral tentu secara analitis (SymPy)."""

from __future__ import annotations

import streamlit as st
from sympy.core.sympify import SympifyError

from core.calculus import (
    compute_analytical_integral,
    compute_custom_symbolic_integral,
    convert_integral_units,
)
from core.fitting import fit_polynomial, format_polynomial_text
from core.plotting import build_custom_function_chart, build_integral_chart
from core.state_manager import get_active_state, validate_dataset
from core.ui import render_flat_card, render_page_header

state = get_active_state()

render_page_header(
    "Model & Integral",
    "Bentuk fungsi B(t), lalu hitung integral tentu secara analitis.",
)

CHART_MODE_MAP = {
    "Analitis": "Kurva Polinomial Analitis",
    "Trapesium": "Garis Patah-Patah (Trapesium)",
    "Gabungan": "Gabungan (Analitis + Trapesium)",
}

is_valid, status_msg = validate_dataset(state.df)

ctrl_col, chart_col = st.columns([1.15, 2.35], gap="medium")

with ctrl_col:
    with st.container(border=True):
        st.subheader("Kontrol")
        model_source = st.segmented_control(
            "Sumber B(t)",
            options=["Regresi data", "Manual"],
            default="Regresi data",
            width="stretch",
        )
        if model_source is None:
            model_source = "Regresi data"

        if model_source == "Manual":
            expr_str = st.text_input(
                "Persamaan B(t) dalam t",
                value="-0.5*t**2 + 4*t + 2",
                help="Gunakan sintaks Python/SymPy, misalnya: 2*t + 5, -0.5*t**2 + 4*t + 2, atau 10 + 3*sin(t).",
            )
            a_val = float(
                st.number_input(
                    f"Batas bawah a ({state.time_unit})", value=0.0, step=0.5
                )
            )
            b_val = float(
                st.number_input(
                    f"Batas atas b ({state.time_unit})", value=6.0, step=0.5
                )
            )
            show_mean_line = st.checkbox("Tampilkan rata-rata (B̄)", value=True)
        else:
            if not is_valid:
                st.error(status_msg)
                st.info("Perbaiki atau muat dataset di halaman 1 · Data terlebih dahulu.")
                st.stop()

            t_obs = state.df["waktu"].to_numpy(dtype=float)
            b_obs = state.df["bandwidth"].to_numpy(dtype=float)
            t_min = float(t_obs.min())
            t_max = float(t_obs.max())
            max_degree = max(1, min(6, len(t_obs) - 1))

            degree = st.slider(
                f"Derajat polinomial: {min(state.poly_degree, max_degree)}",
                min_value=1,
                max_value=max_degree,
                value=min(state.poly_degree, max_degree),
                help="Derajat terlalu tinggi pada sedikit titik berisiko overfitting.",
            )
            st.session_state["poly_degree"] = degree

            domain_range = st.slider(
                "Batas integrasi [a, b]",
                min_value=t_min,
                max_value=t_max,
                value=(state.domain_a, state.domain_b),
            )
            a_val, b_val = float(domain_range[0]), float(domain_range[1])
            st.caption(f"{a_val:g} -> {b_val:g} {state.time_unit}")

            with st.expander("Ketik angka presisi"):
                num_c1, num_c2 = st.columns(2)
                prec_a = float(
                    num_c1.number_input(
                        f"Batas a ({state.time_unit})",
                        min_value=t_min,
                        max_value=t_max,
                        value=a_val,
                        step=0.25,
                        format="%.4f",
                    )
                )
                prec_b = float(
                    num_c2.number_input(
                        f"Batas b ({state.time_unit})",
                        min_value=t_min,
                        max_value=t_max,
                        value=b_val,
                        step=0.25,
                        format="%.4f",
                    )
                )
                if st.button("Terapkan batas presisi", width="stretch"):
                    if prec_b <= prec_a:
                        st.warning("Batas atas b harus lebih besar daripada a.")
                    else:
                        st.session_state["domain_a"] = prec_a
                        st.session_state["domain_b"] = prec_b
                        st.rerun()

            show_mean_line = st.checkbox("Tampilkan rata-rata (B̄)", value=True)

if model_source == "Manual":
    try:
        analytical_res, t_grid, b_grid = compute_custom_symbolic_integral(
            expr_str, a=a_val, b=b_val
        )
        unit_res = convert_integral_units(
            analytical_res.value_raw, state.time_unit, state.rate_unit
        )
        mean_b = analytical_res.value_raw / (b_val - a_val)

        with chart_col:
            with st.container(border=True):
                st.markdown(
                    '<h3 style="font-size: 1.15rem; margin: 0 0 0.5rem 0;">Kurva B(t) dan luas di bawahnya</h3>',
                    unsafe_allow_html=True,
                )
                fig = build_custom_function_chart(
                    t_grid=t_grid,
                    b_grid=b_grid,
                    a=a_val,
                    b=b_val,
                    time_unit=state.time_unit,
                    rate_unit=state.rate_unit,
                    mean_value=mean_b if show_mean_line else None,
                    show_title=False,
                )
                st.plotly_chart(
                    fig,
                    width="stretch",
                    config={"responsive": True, "displayModeBar": "hover"},
                )

        st.write("")
        m1, m2, m3 = st.columns(3, gap="medium")
        with m1:
            render_flat_card(
                label="Persamaan",
                value=f"B(t) = {expr_str}",
                subtitle="Input simbolik manual",
                mono_value=True,
            )
        with m2:
            render_flat_card(
                label="Integral ∫B(t)dt",
                value=f"{unit_res.megabytes:,.2f} MB",
                subtitle=f"[{a_val:g}, {b_val:g}] {state.time_unit} · {unit_res.gigabytes:,.4f} GB",
                subtitle_tone="valid",
            )
        with m3:
            render_flat_card(
                label="Rata-rata B̄",
                value=f"{mean_b:,.2f} {state.rate_unit}",
                subtitle="1/(b-a) ∫B(t)dt",
            )

        st.write("")
        with st.expander("Langkah Perhitungan Integral Analitis (SymPy)"):
            st.latex(analytical_res.latex_b_t)
            st.latex(analytical_res.latex_antiderivative)
            st.latex(analytical_res.latex_definite_integral)
            st.latex(analytical_res.latex_evaluation)
    except (SympifyError, SyntaxError, TypeError, ValueError, ZeroDivisionError) as exc:
        with chart_col:
            with st.container(border=True):
                st.error(f"Persamaan tidak dapat diproses: {exc}")
    st.stop()

if b_val <= a_val:
    with chart_col:
        with st.container(border=True):
            st.warning(
                "Batas atas b harus lebih besar daripada batas bawah a. Geser slider batas integrasi."
            )
    st.stop()

st.session_state["domain_a"] = a_val
st.session_state["domain_b"] = b_val

fit_res = fit_polynomial(t_obs, b_obs, degree=degree)
analytical_res = compute_analytical_integral(fit_res.coefficients, a=a_val, b=b_val)
unit_res = convert_integral_units(
    analytical_res.value_raw, state.time_unit, state.rate_unit
)
mean_b = analytical_res.value_raw / (b_val - a_val)

with chart_col:
    with st.container(border=True):
        st.markdown(
            '<h3 style="font-size: 1.15rem; margin: 0 0 0.5rem 0;">Kurva B(t) dan luas di bawahnya</h3>',
            unsafe_allow_html=True,
        )
        chart_choice = st.segmented_control(
            "Mode grafik",
            options=list(CHART_MODE_MAP.keys()),
            default="Analitis",
            label_visibility="collapsed",
        )
        if chart_choice is None:
            chart_choice = "Analitis"

        fig = build_integral_chart(
            t_obs=t_obs,
            b_obs=b_obs,
            coefficients=fit_res.coefficients,
            a=a_val,
            b=b_val,
            time_unit=state.time_unit,
            rate_unit=state.rate_unit,
            degree=degree,
            chart_mode=CHART_MODE_MAP[chart_choice],
            mean_value=mean_b if show_mean_line else None,
            show_title=False,
        )
        st.plotly_chart(
            fig,
            width="stretch",
            config={"responsive": True, "displayModeBar": "hover"},
        )

st.write("")
poly_text = format_polynomial_text(fit_res.coefficients, precision=3)

m1, m2, m3 = st.columns(3, gap="medium")
with m1:
    render_flat_card(
        label="Persamaan",
        value=poly_text,
        subtitle=f"R² = {fit_res.r_squared:.4f} · RMSE = {fit_res.rmse:.3f} {state.rate_unit}",
        mono_value=True,
    )
with m2:
    render_flat_card(
        label="Integral ∫B(t)dt",
        value=f"{unit_res.megabytes:,.2f} MB",
        subtitle=f"[{a_val:g}, {b_val:g}] {state.time_unit} ({unit_res.gigabytes:,.4f} GB)",
        subtitle_tone="valid",
    )
with m3:
    render_flat_card(
        label="Rata-rata B̄",
        value=f"{mean_b:,.2f} {state.rate_unit}",
        subtitle="1/(b-a) ∫B(t)dt",
    )

st.write("")
with st.expander("Langkah Perhitungan Integral Analitis (SymPy)"):
    st.markdown("1. Model fungsi kontinu $B(t)$ hasil regresi polinomial:")
    st.latex(analytical_res.latex_b_t)

    st.markdown("2. Antiturunan (integral tak tentu) $F(t)$:")
    st.latex(analytical_res.latex_antiderivative)

    st.markdown("3. Evaluasi integral tentu berdasarkan Teorema Dasar Kalkulus:")
    st.latex(analytical_res.latex_definite_integral)
    st.latex(analytical_res.latex_evaluation)

    st.markdown(
        f"""
        4. Konversi satuan volume data:
        - Nilai integral mentah: **{unit_res.raw_value:,.4f} {unit_res.raw_unit_label}**
        - Volume dalam Megabit: **{unit_res.megabits:,.2f} Mb**
        - Volume dalam Megabyte: **{unit_res.megabytes:,.2f} MB**
        - Volume dalam Gigabyte: **{unit_res.gigabytes:,.4f} GB**
        """
    )
