"""Test unit untuk ekstraksi teks .docx (paragraf + tabel)."""

import io

import pytest
from docx import Document

from helpers_docx import buat_docx
from signature_core import ekstrak_teks_docx


def test_ekstrak_teks_membaca_paragraf_dan_tabel_berurutan() -> None:
    """Teks paragraf lalu isi tabel harus terbaca sesuai urutan dokumen."""
    docx = buat_docx(
        paragraf=["Judul Kontrak", "Pembuka perjanjian."],
        tabel=[
            ["Ketentuan", "Nilai"],
            ["Nilai kontrak", "Rp 25.000.000"],
        ],
    )
    teks = ekstrak_teks_docx(docx)
    # Urutan: semua paragraf dulu, lalu sel tabel baris demi baris.
    assert teks.splitlines() == [
        "Judul Kontrak",
        "Pembuka perjanjian.",
        "Ketentuan",
        "Nilai",
        "Nilai kontrak",
        "Rp 25.000.000",
    ]


def test_ekstrak_teks_membaca_tabel_bersarang() -> None:
    """Tabel di dalam sel tabel juga harus ikut terbaca (rekursif)."""
    dokumen = Document()
    dokumen.add_paragraph("Induk")
    luar = dokumen.add_table(rows=1, cols=1)
    sel_luar = luar.cell(0, 0)
    sel_luar.paragraphs[0].text = "Sebelum tabel dalam"
    dalam = sel_luar.add_table(rows=1, cols=1)
    dalam.cell(0, 0).text = "Isi tabel dalam"
    keluaran = io.BytesIO()
    dokumen.save(keluaran)
    teks = ekstrak_teks_docx(keluaran.getvalue())
    # Teks tabel bersarang ikut terbaca di antara paragraf sel luarnya.
    assert teks.splitlines() == ["Induk", "Sebelum tabel dalam", "Isi tabel dalam"]


def test_header_dan_footer_tidak_ikut_diekstrak() -> None:
    """Header/footer adalah batas yang disengaja: tidak ikut di-hash."""
    dokumen = Document()
    dokumen.add_paragraph("Isi utama kontrak")
    # Teks di header dan footer section pertama tidak boleh muncul di ekstraksi.
    dokumen.sections[0].header.paragraphs[0].text = "HEADER RAHASIA"
    dokumen.sections[0].footer.paragraphs[0].text = "FOOTER RAHASIA"
    keluaran = io.BytesIO()
    dokumen.save(keluaran)
    teks = ekstrak_teks_docx(keluaran.getvalue())
    assert teks == "Isi utama kontrak"


def test_ekstrak_menolak_byte_bukan_docx() -> None:
    """Byte yang bukan file .docx harus memicu ValueError berbahasa Indonesia."""
    with pytest.raises(ValueError):
        ekstrak_teks_docx(b"ini bukan file docx")
