"""Test verifikasi .docx untuk kasus negatif dan media tambahan."""

import pytest

from helpers_docx import buat_docx, buat_png_warna
from signature_core import tanda_tangani_docx, verifikasi_docx


def _tandatangani(docx_bytes: bytes, private_pem: bytes):
    """Menandatangani dokumen contoh dengan pihak "Budi Santoso" & "Andi Wijaya".

    Input: bytes .docx dan kunci privat.
    Proses: memanggil core dengan hash default SHA-256.
    Output: objek HasilTandaTangan.
    """
    return tanda_tangani_docx(docx_bytes, private_pem, "Budi Santoso", "Andi Wijaya")


def test_kunci_publik_salah_tidak_valid(pasangan_kunci, pasangan_kunci_lain, docx_contoh) -> None:
    """Verifikasi dengan kunci publik bukan pasangan penandatangan harus gagal."""
    private_pem, _ = pasangan_kunci
    public_salah = pasangan_kunci_lain[1]
    hasil = _tandatangani(docx_contoh, private_pem)
    verifikasi = verifikasi_docx(hasil.docx, public_salah)
    assert verifikasi.valid is False
    # Digest dari signature tidak bisa dipulihkan dengan kunci publik yang salah.
    assert verifikasi.hash_signature is None
    assert verifikasi.hash_dokumen == hasil.digest_hex


def test_docx_tanpa_segel_tidak_valid(pasangan_kunci, docx_contoh) -> None:
    """Dokumen .docx yang belum ditandatangani (tanpa QR) harus TIDAK VALID."""
    _, public_pem = pasangan_kunci
    verifikasi = verifikasi_docx(docx_contoh, public_pem)
    assert verifikasi.valid is False
    assert "QR" in verifikasi.alasan


def test_docx_dengan_gambar_lain_tetap_valid(pasangan_kunci) -> None:
    """Gambar non-QR (mis. logo) tidak mengganggu pencarian QR di media lain."""
    private_pem, public_pem = pasangan_kunci
    # Logo polos ditambahkan lebih dulu sehingga QR menjadi media kedua.
    dokumen = buat_docx(
        paragraf=["Kontrak dengan logo perusahaan", "Isi perjanjian kerja sama."],
        gambar=buat_png_warna("blue"),
    )
    hasil = _tandatangani(dokumen, private_pem)
    verifikasi = verifikasi_docx(hasil.docx, public_pem)
    assert verifikasi.valid is True


def test_kunci_publik_format_salah_error(pasangan_kunci, docx_contoh) -> None:
    """Kunci publik yang bukan PEM valid harus memicu ValueError."""
    private_pem, _ = pasangan_kunci
    hasil = _tandatangani(docx_contoh, private_pem)
    with pytest.raises(ValueError):
        verifikasi_docx(hasil.docx, "bukan kunci publik")


def test_file_bukan_docx_tidak_valid(pasangan_kunci) -> None:
    """Byte yang bukan .docx harus menghasilkan TIDAK VALID, bukan crash."""
    _, public_pem = pasangan_kunci
    verifikasi = verifikasi_docx(b"ini bukan file docx", public_pem)
    assert verifikasi.valid is False
    assert "docx" in verifikasi.alasan
