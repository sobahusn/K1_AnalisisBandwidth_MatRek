"""Pemilihan preset CSV, unggah CSV/XLSX, pengaturan satuan, dan editor tabel interaktif."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core.state_manager import (
    PRESET_DATASETS,
    RATE_UNITS,
    TIME_UNITS,
    clean_bandwidth_dataframe,
    get_active_state,
    load_preset_dataset,
    set_active_dataset,
    validate_dataset,
)
from core.ui import queue_toast, render_flat_card, render_page_header

state = get_active_state()

render_page_header(
    "Data & Eksplorasi",
    "Pilih dataset contoh, unggah berkas CSV/XLSX, atur satuan, dan sunting tabel pengamatan B(t).",
)

with st.container(border=True):
    st.subheader("Sumber Data & Satuan")
    tab_preset, tab_upload, tab_manual = st.tabs(
        ["Dataset Preset", "Unggah CSV / XLSX", "Input Manual Cepat"]
    )

    with tab_preset:
        preset_names = list(PRESET_DATASETS.keys())
        default_idx = (
            preset_names.index(state.dataset_name)
            if state.dataset_name in preset_names
            else 0
        )
        selected_preset = st.selectbox(
            "Pilih skenario data bawaan", options=preset_names, index=default_idx
        )
        st.caption(PRESET_DATASETS[selected_preset]["description"])

        if st.button("Muat Dataset Preset", type="primary"):
            df_preset, t_unit, r_unit = load_preset_dataset(selected_preset)
            set_active_dataset(
                df_preset, selected_preset, time_unit=t_unit, rate_unit=r_unit
            )
            queue_toast("Dataset preset berhasil diterapkan.")
            st.rerun()

    with tab_upload:
        st.markdown(
            "Berkas harus memuat minimal 2 kolom numerik: kolom pertama sebagai `waktu` dan kolom kedua sebagai `bandwidth`."
        )
        uploaded_file = st.file_uploader("Unggah berkas data", type=["csv", "xlsx"])
        if uploaded_file is not None:
            try:
                if uploaded_file.name.lower().endswith(".xlsx"):
                    raw_df = pd.read_excel(uploaded_file)
                else:
                    raw_df = pd.read_csv(uploaded_file)

                cleaned_df = clean_bandwidth_dataframe(raw_df)
                valid_upload, upload_msg = validate_dataset(cleaned_df)
                if not valid_upload:
                    st.error(f"Berkas gagal divalidasi: {upload_msg}")
                else:
                    st.dataframe(
                        cleaned_df.head(10), width="stretch", hide_index=True
                    )
                    if st.button("Terapkan Berkas Unggahan", type="primary"):
                        set_active_dataset(cleaned_df, f"Unggahan: {uploaded_file.name}")
                        queue_toast("File data berhasil diunggah dan diterapkan.")
                        st.rerun()
            except (
                OSError,
                UnicodeDecodeError,
                pd.errors.ParserError,
                pd.errors.EmptyDataError,
                ValueError,
            ) as exc:
                st.error(
                    f"Gagal membaca berkas. Pastikan format CSV atau XLSX tidak rusak. Detail: {exc}"
                )

    with tab_manual:
        st.markdown(
            "Masukkan angka dipisahkan koma (misalnya `0, 1, 2, 3, 4, 5, 6`) untuk langsung membentuk tabel baru."
        )
        in_col1, in_col2 = st.columns(2)
        raw_t_text = in_col1.text_input(
            "Deret Waktu (t)", placeholder="0, 1, 2, 3, 4, 5, 6"
        )
        raw_b_text = in_col2.text_input(
            "Deret Bandwidth B(t)", placeholder="2, 3, 5, 4, 7, 6, 3"
        )

        btn_col1, btn_col2 = st.columns(2)
        if btn_col1.button("Terapkan Input Manual", type="primary"):
            try:
                t_vals = [
                    float(x.strip())
                    for x in raw_t_text.replace(";", ",").split(",")
                    if x.strip()
                ]
                b_vals = [
                    float(x.strip())
                    for x in raw_b_text.replace(";", ",").split(",")
                    if x.strip()
                ]
                if len(t_vals) != len(b_vals):
                    st.error(
                        f"Jumlah titik tidak sama: waktu ({len(t_vals)}) vs bandwidth ({len(b_vals)})."
                    )
                else:
                    manual_df = clean_bandwidth_dataframe(
                        pd.DataFrame({"waktu": t_vals, "bandwidth": b_vals})
                    )
                    valid_manual, manual_msg = validate_dataset(manual_df)
                    if not valid_manual:
                        st.error(manual_msg)
                    else:
                        set_active_dataset(manual_df, "Input Manual Cepat")
                        queue_toast("Data input manual berhasil diterapkan.")
                        st.rerun()
            except ValueError:
                st.error("Format tidak valid. Pastikan hanya berisi angka dan tanda koma.")

        if btn_col2.button("Reset ke 3 Baris Kosong", type="secondary"):
            starter_df = pd.DataFrame(
                {"waktu": [0.0, 1.0, 2.0], "bandwidth": [0.0, 0.0, 0.0]}
            )
            set_active_dataset(starter_df, "Input Manual (Edit Tabel)")
            queue_toast("Tabel direset ke format kosong.")
            st.rerun()

    st.divider()
    unit_col1, unit_col2 = st.columns(2, gap="medium")
    time_options = list(TIME_UNITS.keys())
    rate_options = list(RATE_UNITS)

    chosen_time = unit_col1.selectbox(
        "Satuan Waktu (sumbu t)",
        options=time_options,
        index=time_options.index(state.time_unit) if state.time_unit in time_options else 0,
    )
    chosen_rate = unit_col2.selectbox(
        "Satuan Laju Transfer B(t)",
        options=rate_options,
        index=rate_options.index(state.rate_unit) if state.rate_unit in rate_options else 0,
    )

    if chosen_time != state.time_unit or chosen_rate != state.rate_unit:
        st.session_state["time_unit"] = chosen_time
        st.session_state["rate_unit"] = chosen_rate
        st.toast("Satuan analisis diperbarui.")

st.write("")

with st.container(border=True):
    st.subheader("Editor Tabel Data")
    edited_df = st.data_editor(
        state.df,
        num_rows="dynamic",
        width="stretch",
        column_config={
            "waktu": st.column_config.NumberColumn(
                label=f"Waktu ({chosen_time})",
                help="Nilai waktu pengamatan. Duplikat waktu akan dirata-rata otomatis saat disimpan.",
                format="%.2f",
            ),
            "bandwidth": st.column_config.NumberColumn(
                label=f"Bandwidth ({chosen_rate})",
                help="Laju transfer data non-negatif.",
                min_value=0.0,
                format="%.2f",
            ),
        },
        key="bandwidth_data_editor",
    )

    if st.button("Simpan Perubahan Tabel", type="primary"):
        cleaned_edit = clean_bandwidth_dataframe(edited_df)
        valid_edit, edit_msg = validate_dataset(cleaned_edit)
        if not valid_edit:
            st.error(edit_msg)
        else:
            set_active_dataset(
                cleaned_edit,
                dataset_name=state.dataset_name,
                time_unit=chosen_time,
                rate_unit=chosen_rate,
            )
            queue_toast("Perubahan tabel data berhasil disimpan.")
            st.rerun()

st.write("")

current_state = get_active_state()
is_valid, status_msg = validate_dataset(current_state.df)
if is_valid:
    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        render_flat_card("Jumlah Titik", f"{len(current_state.df)}", "Baris waktu unik")
    with c2:
        render_flat_card(
            "Durasi Total",
            f"{current_state.df['waktu'].max() - current_state.df['waktu'].min():g} {current_state.time_unit}",
            f"[{current_state.df['waktu'].min():g}, {current_state.df['waktu'].max():g}] {current_state.time_unit}",
        )
    with c3:
        render_flat_card(
            "Laju Minimum",
            f"{current_state.df['bandwidth'].min():.2f} {current_state.rate_unit}",
            "Batas bawah sampel",
        )
    with c4:
        render_flat_card(
            "Laju Maksimum",
            f"{current_state.df['bandwidth'].max():.2f} {current_state.rate_unit}",
            "Puncak terukur",
            subtitle_tone="valid",
        )
else:
    st.warning(status_msg)
