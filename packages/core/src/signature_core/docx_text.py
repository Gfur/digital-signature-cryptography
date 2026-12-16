"""Ekstraksi teks .docx: satu fungsi yang dipakai saat sign maupun verify."""

import io

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph


def buka_docx(docx_bytes: bytes):
    """Membuka bytes .docx menjadi objek Document python-docx.

    Input: docx_bytes adalah isi file .docx.
    Proses: membungkus bytes dengan BytesIO lalu meminta python-docx mem-parse.
    Output: objek Document; ValueError bila file bukan .docx yang valid.
    """
    try:
        # BytesIO membuat dokumen diproses di memori tanpa menyentuh file asli.
        return Document(io.BytesIO(docx_bytes))
    except Exception as galat:
        # Seragamkan semua kegagalan parsing menjadi pesan berbahasa Indonesia.
        raise ValueError("File bukan dokumen .docx yang valid.") from galat


def _teks_dari_induk(induk, dokumen) -> list[str]:
    """Mengumpulkan teks paragraf dan tabel secara rekursif sesuai urutan XML.

    Input:
        induk: elemen XML (body dokumen atau sel tabel) yang akan ditelusuri.
        dokumen: objek Document pemilik elemen (dibutuhkan python-docx).
    Proses:
        menelusuri anak elemen berurutan; paragraf diambil teksnya, tabel
        ditelusuri baris demi baris lalu tiap sel (termasuk tabel bersarang).
    Output:
        daftar string teks paragraf sesuai urutan bacaan dokumen.
    """
    hasil: list[str] = []
    for anak in induk.iterchildren():
        if anak.tag == qn("w:p"):
            # Paragraf biasa: .text menggabungkan seluruh run teks di dalamnya.
            hasil.append(Paragraph(anak, dokumen).text)
        elif anak.tag == qn("w:tbl"):
            # Tabel: baca tiap baris dan tiap elemen sel (w:tc) tepat sekali
            # agar sel hasil merge tidak terhitung ganda.
            tabel = Table(anak, dokumen)
            for baris in tabel.rows:
                for tc in baris._tr.tc_lst:
                    # Rekursi menangani paragraf, tabel bersarang, dan teks sel.
                    hasil.extend(_teks_dari_induk(tc, dokumen))
    return hasil


def ekstrak_teks_docx(docx_bytes: bytes) -> str:
    """Mengekstrak seluruh teks isi dokumen .docx (paragraf + tabel).

    Input: docx_bytes adalah isi file .docx.
    Proses: membuka dokumen, menelusuri body sesuai urutan (paragraf dan tabel
    termasuk tabel bersarang, termasuk tabel blok tanda tangan), lalu
    menggabungkan teks tiap paragraf dengan baris baru. Header, footer, dan
    text box/shape tidak termasuk (batas yang disengaja karena isi kontrak ada
    di paragraf & tabel). Gambar (termasuk QR di dalam sel) tidak menghasilkan
    teks.
    Output: string teks dokumen; ValueError bila file bukan .docx yang valid.
    """
    dokumen = buka_docx(docx_bytes)
    # Urutan bacaan ditentukan sekali di sini dan dipakai identik saat sign & verify.
    return "\n".join(_teks_dari_induk(dokumen.element.body, dokumen))
