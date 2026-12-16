"""Kerangka visual 'Risalah Hukum' untuk antarmuka Streamlit."""

import html
from datetime import date

import streamlit as st
from streamlit.delta_generator import DeltaGenerator

from ui.format_html import baris, bungkus, pesan, waktu_ringkas  # noqa: F401 (re-export)
from ui.komponen import format_tanggal

# Stylesheet statis (font lokal + token warna) yang disajikan dari apps/web/static.
URL_GAYA = "app/static/risalah.css"
# Daftar halaman aplikasi sesuai urutan navigasi di rail.
HALAMAN = ["Generate Kunci", "Tandatangani Dokumen", "Verifikasi Kontrak"]

def pasang_gaya() -> None:
    """Menyisipkan stylesheet 'Risalah Hukum' ke halaman Streamlit.

    Input: tidak ada.
    Proses: menulis tag <link> ke berkas statis risalah.css yang memuat
    @font-face lokal dan seluruh token visual.
    Output: tidak ada (efek samping di DOM).
    """
    st.markdown(f'<link rel="stylesheet" href="{URL_GAYA}">', unsafe_allow_html=True)

def rail() -> str:
    """Menggambar sidebar rail tinta dan mengembalikan halaman yang dipilih.

    Input: tidak ada.
    Proses: menulis merek, radio navigasi (label disembunyikan; nomor 01–03
    ditambahkan lewat CSS counter), dan catatan teknis di kaki rail.
    Output: nama halaman terpilih (salah satu isi HALAMAN).
    """
    with st.sidebar:
        # Merek: kata "Digital Signature" dalam Spectral + subjudul kecil berjarak.
        st.markdown(
            '<div class="ds-brand"><div class="ds-mark">Digital Signature</div>'
            '<div class="ds-sub">Risalah tanda tangan digital</div></div>',
            unsafe_allow_html=True,
        )
        # Radio native Streamlit direstyle menjadi daftar navigasi 01/02/03.
        halaman = st.radio("Navigasi", HALAMAN, label_visibility="collapsed", key="nav_utama")
        # Catatan kaki teknis dalam mono, menempel di dasar rail.
        st.markdown(
            '<div class="ds-rail-foot">RSA-2048 · PKCS#1 v1.5<br>SHA-256 · DOCX<br>Tanpa penyimpanan kunci</div>',
            unsafe_allow_html=True,
        )
    return halaman

def mulai_halaman(
    nomor: str,
    bagian: str,
    label_folio: str,
    judul: str,
    deskripsi_html: str,
    status: str,
    nada: str = "netral",
) -> DeltaGenerator:
    """Menggambar strip meta, margin folio §, judul, dan lead halaman.

    Input:
        nomor: nomor bagian "01"–"03".
        bagian: nama bagian untuk strip atas.
        label_folio: teks kecil di bawah § pada margin folio.
        judul: judul halaman (ditulis dalam Spectral).
        deskripsi_html: paragraf lead (HTML aman yang disusun pemanggil).
        status: teks stempel di margin folio.
        nada: warna stempel — "ok", "bad", atau "netral".
    Proses:
        menulis strip meta selebar konten, membuat dua kolom (margin folio
        bergaris kanan + kolom isi), lalu menulis judul dan lead di kolom isi.
    Output:
        objek kolom isi (DeltaGenerator) untuk diisi kontrol halaman.
    """
    tanggal = format_tanggal(date.today())  # tanggal hari ini dalam Bahasa Indonesia
    # Strip meta di atas: bagian aktif di kiri, nomor folio & tanggal di kanan.
    st.markdown(
        f'<div class="ds-topline"><div>Lembar kerja · <b>Bagian {nomor} — {html.escape(bagian)}</b></div>'
        f'<div>Folio {nomor} / 03 · {tanggal}</div></div>',
        unsafe_allow_html=True,
    )
    # Kolom kiri sempit untuk margin folio; kolom kanan untuk seluruh isi halaman.
    kolom_folio, kolom_isi = st.columns([1, 12], gap="small")
    with kolom_folio:
        # Margin folio: § besar, label kecil, dan stempel status berwarna state.
        st.markdown(
            f'<div class="ds-folio"><div class="ds-sec">§ {int(nomor)}</div>'
            f'<div class="ds-folio-lbl">{html.escape(label_folio)}</div>'
            f'<div class="ds-stamp {nada}">{html.escape(status)}</div></div>',
            unsafe_allow_html=True,
        )
    with kolom_isi:
        # Judul Spectral + lead; line-height & ukuran diatur stylesheet.
        st.markdown(
            f'<div class="ds-head"><h1>{html.escape(judul)}</h1>'
            f'<p class="ds-lead">{deskripsi_html}</p></div>',
            unsafe_allow_html=True,
        )
    return kolom_isi

def bab(nomor: str, judul: str) -> None:
    """Menulis judul pasal bergaris atas (mis. "§ 1 Dokumen") di kolom isi.

    Input: nomor pasal dan judulnya.
    Proses: menulis HTML .ds-bab dengan nomor mono oxblood dan judul kapital.
    Output: tidak ada.
    """
    st.markdown(
        f'<div class="ds-bab"><span>§ {html.escape(nomor)}</span>{html.escape(judul)}</div>',
        unsafe_allow_html=True,
    )

def mulai_pelat(kode: str, judul: str) -> DeltaGenerator:
    """Membuka kontainer pelat berbingkai tinta dengan kepala pelat.

    Input: kode folio pendek (kanan atas) dan judul pelat (serif).
    Proses: membuat st.container ber-key "pelat" (direstyle menjadi kotak
    bergaris tinta) lalu menulis kepala pelat berlatar tinta.
    Output: objek kontainer untuk diisi badan, tombol, dan kaki pelat.
    """
    kotak = st.container(key="pelat")
    with kotak:
        st.markdown(
            f'<div class="ds-plate-head"><b>{html.escape(judul)}</b>'
            f'<span>{html.escape(kode)}</span></div>',
            unsafe_allow_html=True,
        )
    return kotak

def badan_pelat(isi_html: str) -> None:
    """Menulis isi pelat (kumpulan baris/HTML) dalam pembungkus berpadding.

    Input: isi_html kumpulan baris .ds-row atau blok .ds-kosong.
    Proses: membungkus dengan div .ds-plate-body lalu menulis ke Streamlit.
    Output: tidak ada.
    """
    st.markdown(f'<div class="ds-plate-body">{isi_html}</div>', unsafe_allow_html=True)

def kaki_pelat(kiri: str, kanan: str) -> None:
    """Menulis baris kaki pelat berisi dua teks mono di kiri dan kanan.

    Input: teks kiri dan kanan (akan di-escape).
    Proses: menulis div .ds-plate-foot bergaris atas tipis.
    Output: tidak ada.
    """
    st.markdown(
        f'<div class="ds-plate-foot"><span>{html.escape(kiri)}</span>'
        f'<span>{html.escape(kanan)}</span></div>',
        unsafe_allow_html=True,
    )

