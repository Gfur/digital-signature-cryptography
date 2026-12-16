"""Entry point aplikasi Streamlit: kerangka 'Risalah Hukum' dan navigasi 3 halaman."""

import streamlit as st

from ui import kunci, tanda_tangan, tampilan, verifikasi

# Konfigurasi halaman harus dipanggil paling awal sebelum elemen lain digambar.
st.set_page_config(
    page_title="Digital Signature — Dokumen .docx",
    layout="wide",
    initial_sidebar_state="auto",
)

# Sisipkan stylesheet statis (font lokal, token warna, komponen Risalah Hukum).
tampilan.pasang_gaya()

# Rail tinta di kiri berisi merek, navigasi 01–03, dan catatan teknis.
halaman = tampilan.rail()

# Seluruh isi halaman dibungkus container ber-key "halaman" untuk scoping CSS.
with st.container(key="halaman"):
    # Panggil fungsi tampilkan() milik halaman yang dipilih pengguna.
    if halaman == "Generate Kunci":
        kunci.tampilkan()
    elif halaman == "Tandatangani Dokumen":
        tanda_tangan.tampilkan()
    else:
        verifikasi.tampilkan()
