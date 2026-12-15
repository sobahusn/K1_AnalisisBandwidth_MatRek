"""Entry point utama aplikasi Streamlit dengan router st.navigation() dan Tema Editorial Ilmiah."""

from __future__ import annotations

import html

import streamlit as st

from core.state_manager import get_active_state, init_session_state, validate_dataset

st.set_page_config(
    page_title="K1-Matrek | Analisis Luas di Bawah Kurva",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500;6..72,600;6..72,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

        :root {
            --bg-canvas: #FAF7F2;
            --bg-sidebar: #F4EFE6;
            --bg-card: #FFFFFF;
            --bg-muted: #EFE8DF;
            --border-hairline: #E7E0D6;
            --accent-primary: #7C2D12;
            --accent-hover: #612214;
            --text-primary: #1C1917;
            --text-secondary: #6B625B;
            --status-valid: #1F6F54;
            --status-invalid: #B91C1C;
        }

        html, body, [class*="css"], .stApp {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            color: var(--text-primary);
            background-color: var(--bg-canvas);
        }

        .block-container {
            padding: 1.75rem 2.25rem 2.5rem 2.25rem;
            max-width: 1360px;
        }

        /* Sembunyikan dekorasi & tombol Deploy, tetap sisakan toggle sidebar */
        [data-testid="stAppDeployButton"],
        [data-testid="stDecoration"],
        #MainMenu {
            display: none !important;
        }
        header[data-testid="stHeader"] {
            background: transparent !important;
        }

        h1, h2, h3, .editorial-page-header h1, .brand-title {
            font-family: 'Newsreader', Georgia, serif !important;
            color: var(--text-primary);
            letter-spacing: -0.015em;
        }

        .editorial-page-header {
            margin-bottom: 1.25rem;
        }
        .editorial-page-header h1 {
            font-size: 2.15rem;
            font-weight: 600;
            line-height: 1.15;
            margin: 0 0 0.3rem 0;
        }
        .editorial-subtitle {
            font-size: 0.95rem;
            color: var(--text-secondary);
            margin: 0;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: var(--bg-sidebar);
            border-right: 1px solid var(--border-hairline);
            min-width: 250px;
            max-width: 270px;
        }
        [data-testid="stSidebarHeader"] {
            padding-bottom: 0.1rem;
            margin-bottom: 0;
        }
        [data-testid="stSidebarNav"]::before {
            content: "K1-Matrek";
            display: block;
            font-family: 'Newsreader', Georgia, serif;
            font-size: 1.5rem;
            font-weight: 700;
            line-height: 1.15;
            color: var(--text-primary);
            padding: 0.2rem 1.25rem 0.15rem 1.25rem;
        }
        [data-testid="stSidebarNav"] > ul::before {
            content: "Analisis Luas di Bawah Kurva";
            display: block;
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 0.78rem;
            font-weight: 400;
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
            padding: 0.42rem 0.7rem !important;
            margin: 0.1rem 0 !important;
            color: var(--text-primary) !important;
            font-weight: 500 !important;
            font-size: 0.9rem !important;
        }
        [data-testid="stSidebarNavLink"]:hover {
            background-color: var(--bg-muted) !important;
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
            background-color: var(--bg-muted);
            border: 1px solid #DFD5C8;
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
            font-size: 0.88rem;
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
            background-color: var(--status-invalid);
        }
        .sidebar-dataset-meta {
            font-size: 0.78rem;
            color: var(--text-secondary);
            line-height: 1.45;
        }

        /* Bordered containers */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: var(--bg-card);
            border: 1px solid var(--border-hairline) !important;
            border-radius: 8px !important;
            box-shadow: none !important;
        }

        /* Editorial summary cards */
        .editorial-card {
            border-radius: 8px;
            padding: 0.95rem 1.1rem;
            min-height: 108px;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: none;
        }
        .editorial-card.tone-sage {
            background-color: #EAF2EC;
            border: 1px solid #D4E4D8;
        }
        .editorial-card.tone-peach {
            background-color: #F9EFE5;
            border: 1px solid #EAD8C7;
        }
        .editorial-card.tone-stone {
            background-color: #F3EFEA;
            border: 1px solid #E3DCD2;
        }
        .editorial-card.tone-white {
            background-color: #FFFFFF;
            border: 1px solid #E7E0D6;
        }
        .editorial-card-label {
            font-size: 0.78rem;
            font-weight: 500;
            color: var(--text-secondary);
            margin-bottom: 0.3rem;
        }
        .editorial-card-value {
            font-family: 'Newsreader', Georgia, serif;
            font-size: 1.45rem;
            font-weight: 700;
            color: var(--text-primary);
            line-height: 1.2;
            font-variant-numeric: tabular-nums;
            word-break: break-word;
        }
        .editorial-card-sub {
            font-size: 0.76rem;
            color: var(--text-secondary);
            margin-top: 0.35rem;
            font-variant-numeric: tabular-nums;
        }
        .editorial-card-sub.accent {
            color: var(--status-valid);
            font-weight: 600;
        }

        /* Native st.metric tabular alignment */
        [data-testid="stMetric"] {
            background-color: var(--bg-card);
            border: 1px solid var(--border-hairline);
            border-radius: 8px;
            padding: 0.8rem 0.95rem;
        }
        [data-testid="stMetricValue"] {
            font-family: 'Newsreader', Georgia, serif;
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
            transition: background-color 0.15s ease, border-color 0.15s ease;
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
            background-color: var(--bg-card) !important;
            border: 1px solid var(--border-hairline) !important;
            color: var(--text-primary) !important;
        }
        .stButton > button[kind="secondary"]:hover, .stDownloadButton > button[kind="secondary"]:hover {
            background-color: var(--bg-muted) !important;
            border-color: #D7CEC2 !important;
        }

        /* Segmented control & tabs: controlled editorial radius */
        [data-baseweb="button-group"] {
            background-color: var(--bg-muted);
            padding: 3px;
            border-radius: 8px;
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
            background-color: var(--bg-card);
            border: 1px solid var(--border-hairline) !important;
            border-radius: 8px !important;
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
