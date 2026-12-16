"""Komponen UI yang dipakai ulang oleh beberapa halaman Streamlit."""

from datetime import date

import streamlit as st

# Nama bulan Indonesia untuk menampilkan tanggal kontrak secara formal.
NAMA_BULAN = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]


def input_kunci(label: str, contoh_nama_file: str) -> bytes | str | None:
    """Menampilkan dua cara memasukkan kunci: tempel teks PEM atau unggah file.

    Input:
        label: nama kunci untuk teks antarmuka, mis. "Kunci Privat".
        contoh_nama_file: contoh nama file yang disarankan, mis. "private_key.pem".
    Proses:
        membuat dua tab Streamlit; tab pertama berisi text_area untuk menempel
        PEM, tab kedua berisi file_uploader untuk mengunggah file kunci.
    Output:
        isi kunci (bytes dari file atau str dari text_area), atau None bila
        pengguna belum mengisi keduanya.
    """
    # Dua tab agar pengguna memilih salah satu cara; keduanya tidak wajib diisi.
    tab_tempel, tab_unggah = st.tabs([f"Tempel {label} (PEM)", f"Unggah File {label}"])
    with tab_tempel:
        # Tempat menempel isi kunci; key unik per label agar tidak bentrok antar halaman.
        teks = st.text_area(
            f"Tempel {label} format PEM",
            height=132,
            placeholder="-----BEGIN ...-----",
            key=f"tempel_{label}",
        )
    with tab_unggah:
        # Tempat mengunggah file .pem/.key/.txt; isinya dibaca sebagai bytes.
        berkas = st.file_uploader(
            f"Pilih file {contoh_nama_file}",
            type=["pem", "key", "txt"],
            key=f"unggah_{label}",
        )
    # File unggahan diprioritaskan bila ada; jika tidak, pakai teks yang ditempel.
    if berkas is not None:
        return berkas.getvalue()
    if teks.strip():
        return teks
    return None  # belum ada kunci yang dimasukkan


def format_tanggal(tanggal: date) -> str:
    """Mengubah objek tanggal menjadi teks tanggal berbahasa Indonesia.

    Input: tanggal bertipe datetime.date.
    Proses: menggabungkan nomor hari, nama bulan dari NAMA_BULAN, dan tahun.
    Output: string seperti "16 Desember 2026".
    """
    # Indeks bulan dikurangi satu karena list dimulai dari indeks 0.
    return f"{tanggal.day} {NAMA_BULAN[tanggal.month - 1]} {tanggal.year}"
