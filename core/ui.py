"""Komponen UI Flat Modern bersama untuk menjaga konsistensi visual di seluruh halaman."""

from __future__ import annotations

import html
from typing import Literal

import streamlit as st

SubtitleTone = Literal["muted", "valid", "warning", "error"]


def render_page_header(title: str, subtitle: str) -> None:
    """Merender judul halaman Flat Modern dengan subjudul ringkas."""
    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)
    st.markdown(
        f"""
        <div class="flat-page-header">
            <h1>{safe_title}</h1>
            <p class="flat-subtitle">{safe_subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def queue_toast(message: str) -> None:
    """Menyimpan pesan notifikasi sementara agar tetap tampil setelah st.rerun()."""
    st.session_state["_pending_toast"] = message


def flush_toast() -> None:
    """Menampilkan dan menghapus pesan toast yang menunggu di session state."""
    msg = st.session_state.pop("_pending_toast", None)
    if msg:
        st.toast(str(msg))


def render_flat_card(
    label: str,
    value: str,
    subtitle: str = "",
    subtitle_tone: SubtitleTone = "muted",
    mono_value: bool = False,
) -> None:
    """Merender kartu metrik flat putih (#FFFFFF) berborder #E2E8F0 dengan angka tabular."""
    safe_label = html.escape(label)
    safe_value = html.escape(value)
    safe_sub = html.escape(subtitle)
    val_cls = "flat-card-value mono" if mono_value else "flat-card-value"
    sub_cls = f"flat-card-sub {subtitle_tone}"
    sub_html = f'<div class="{sub_cls}">{safe_sub}</div>' if safe_sub else ""
    st.markdown(
        f"""
        <div class="flat-card">
            <div class="flat-card-label">{safe_label}</div>
            <div class="{val_cls}">{safe_value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )
