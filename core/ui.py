"""Komponen UI editorial bersama untuk menjaga konsistensi visual di seluruh halaman."""

from __future__ import annotations

import html
from typing import Literal

import streamlit as st

CardTone = Literal["sage", "peach", "stone", "white"]


def render_page_header(title: str, subtitle: str) -> None:
    """Merender judul halaman bergaya editorial dengan subjudul ringkas."""
    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)
    st.markdown(
        f"""
        <div class="editorial-page-header">
            <h1>{safe_title}</h1>
            <p class="editorial-subtitle">{safe_subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_editorial_card(
    label: str,
    value: str,
    subtitle: str = "",
    tone: CardTone = "stone",
    subtitle_accent: bool = False,
) -> None:
    """Merender kartu metrik datar dengan border tipis dan angka tabular."""
    safe_label = html.escape(label)
    safe_value = html.escape(value)
    safe_sub = html.escape(subtitle)
    sub_class = "editorial-card-sub accent" if subtitle_accent else "editorial-card-sub"
    sub_html = f'<div class="{sub_class}">{safe_sub}</div>' if safe_sub else ""
    st.markdown(
        f"""
        <div class="editorial-card tone-{tone}">
            <div class="editorial-card-label">{safe_label}</div>
            <div class="editorial-card-value">{safe_value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )
