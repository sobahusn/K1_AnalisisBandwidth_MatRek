"""Entry point utama aplikasi Streamlit dengan router st.navigation() dan Tema Flat Modern."""

from __future__ import annotations

import html
import importlib

import streamlit as st

import core.ui as _core_ui
from core.state_manager import get_active_state, init_session_state, validate_dataset

if not hasattr(_core_ui, "flush_toast") or not hasattr(_core_ui, "queue_toast"):
    _core_ui = importlib.reload(_core_ui)
flush_toast = _core_ui.flush_toast

st.set_page_config(
    page_title="K1-Matrek | Analisis Luas di Bawah Kurva",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

        :root {
            --bg-canvas: #F8FAFC;
            --bg-surface: #FFFFFF;
            --bg-secondary: #F1F5F9;
            --border-hairline: #E2E8F0;
            --accent-primary: #1D4ED8;
            --accent-hover: #1E40AF;
            --text-primary: #0F172A;
            --text-secondary: #64748B;
            --status-valid: #0F766E;
            --status-warning: #B45309;
            --status-error: #B91C1C;
        }

        html, body, [class*="css"], .stApp {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            color: var(--text-primary);
            background-color: var(--bg-canvas);
        }

        .block-container {
            max-width: 1360px;
            padding: 1.5rem 2.25rem 2.5rem 2.25rem;
        }

        /* Sembunyikan dekorasi & tombol Deploy, tetap sisakan toggle sidebar */
        [data-testid="stAppDeployButton"],
        [data-testid="stDecoration"],
        #MainMenu {
            display: none !important;
        }
        header[data-testid="stHeader"] {
            background: transparent !important;
            z-index: 999 !important;
            pointer-events: auto !important;
        }
        [data-testid="stSidebarCollapsedControl"] {
            visibility: visible !important;
            pointer-events: auto !important;
            z-index: 1000 !important;
        }

        h1, h2, h3 {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            color: var(--text-primary);
            letter-spacing: -0.02em;
        }

        .flat-page-header {
            margin-bottom: 1.25rem;
        }
        .flat-page-header h1 {
            font-size: 1.9rem;
            font-weight: 700;
            line-height: 1.2;
            margin: 0 0 0.25rem 0;
        }
        .flat-subtitle {
            font-size: 0.94rem;
            color: var(--text-secondary);
            margin: 0;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: var(--bg-surface);
            border-right: 1px solid var(--border-hairline);
            min-width: 248px;
            max-width: 268px;
        }
        [data-testid="stSidebarHeader"] {
            padding-bottom: 0.1rem;
            margin-bottom: 0;
        }
        [data-testid="stSidebarNav"]::before {
            content: "K1-Matrek";
            display: block;
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 1.35rem;
            font-weight: 700;
            line-height: 1.2;
            color: var(--text-primary);
            padding: 0.2rem 1.25rem 0.15rem 1.25rem;
        }
        [data-testid="stSidebarNav"] > ul::before {
            content: "Analisis Luas di Bawah Kurva";
            display: block;
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 0.78rem;
            font-weight: 500;
            color: var(--text-secondary);
            padding: 0 1.25rem 0.85rem 1.25rem;
            margin-bottom: 0.35rem;
            border-bottom: 1px solid var(--border-hairline);
        }

        [data-testid="stSidebarNavSectionHeader"] {
            font-size: 0.7rem !important;
            font-weight: 700 !important;
            letter-spacing: 0.08em !important;
            text-transform: uppercase !important;
            color: var(--text-secondary) !important;
            padding-top: 0.65rem !important;
        }

        [data-testid="stSidebarNavLink"] {
            border-radius: 6px !important;
            padding: 0.42rem 0.75rem !important;
            margin: 0.1rem 0 !important;
            color: var(--text-primary) !important;
            font-weight: 500 !important;
            font-size: 0.89rem !important;
        }
        [data-testid="stSidebarNavLink"]:hover {
            background-color: var(--bg-secondary) !important;
        }
        [data-testid="stSidebarNavLink"][aria-current="page"] {
            background-color: var(--accent-primary) !important;
            color: #FFFFFF !important;
            font-weight: 600 !important;
        }
        [data-testid="stSidebarNavLink"][aria-current="page"] span {
            color: #FFFFFF !important;
        }

        /* Sidebar active dataset card */
        .sidebar-dataset-card {
            background-color: var(--bg-canvas);
            border: 1px solid var(--border-hairline);
            border-radius: 8px;
            padding: 0.8rem 0.9rem;
            margin-top: 1.25rem;
            font-variant-numeric: tabular-nums;
            word-wrap: break-word;
            overflow-wrap: anywhere;
        }
        .sidebar-dataset-kicker {
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: var(--text-secondary);
            margin-bottom: 0.35rem;
        }
        .sidebar-dataset-name {
            display: flex;
            align-items: flex-start;
            gap: 0.45rem;
            font-size: 0.86rem;
            font-weight: 600;
            color: var(--text-primary);
            margin-bottom: 0.3rem;
            word-wrap: break-word;
            overflow-wrap: anywhere;
        }
        .status-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            display: inline-block;
            flex-shrink: 0;
            margin-top: 0.35rem;
        }
        .status-dot.valid {
            background-color: var(--status-valid);
        }
        .status-dot.invalid {
            background-color: var(--status-error);
        }
        .sidebar-dataset-meta {
            font-size: 0.77rem;
            color: var(--text-secondary);
            line-height: 1.45;
        }

        /* Bordered containers: flat white surface */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: var(--bg-surface);
            border: 1px solid var(--border-hairline) !important;
            border-radius: 8px !important;
            box-shadow: none !important;
        }

        /* Flat metric cards */
        .flat-card {
            background-color: var(--bg-surface);
            border: 1px solid var(--border-hairline);
            border-radius: 8px;
            padding: 0.95rem 1.1rem;
            min-height: 104px;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: none;
        }
        .flat-card-label {
            font-size: 0.78rem;
            font-weight: 500;
            color: var(--text-secondary);
            margin-bottom: 0.25rem;
        }
        .flat-card-value {
            font-size: 1.38rem;
            font-weight: 700;
            color: var(--text-primary);
            line-height: 1.25;
            font-variant-numeric: tabular-nums;
            word-break: break-word;
        }
        .flat-card-value.mono {
            font-family: 'IBM Plex Mono', monospace;
            font-size: 1.02rem;
            font-weight: 600;
        }
        .flat-card-sub {
            font-size: 0.76rem;
            margin-top: 0.35rem;
            font-variant-numeric: tabular-nums;
        }
        .flat-card-sub.muted { color: var(--text-secondary); }
        .flat-card-sub.valid { color: var(--status-valid); font-weight: 600; }
        .flat-card-sub.warning { color: var(--status-warning); font-weight: 600; }
        .flat-card-sub.error { color: var(--status-error); font-weight: 600; }

        /* Native st.metric */
        [data-testid="stMetric"] {
            background-color: var(--bg-surface);
            border: 1px solid var(--border-hairline);
            border-radius: 8px;
            padding: 0.8rem 0.95rem;
            box-shadow: none;
        }
        [data-testid="stMetricValue"] {
            color: var(--text-primary);
            font-weight: 700;
            font-variant-numeric: tabular-nums;
        }
        [data-testid="stMetricLabel"] {
            color: var(--text-secondary);
        }

        /* Buttons: flat, crisp 6px radius */
        .stButton > button, .stDownloadButton > button {
            border-radius: 6px !important;
            font-weight: 600 !important;
            font-size: 0.88rem !important;
            box-shadow: none !important;
        }
        .stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
            background-color: var(--accent-primary) !important;
            border: 1px solid var(--accent-primary) !important;
            color: #FFFFFF !important;
        }
        .stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover {
            background-color: var(--accent-hover) !important;
            border-color: var(--accent-hover) !important;
        }
        .stButton > button[kind="secondary"], .stDownloadButton > button[kind="secondary"] {
            background-color: var(--bg-surface) !important;
            border: 1px solid var(--border-hairline) !important;
            color: var(--text-primary) !important;
        }
        .stButton > button[kind="secondary"]:hover, .stDownloadButton > button[kind="secondary"]:hover {
            background-color: var(--bg-secondary) !important;
            border-color: #CBD5E1 !important;
        }

        /* Inputs & selects: 6px radius */
        [data-baseweb="input"], [data-baseweb="select"] > div, textarea {
            border-radius: 6px !important;
        }

        /* Segmented control: 6px radius */
        [data-baseweb="button-group"] {
            background-color: var(--bg-secondary);
            padding: 3px;
            border-radius: 6px;
            border: 1px solid var(--border-hairline);
        }
        [data-baseweb="button-group"] button {
            border-radius: 6px !important;
            font-size: 0.84rem !important;
            font-weight: 500 !important;
            white-space: nowrap !important;
        }
        [data-baseweb="button-group"] button[aria-pressed="true"] {
            background-color: var(--accent-primary) !important;
            color: #FFFFFF !important;
            font-weight: 600 !important;
        }

        /* Tables & DataFrames */
        [data-testid="stDataFrame"] {
            border: 1px solid var(--border-hairline);
            border-radius: 8px;
            font-variant-numeric: tabular-nums;
        }

        /* Expander */
        [data-testid="stExpander"] {
            background-color: var(--bg-surface);
            border: 1px solid var(--border-hairline) !important;
            border-radius: 8px !important;
            box-shadow: none !important;
        }

        /* Toast notification: Flat Modern */
        [data-testid="stToast"] {
            background-color: var(--bg-surface) !important;
            border: 1px solid var(--border-hairline) !important;
            border-radius: 8px !important;
            color: var(--text-primary) !important;
            box-shadow: none !important;
        }
        [data-testid="stToast"] * {
            color: var(--text-primary) !important;
        }

        /* LaTeX overflow protection */
        .katex-display {
            overflow-x: auto;
            max-width: 100%;
            padding-bottom: 0.25rem;
        }

        /* Responsive: Desktop (>= 1024px) */
        @media (min-width: 1024px) {
            .block-container {
                max-width: 1360px;
                padding: 1.5rem 2.25rem 2.5rem 2.25rem;
            }
            [data-testid="stSidebar"] {
                min-width: 248px;
                max-width: 268px;
            }
        }

        /* Responsive: Tablet (768px - 1023px) */
        @media (min-width: 768px) and (max-width: 1023px) {
            .block-container {
                padding: 1.25rem 1.25rem 2rem 1.25rem;
            }
            .flat-page-header h1, h1 {
                font-size: 1.65rem !important;
            }
            [data-testid="stHorizontalBlock"] {
                flex-wrap: wrap !important;
                gap: 0.75rem !important;
            }
            [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
                min-width: calc(50% - 0.75rem) !important;
                flex: 1 1 calc(50% - 0.75rem) !important;
            }
        }

        /* Responsive: Mobile (< 768px) */
        @media (max-width: 767px) {
            .block-container {
                padding: 1rem 0.9rem 2rem 0.9rem;
            }
            .flat-page-header h1, h1 {
                font-size: 1.4rem !important;
            }
            .flat-card-value, [data-testid="stMetricValue"] {
                font-size: 1.35rem !important;
            }
            .flat-card-value.mono {
                font-size: 0.95rem !important;
            }
            [data-testid="stHorizontalBlock"] {
                flex-direction: column !important;
                gap: 0.75rem !important;
            }
            [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
                width: 100% !important;
                min-width: 100% !important;
                flex: 1 1 100% !important;
            }
            .stButton > button,
            .stDownloadButton > button,
            [data-baseweb="tab"],
            [data-testid="stSidebarNavLink"],
            [data-baseweb="button-group"] button {
                min-height: 44px !important;
            }
            [data-baseweb="button-group"] {
                flex-wrap: wrap !important;
                max-width: 100% !important;
            }
            [data-baseweb="tab-list"] {
                overflow-x: auto !important;
                max-width: 100% !important;
                flex-wrap: nowrap !important;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

init_session_state()

pages = {
    "Mulai": [
        st.Page("pages/0_Beranda.py", title="Beranda", default=True),
    ],
    "Alur Kerja": [
        st.Page("pages/1_Eksplorasi_Data.py", title="1 · Data"),
        st.Page("pages/2_Model_Integral.py", title="2 · Model & Integral"),
        st.Page("pages/4_Simulasi_Skenario.py", title="3 · Validasi & Simulasi"),
        st.Page("pages/5_Ekspor_Laporan.py", title="4 · Ekspor"),
    ],
    "Alat Tambahan": [
        st.Page("pages/3_Live_Capture.py", title="Live Capture"),
    ],
}

pg = st.navigation(pages)

state = get_active_state()
is_valid, status_msg = validate_dataset(state.df)

with st.sidebar:
    dot_cls = "valid" if is_valid else "invalid"
    safe_name = html.escape(state.dataset_name)
    safe_time = html.escape(state.time_unit)
    safe_rate = html.escape(state.rate_unit)

    st.markdown(
        f"""
        <div class="sidebar-dataset-card">
            <div class="sidebar-dataset-kicker">DATASET AKTIF</div>
            <div class="sidebar-dataset-name">
                <span class="status-dot {dot_cls}"></span>
                <span>{safe_name}</span>
            </div>
            <div class="sidebar-dataset-meta">
                {len(state.df)} titik &middot; [{state.domain_a:g}, {state.domain_b:g}] {safe_time}<br/>
                {safe_rate} &middot; d = {state.poly_degree}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if not is_valid:
        st.warning(status_msg)

pg.run()
flush_toast()
