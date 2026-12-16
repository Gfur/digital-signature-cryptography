"""Pembantu format HTML & waktu untuk komponen 'Risalah Hukum'."""

import html
from datetime import datetime

import streamlit as st


def bungkus(teks: str, lebar: int = 36) -> str:
    """Memecah teks panjang (hex/base64) menjadi baris berlebar tetap.

    Input: teks mentah dan panjang potongan per baris.
    Proses: memotong teks tiap `lebar` karakter, meng-escape HTML, lalu
    menyambungkannya dengan <br> agar mudah dibaca di kolom pelat.
    Output: string HTML aman siap disisipkan.
    """
    if not teks:
        return ""
    # Potong per lebar karakter; escape mencegah karakter khusus merusak HTML.
    baris_teks = [html.escape(teks[i : i + lebar]) for i in range(0, len(teks), lebar)]
    return "<br>".join(baris_teks)


def baris(kunci: str, nilai_html: str, kelas_v: str = "") -> str:
    """Mengembalikan HTML satu baris kunci–nilai untuk badan pelat.

    Input: label kunci, nilai (HTML aman), dan kelas tambahan untuk nilai.
    Proses: menyusun grid dua kolom label kapital + nilai mono.
    Output: string HTML satu baris .ds-row.
    """
    return (
        f'<div class="ds-row"><div class="ds-k">{html.escape(kunci)}</div>'
        f'<div class="ds-v {kelas_v}">{nilai_html}</div></div>'
    )


def waktu_ringkas(waktu_iso: str | None) -> str:
    """Mengubah timestamp ISO 8601 menjadi teks ringkas berzona waktu.

    Input: string waktu ISO 8601 (boleh None, mis. bila QR tidak terbaca).
    Proses: mem-parse dengan datetime.fromisoformat lalu memformat tanggal,
    jam, dan offset zona waktu menjadi "dd.mm.yyyy · HH:MM UTC±hh:mm".
    Output: string ringkas; teks asli dikembalikan bila format tidak dikenal.
    """
    if not waktu_iso:
        return "(tidak tersedia)"
    try:
        saat = datetime.fromisoformat(waktu_iso)  # parsing aman untuk format ISO
    except ValueError:
        return waktu_iso  # biarkan apa adanya bila bukan ISO 8601
    offset = saat.strftime("%z")  # mis. "+0700"
    # Sisipkan titik dua pada offset agar terbaca sebagai UTC+07:00.
    zona = f"UTC{offset[:3]}:{offset[3:]}" if offset else ""
    return f"{saat:%d.%m.%Y · %H:%M} {zona}".strip()


def pesan(nada: str, judul: str, teks: str) -> None:
    """Menampilkan kotak pesan bergaris (gagal/berhasil/info) berbahasa Indonesia.

    Input: nada ("bad", "ok", "info"), judul pendek, dan teks penjelasan.
    Proses: menulis HTML .ds-alert dengan border penuh dan warna state.
    Output: tidak ada.
    """
    st.markdown(
        f'<div class="ds-alert {nada}"><b>{html.escape(judul)}</b>{html.escape(teks)}</div>',
        unsafe_allow_html=True,
    )
