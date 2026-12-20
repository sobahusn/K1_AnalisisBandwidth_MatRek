"""Unduh grafik PNG resolusi tinggi dan dataset CSV bersih."""

from __future__ import annotations

import streamlit as st

from core.calculus import (
    compare_methods,
    compute_analytical_integral,
    compute_numeric_integrals,
    convert_integral_units,
)
from core.fitting import fit_polynomial
from core.plotting import (
    build_comparison_bar_chart,
    build_integral_chart,
    export_figure_png,
)
from core.state_manager import get_active_state, validate_dataset
from core.ui import render_flat_card, render_page_header

state = get_active_state()
is_valid, status_msg = validate_dataset(state.df)

render_page_header(
    "Ekspor & Laporan",
    "Unduh dataset bersih dan grafik resolusi tinggi hasil analisis.",
)

if not is_valid:
    st.error(status_msg)
    st.info(
        "Pastikan dataset aktif valid di halaman 1 · Data sebelum mengekspor laporan."
    )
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

fig_integral = build_integral_chart(
    t_obs=t_obs,
    b_obs=b_obs,
    coefficients=fit_res.coefficients,
    a=a_val,
    b=b_val,
    time_unit=state.time_unit,
    rate_unit=state.rate_unit,
    degree=degree,
    show_title=True,
)
fig_comp = build_comparison_bar_chart(
    u_ana.megabytes, u_trap.megabytes, u_simp.megabytes, show_title=True
)

s1, s2, s3 = st.columns(3, gap="medium")
with s1:
    render_flat_card("Dataset aktif", state.dataset_name, f"{len(state.df)} titik · d = {degree}")
with s2:
    render_flat_card("Total analitis", f"{u_ana.megabytes:,.2f} MB", f"{u_ana.gigabytes:,.4f} GB", subtitle_tone="valid")
with s3:
    render_flat_card("Kecocokan model", f"R² = {fit_res.r_squared:.4f}", f"RMSE = {fit_res.rmse:.3f} {state.rate_unit}")

st.write("")

def _notify_artifact_ready() -> None:
    st.toast("Artefak berhasil disiapkan untuk diunduh.")


with st.container(border=True):
    st.subheader("Artefak Siap Unduh")
    d1, d2, d3 = st.columns(3, gap="medium")

    with d1:
        csv_bytes = state.df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Unduh Dataset Bersih (CSV)",
            data=csv_bytes,
            file_name="dataset_bandwidth_bersih.csv",
            mime="text/csv",
            on_click=_notify_artifact_ready,
            width="stretch",
        )

    with d2:
        try:
            png_integral = export_figure_png(fig_integral)
            st.download_button(
                label="Unduh Grafik Kurva B(t) (PNG)",
                data=png_integral,
                file_name="grafik_kurva_bandwidth.png",
                mime="image/png",
                on_click=_notify_artifact_ready,
                width="stretch",
            )
        except (ValueError, RuntimeError) as exc:
            st.warning(f"Ekspor PNG membutuhkan paket kaleido. Detail: {exc}")

    with d3:
        try:
            png_comp = export_figure_png(fig_comp)
            st.download_button(
                label="Unduh Grafik Komparasi (PNG)",
                data=png_comp,
                file_name="grafik_komparasi_metode.png",
                mime="image/png",
                on_click=_notify_artifact_ready,
                width="stretch",
            )
        except (ValueError, RuntimeError) as exc:
            st.warning(f"Ekspor PNG membutuhkan paket kaleido. Detail: {exc}")
