"""Test penandatanganan .docx: blok tabel contoh, QR murni, dan payload minimal."""

import io
import json

import pytest
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

from helpers_docx import buat_docx
from signature_core import (
    buat_pasangan_kunci,
    cari_payload_qr_docx,
    ekstrak_teks_docx,
    tanda_tangani_docx,
    verifikasi_docx,
)

# Teks yang dilarang muncul sebagai penanda/metadata segel (instruksi §3).
TEKS_TERLARANG = ("SEGEL", "Penandatangan:", "Waktu:", "Algoritma:", "pindai", "QR")


def _tandatangani(docx_bytes: bytes, private_pem: bytes, nama_hash: str = "SHA-256"):
    """Membungkus pemanggilan tanda_tangani_docx dengan identitas terisi.

    Input: bytes .docx, kunci privat, dan nama hash.
    Proses: memanggil core dengan pihak pertama "Budi Santoso" (NIP 19700101)
    dan pihak kedua "Andi Wijaya", waktu tetap agar hasil deterministik.
    Output: objek HasilTandaTangan.
    """
    return tanda_tangani_docx(
        docx_bytes,
        private_pem,
        "Budi Santoso",
        "Andi Wijaya",
        nama_hash,
        "NIP",
        "19700101",
        waktu="2026-12-16T10:00:00+07:00",
    )


def test_roundtrip_docx_valid(pasangan_kunci, docx_contoh) -> None:
    """Dokumen .docx yang ditandatangani dengan kunci benar harus VALID."""
    private_pem, public_pem = pasangan_kunci
    hasil = _tandatangani(docx_contoh, private_pem)
    verifikasi = verifikasi_docx(hasil.docx, public_pem)
    assert verifikasi.valid is True
    assert verifikasi.hash_dokumen == hasil.digest_hex
    assert verifikasi.hash_signature == hasil.digest_hex
    assert verifikasi.waktu == "2026-12-16T10:00:00+07:00"
    assert verifikasi.algoritma == "RSA-2048 + SHA-256"


def test_blok_tanda_tangan_2x6_tanpa_garis_dengan_qr_di_sel_gabungan(pasangan_kunci, docx_contoh) -> None:
    """Tabel akhir 2 kolom x 6 baris tanpa border, QR di sel merge kanan baris 2-4."""
    private_pem, _ = pasangan_kunci
    hasil = _tandatangani(docx_contoh, private_pem)
    dokumen = Document(io.BytesIO(hasil.docx))
    # Tabel terakhir adalah blok tanda tangan: 2 kolom x 6 baris, tanpa border.
    tabel = dokumen.tables[-1]
    assert len(tabel.rows) == 6 and len(tabel.columns) == 2
    assert tabel._tbl.tblPr.find(qn("w:tblBorders")) is None
    assert tabel.style is None or tabel.style.name == "Normal Table"
    # Baris 1: header "Pihak pertama," | "Pihak kedua,".
    assert tabel.cell(0, 0).text == "Pihak pertama,"
    assert tabel.cell(0, 1).text == "Pihak kedua,"
    # Baris 2-4 kolom kiri kosong; kolom kanan satu sel gabungan berisi QR.
    assert tabel.cell(1, 0).text == "" and tabel.cell(2, 0).text == "" and tabel.cell(3, 0).text == ""
    sel_qr = tabel.cell(1, 1)
    assert tabel.cell(2, 1)._tc is sel_qr._tc and tabel.cell(3, 1)._tc is sel_qr._tc
    assert sel_qr.text == ""
    assert sel_qr._tc.find(".//" + qn("w:drawing")) is not None
    # vMerge: restart di baris 2, lanjut (tanpa val) di baris 3-4.
    nilai_vmerge = [vm.get(qn("w:val")) for vm in sel_qr._tc.getparent().getparent().iter(qn("w:vMerge"))]
    assert nilai_vmerge == ["restart", None, None]
    # Baris 5: nama pihak pertama | nama pihak kedua; baris 6: identitas | kosong.
    assert tabel.cell(4, 0).text == "Budi Santoso"
    assert tabel.cell(4, 1).text == "Andi Wijaya"
    assert tabel.cell(5, 0).text == "NIP: 19700101"
    assert tabel.cell(5, 1).text == ""
    # Semua paragraf di semua sel berteks rata tengah.
    for baris in tabel.rows:
        for sel in baris.cells:
            assert all(p.alignment == WD_ALIGN_PARAGRAPH.CENTER for p in sel.paragraphs)
    # Hanya ada satu gambar (QR) di dalam sel, bukan paragraf di luar tabel.
    assert len(dokumen.inline_shapes) == 1
    for paragraf in dokumen.paragraphs:
        assert paragraf._p.find(".//" + qn("w:drawing")) is None
    # Tabel diletakkan di akhir isi dokumen (sebelum sectPr).
    tag = [anak.tag.split("}")[-1] for anak in dokumen.element.body.iterchildren()]
    assert [t for t in tag if t in ("p", "tbl")][-1] == "tbl"


def test_tidak_ada_teks_penanda_atau_metadata_segel(pasangan_kunci, docx_contoh) -> None:
    """Dokumen bertanda hanya berisi teks asli + teks tabel tanda tangan, tanpa metadata."""
    private_pem, _ = pasangan_kunci
    teks = ekstrak_teks_docx(_tandatangani(docx_contoh, private_pem).docx)
    # Tidak boleh ada penanda, placeholder QR, atau label metadata segel apa pun.
    for terlarang in TEKS_TERLARANG:
        assert terlarang not in teks
    # Teks asli dan teks tabel tanda tangan tetap ada.
    for baris in ["Pihak pertama,", "Pihak kedua,", "Budi Santoso", "Andi Wijaya", "NIP: 19700101"]:
        assert baris in teks.splitlines()
    assert "Para pihak sepakat untuk bekerja sama dalam pengembangan aplikasi digital." in teks


def test_baris_identitas_hanya_diisi_jika_label_dan_nilai_terisi(pasangan_kunci, docx_contoh) -> None:
    """Jika label atau nilai identitas kosong, sel identitas dibiarkan kosong."""
    private_pem, _ = pasangan_kunci
    # Tiga kombinasi kosong: label saja, nilai saja, dan keduanya kosong.
    for label, nilai in [("NIP", ""), ("", "19700101"), ("", "")]:
        hasil = tanda_tangani_docx(
            docx_contoh, private_pem, "Budi Santoso", "Andi Wijaya", label_identitas=label, nilai_identitas=nilai
        )
        tabel = Document(io.BytesIO(hasil.docx)).tables[-1]
        # Struktur tabel tetap 6 baris; sel identitas (baris 6 kiri) kosong.
        assert len(tabel.rows) == 6
        assert tabel.cell(5, 0).text == ""
        assert tabel.cell(5, 1).text == ""


def test_payload_qr_minimal_waktu_algoritma_signature(pasangan_kunci, docx_contoh) -> None:
    """QR hanya memuat JSON {waktu, algoritma, signature}; nama tidak masuk QR."""
    private_pem, _ = pasangan_kunci
    hasil = _tandatangani(docx_contoh, private_pem, "SHA3-256")
    payload_qr = cari_payload_qr_docx(hasil.docx)
    assert payload_qr == hasil.payload_qr
    payload = json.loads(payload_qr)
    # Tepat tiga field minimal, tanpa nama pihak atau field lain.
    assert set(payload.keys()) == {"waktu", "algoritma", "signature"}
    assert payload["waktu"] == hasil.waktu
    assert payload["algoritma"] == "RSA-2048 + SHA3-256"
    assert payload["signature"] == hasil.signature_base64
    assert "Budi" not in payload_qr and "Andi" not in payload_qr


def test_file_asli_tidak_pernah_diubah_dan_isi_asli_utuh(pasangan_kunci, docx_contoh) -> None:
    """Penandatanganan hanya menghasilkan salinan baru; file asli tetap utuh."""
    private_pem, _ = pasangan_kunci
    sebelum = bytes(docx_contoh)  # salinan untuk membandingkan
    asli = Document(io.BytesIO(docx_contoh))
    hasil = _tandatangani(docx_contoh, private_pem)
    bertanda = Document(io.BytesIO(hasil.docx))
    # Bytes masukan tidak berubah dan dokumen hasil adalah file baru.
    assert docx_contoh == sebelum
    assert hasil.docx != docx_contoh
    # Paragraf & tabel asli tetap sama persis di awal dokumen.
    jumlah_paragraf = len(asli.paragraphs)
    assert [p.text for p in bertanda.paragraphs[:jumlah_paragraf]] == [p.text for p in asli.paragraphs]
    isi_tabel = lambda d: [[sel.text for sel in baris.cells] for baris in d.tables[0].rows]  # noqa: E731
    assert isi_tabel(bertanda) == isi_tabel(asli)


def test_input_tidak_valid_ditolak(pasangan_kunci, docx_contoh) -> None:
    """Nama kosong, hash asing, dokumen kosong, atau bukan .docx harus ditolak."""
    private_pem, _ = pasangan_kunci
    with pytest.raises(ValueError):
        tanda_tangani_docx(docx_contoh, private_pem, " ", "Andi Wijaya")
    with pytest.raises(ValueError):
        tanda_tangani_docx(docx_contoh, private_pem, "Budi Santoso", " ")
    with pytest.raises(ValueError):
        tanda_tangani_docx(docx_contoh, private_pem, "Budi Santoso", "Andi Wijaya", "MD5")
    # Dokumen yang hanya berisi paragraf kosong tidak punya teks isi.
    with pytest.raises(ValueError):
        tanda_tangani_docx(buat_docx(paragraf=["", "   "]), private_pem, "Budi Santoso", "Andi Wijaya")
    with pytest.raises(ValueError):
        tanda_tangani_docx(b"bukan docx", private_pem, "Budi Santoso", "Andi Wijaya")


def test_teks_unicode_dan_rsa_4096_valid() -> None:
    """Nama Unicode dan kunci RSA-4096 (QR lebih padat) tetap roundtrip VALID."""
    kontrak = buat_docx(
        paragraf=["Perjanjian — “Edisi Khusus”", "Pihak Pertama: José Müller, Bandung"],
        tabel=[["Nilai kontrak", "Rp 10.000.000,—"]],
    )
    private_pem, public_pem = buat_pasangan_kunci(4096)
    hasil = tanda_tangani_docx(kontrak, private_pem, "José Müller", "Siti Aminah", "SHA-512")
    verifikasi = verifikasi_docx(hasil.docx, public_pem)
    assert verifikasi.valid is True
    assert verifikasi.algoritma == "RSA-4096 + SHA-512"
