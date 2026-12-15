"""Halaman Beranda: ringkasan metrik aktif, pratinjau kurva B(t), dan titik mulai cepat."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core.calculus import compute_analytical_integral, convert_integral_units
from core.fitting import fit_polynomial
from core.plotting import build_integral_chart
from core.state_manager import get_active_state, validate_dataset
from core.ui import render_editorial_card, render_page_header

state = get_active_state()
is_valid, status_msg = validate_dataset(state.df)

render_page_header(
    "Analisis Luas di Bawah Kurva",
    "Hitung total transfer data dari laju bandwidth terhadap waktu.",
)

if is_valid:
    t_obs = state.df["waktu"].to_numpy(dtype=float)
    b_obs = state.df["bandwidth"].to_numpy(dtype=float)
    fit_res = fit_polynomial(t_obs, b_obs, degree=state.poly_degree)
    analytical_res = compute_analytical_integral(
        fit_res.coefficients, a=state.domain_a, b=state.domain_b
    )
    unit_res = convert_integral_units(
        analytical_res.value_raw, state.time_unit, state.rate_unit
    )
    mean_b = analytical_res.value_raw / (state.domain_b - state.domain_a)

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        render_editorial_card(
            label="Dataset",
            value=state.dataset_name,
            subtitle=f"{len(state.df)} titik observasi",
            tone="sage",
        )
    with c2:
        render_editorial_card(
            label="Rentang waktu",
            value=f"[{state.domain_a:g}, {state.domain_b:g}] {state.time_unit}",
            subtitle=f"Durasi {state.domain_b - state.domain_a:g} {state.time_unit}",
            tone="stone",
        )
    with c3:
        render_editorial_card(
            label="Rata-rata laju",
            value=f"{mean_b:,.2f} {state.rate_unit}",
            subtitle=f"R² = {fit_res.r_squared:.4f} (d = {state.poly_degree})",
            tone="stone",
        )
    with c4:
        render_editorial_card(
            label="Total (analitis)",
            value=f"{unit_res.megabytes:,.2f} MB",
            subtitle=f"{unit_res.gigabytes:,.4f} GB",
            tone="peach",
            subtitle_accent=True,
        )
else:
    st.error(status_msg)
    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        render_editorial_card("Dataset", state.dataset_name, "Perlu perbaikan", tone="stone")
    with c2:
        render_editorial_card("Rentang waktu", "-", "Belum valid", tone="stone")
    with c3:
        render_editorial_card("Rata-rata laju", "-", "Belum valid", tone="stone")
    with c4:
        render_editorial_card("Total (analitis)", "-", "Belum valid", tone="peach")

st.write("")

col_preview, col_start = st.columns([1.8, 1], gap="medium")

with col_preview:
    with st.container(border=True):
        st.subheader("Pratinjau kurva B(t)")
        if is_valid:
            fig = build_integral_chart(
                t_obs=t_obs,
                b_obs=b_obs,
                coefficients=fit_res.coefficients,
                a=state.domain_a,
                b=state.domain_b,
                time_unit=state.time_unit,
                rate_unit=state.rate_unit,
                degree=state.poly_degree,
                chart_mode="Kurva Polinomial Analitis",
                mean_value=mean_b,
                show_title=False,
                height=340,
            )
            st.plotly_chart(fig, width="stretch")
        else:
            st.info(
                "Muat dataset preset atau unggah berkas di halaman Data untuk menampilkan pratinjau kurva B(t)."
            )

with col_start:
    with st.container(border=True):
        st.subheader("Mulai dari mana?")
        st.caption(
            "Pilih sumber data awal untuk membentuk kurva B(t) dan menghitung integral tentu."
        )
        if st.button("Pakai dataset contoh", type="primary", width="stretch"):
            st.switch_page("pages/1_Eksplorasi_Data.py")
        if st.button("Unggah file saya", type="secondary", width="stretch"):
            st.switch_page("pages/1_Eksplorasi_Data.py")
        if st.button("Rekam jaringan lokal", type="secondary", width="stretch"):
            st.switch_page("pages/3_Live_Capture.py")

        st.write("")
        with st.expander("Cara kerja aplikasi (6 langkah)"):
            steps_df = pd.DataFrame(
                [
                    {
                        "Tahap": "1",
                        "Aktivitas": "Menentukan selang pengamatan [a, b] serta satuan waktu dan laju.",
                        "Menu": "1 · Data",
                    },
                    {
                        "Tahap": "2",
                        "Aktivitas": "Memuat dataset contoh, unggahan CSV/XLSX, atau rekaman langsung.",
                        "Menu": "1 · Data / Live Capture",
                    },
                    {
                        "Tahap": "3",
                        "Aktivitas": "Membentuk fungsi kontinu B(t) melalui regresi polinomial atau input manual.",
                        "Menu": "2 · Model & Integral",
                    },
                    {
                        "Tahap": "4",
                        "Aktivitas": "Menghitung total transfer data dengan integral tentu secara analitis.",
                        "Menu": "2 · Model & Integral",
                    },
                    {
                        "Tahap": "5",
                        "Aktivitas": "Membandingkan hasil analitis terhadap Aturan Trapesium dan Simpson.",
                        "Menu": "3 · Validasi & Simulasi",
                    },
                    {
                        "Tahap": "6",
                        "Aktivitas": "Mengevaluasi sensitivitas derajat, ekstrapolasi, dan mengekspor laporan.",
                        "Menu": "3 · Validasi / 4 · Ekspor",
                    },
                ]
            )
            st.dataframe(steps_df, width="stretch", hide_index=True)
