"""Perekaman laju bandwidth antarmuka jaringan lokal secara real-time via psutil."""

from __future__ import annotations

import time

import pandas as pd
import plotly.graph_objects as go
import psutil
import streamlit as st

from core.plotting import COLOR_PRIMARY, _apply_base_layout
from core.state_manager import set_active_dataset
from core.ui import queue_toast, render_flat_card, render_page_header

render_page_header(
    "Live Capture Jaringan Lokal",
    "Pengukuran laju transfer aktual perangkat melalui penghitung antarmuka psutil.",
)


def _read_bytes(mode: str) -> int:
    counters = psutil.net_io_counters()
    if counters is None:
        raise RuntimeError("Antarmuka jaringan tidak terdeteksi oleh psutil.")
    if mode == "Download (Recv)":
        return int(counters.bytes_recv)
    if mode == "Upload (Sent)":
        return int(counters.bytes_sent)
    return int(counters.bytes_recv + counters.bytes_sent)


def _build_live_fig(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure(
        data=[
            go.Scatter(
                x=df["waktu"],
                y=df["bandwidth"],
                mode="lines+markers",
                line={"color": COLOR_PRIMARY, "width": 2.2},
                marker={"size": 6, "color": COLOR_PRIMARY},
                name="Laju Terukur",
            )
        ]
    )
    return _apply_base_layout(
        fig,
        title="Laju Bandwidth Jaringan Lokal Real-Time",
        x_title="Waktu t (detik)",
        y_title="Laju Bandwidth (Mbps)",
        show_title=False,
    )


with st.container(border=True):
    st.subheader("Konfigurasi Perekaman")
    st.caption(
        "Jalankan aktivitas jaringan ringan seperti mengunduh berkas atau memutar video saat perekaman berlangsung."
    )
    c1, c2, c3, c4 = st.columns([1, 1, 1.3, 1], gap="medium")
    duration_sec = c1.number_input(
        "Durasi (detik)", min_value=5, max_value=120, value=15, step=5
    )
    interval_sec = c2.selectbox(
        "Interval (detik)", options=[0.5, 1.0, 2.0], index=1
    )
    direction = c3.selectbox(
        "Arah Trafik",
        options=["Total (Download + Upload)", "Download (Recv)", "Upload (Sent)"],
        index=0,
    )
    with c4:
        st.write("")
        st.write("")
        start_capture = st.button("Mulai Perekaman", type="primary", width="stretch")

st.write("")

with st.container(border=True):
    st.subheader("Grafik Trafik Real-Time")
    progress_placeholder = st.empty()
    chart_placeholder = st.empty()
    metric_placeholder = st.empty()

    if start_capture:
        try:
            total_steps = max(3, int(duration_sec / interval_sec))
            progress_bar = progress_placeholder.progress(
                0, text="Memulai perekaman jaringan..."
            )

            records: list[dict[str, float]] = []
            start_time = time.perf_counter()
            prev_time = start_time
            prev_bytes = _read_bytes(direction)

            for step in range(1, total_steps + 1):
                time.sleep(float(interval_sec))
                now_time = time.perf_counter()
                now_bytes = _read_bytes(direction)

                dt = max(now_time - prev_time, 1e-6)
                delta_bytes = max(now_bytes - prev_bytes, 0)
                mbps = (delta_bytes * 8.0) / (dt * 1_000_000.0)
                elapsed = round(now_time - start_time, 2)

                records.append({"waktu": elapsed, "bandwidth": round(mbps, 4)})
                prev_time = now_time
                prev_bytes = now_bytes

                live_df = pd.DataFrame(records)
                chart_placeholder.plotly_chart(
                    _build_live_fig(live_df),
                    width="stretch",
                    config={"responsive": True, "displayModeBar": "hover"},
                )
                metric_placeholder.caption(
                    f"Sampel {step}/{total_steps} | Waktu: {elapsed:.1f} detik | Laju terakhir: {mbps:.3f} Mbps"
                )
                progress_bar.progress(
                    step / total_steps,
                    text=f"Merekam sampel {step} dari {total_steps}...",
                )

            progress_placeholder.empty()
            captured_df = pd.DataFrame(records)
            st.session_state["last_capture_df"] = captured_df
            st.session_state["capture_direction"] = direction
            st.toast("Perekaman bandwidth jaringan selesai.")
            st.success(f"Perekaman selesai ({len(captured_df)} titik sampel).")
        except (OSError, RuntimeError) as exc:
            st.error(f"Perekaman gagal dijalankan pada lingkungan ini. Detail: {exc}")
    else:
        last_preview: pd.DataFrame = st.session_state.get(
            "last_capture_df", pd.DataFrame()
        )
        if not last_preview.empty:
            chart_placeholder.plotly_chart(
                _build_live_fig(last_preview),
                width="stretch",
                config={"responsive": True, "displayModeBar": "hover"},
            )
        else:
            st.info(
                "Tekan tombol 'Mulai Perekaman' di atas untuk melihat grafik laju bandwidth secara langsung."
            )

st.write("")

last_df: pd.DataFrame = st.session_state.get("last_capture_df", pd.DataFrame())
if not last_df.empty:
    with st.container(border=True):
        st.subheader("Hasil Perekaman Terakhir")
        col_tbl, col_act = st.columns([1.8, 1], gap="medium")
        with col_tbl:
            st.dataframe(last_df, width="stretch", hide_index=True)
        with col_act:
            render_flat_card("Jumlah sampel", f"{len(last_df)}", "Titik waktu")
            st.write("")
            render_flat_card(
                "Rata-rata laju",
                f"{last_df['bandwidth'].mean():.3f} Mbps",
                "Sepanjang sesi",
            )
            st.write("")
            render_flat_card(
                "Puncak laju",
                f"{last_df['bandwidth'].max():.3f} Mbps",
                "Nilai tertinggi",
                subtitle_tone="valid",
            )
            st.write("")
            if st.button("Gunakan sebagai Dataset Aktif", type="primary", width="stretch"):
                capture_label = (
                    f"Live Capture ({st.session_state.get('capture_direction', 'Total')})"
                )
                set_active_dataset(
                    last_df, dataset_name=capture_label, time_unit="detik", rate_unit="Mbps"
                )
                queue_toast("Data hasil Live Capture berhasil diterapkan sebagai dataset aktif.")
                st.rerun()
