"""Test verifikasi .docx: roundtrip, isi/nama/identitas diubah, QR ditukar."""

from helpers_docx import (
    buat_docx,
    tukar_qr,
    ubah_paragraf,
    ubah_paragraf_sel,
    ubah_sel_tabel,
)
from signature_core import NAMA_HASH, tanda_tangani_docx, verifikasi_docx

PARAGRAF_ASLI = "Para pihak sepakat untuk bekerja sama dalam pengembangan aplikasi digital."


def _tandatangani(docx_bytes: bytes, private_pem: bytes, nama_hash: str = "SHA-256"):
    """Menandatangani dokumen contoh dengan identitas pihak pertama terisi.

    Input: bytes .docx, kunci privat, dan nama hash.
    Proses: memanggil core dengan pihak "Budi Santoso" (NIP 19700101) dan
    "Andi Wijaya".
    Output: objek HasilTandaTangan.
    """
    return tanda_tangani_docx(
        docx_bytes, private_pem, "Budi Santoso", "Andi Wijaya", nama_hash, "NIP", "19700101"
    )


def test_roundtrip_valid_untuk_semua_hash(pasangan_kunci, docx_contoh) -> None:
    """Keempat fungsi hash yang ditawarkan harus menghasilkan dokumen VALID."""
    private_pem, public_pem = pasangan_kunci
    for nama_hash in NAMA_HASH:
        hasil = _tandatangani(docx_contoh, private_pem, nama_hash)
        verifikasi = verifikasi_docx(hasil.docx, public_pem)
        assert verifikasi.valid is True, f"Gagal untuk {nama_hash}: {verifikasi.alasan}"
        assert verifikasi.algoritma == f"RSA-2048 + {nama_hash}"


def test_satu_karakter_isi_diubah_tidak_valid(pasangan_kunci, docx_contoh) -> None:
    """Mengubah satu huruf pada isi .docx harus membuat verifikasi TIDAK VALID."""
    private_pem, public_pem = pasangan_kunci
    hasil = _tandatangani(docx_contoh, private_pem)
    # Simulasi pengguna mengedit satu karakter di Word/LibreOffice lalu menyimpan.
    docx_ubah = ubah_paragraf(
        hasil.docx,
        PARAGRAF_ASLI,
        "Para pihak sepakat untuk bekerja sama dalam pengembangan aplikasi digitaL.",
    )
    verifikasi = verifikasi_docx(docx_ubah, public_pem)
    assert verifikasi.valid is False
    # QR tetap terbaca; digest signature milik dokumen asli, digest dokumen berbeda.
    assert verifikasi.hash_signature == hasil.digest_hex
    assert verifikasi.hash_dokumen != verifikasi.hash_signature


def test_teks_tabel_diubah_tidak_valid(pasangan_kunci, docx_contoh) -> None:
    """Mengubah isi tabel asli juga harus mengubah digest -> TIDAK VALID."""
    private_pem, public_pem = pasangan_kunci
    hasil = _tandatangani(docx_contoh, private_pem)
    # Ganti nominal di sel tabel asli (tabel 0, baris 1, kolom 1).
    docx_ubah = ubah_sel_tabel(hasil.docx, 1, 1, "Rp 26.000.000")
    verifikasi = verifikasi_docx(docx_ubah, public_pem)
    assert verifikasi.valid is False
    assert verifikasi.hash_signature == hasil.digest_hex
    assert verifikasi.hash_dokumen != verifikasi.hash_signature


def test_nama_pihak_diubah_tidak_valid(pasangan_kunci, docx_contoh) -> None:
    """Mengubah satu karakter nama pihak di blok tanda tangan -> TIDAK VALID."""
    private_pem, public_pem = pasangan_kunci
    hasil = _tandatangani(docx_contoh, private_pem)
    # Tabel terakhir (-1) adalah blok tanda tangan; baris 5 (indeks 4) berisi nama.
    docx_ubah = ubah_paragraf_sel(hasil.docx, -1, 4, 1, "Andi Wijaya", "Andi Wijay4")
    verifikasi = verifikasi_docx(docx_ubah, public_pem)
    assert verifikasi.valid is False
    assert verifikasi.hash_signature == hasil.digest_hex
    assert verifikasi.hash_dokumen != verifikasi.hash_signature


def test_identitas_pihak_diubah_tidak_valid(pasangan_kunci, docx_contoh) -> None:
    """Mengubah satu karakter identitas pihak pertama -> TIDAK VALID."""
    private_pem, public_pem = pasangan_kunci
    hasil = _tandatangani(docx_contoh, private_pem)
    # Sel kiri baris 6 (indeks 5) blok tanda tangan berisi baris identitas.
    docx_ubah = ubah_paragraf_sel(hasil.docx, -1, 5, 0, "NIP: 19700101", "NIP: 19700102")
    verifikasi = verifikasi_docx(docx_ubah, public_pem)
    assert verifikasi.valid is False
    assert verifikasi.hash_signature == hasil.digest_hex
    assert verifikasi.hash_dokumen != verifikasi.hash_signature


def test_qr_dipindah_dari_dokumen_lain_tidak_valid(pasangan_kunci, docx_contoh) -> None:
    """Menukar segel QR dari dokumen A ke dokumen B harus TIDAK VALID."""
    private_pem, public_pem = pasangan_kunci
    dokumen_a = _tandatangani(docx_contoh, private_pem)
    # Dokumen B: isi berbeda, ditandatangani kunci yang sama.
    kontrak_b = buat_docx(
        paragraf=["PERJANJIAN SEWA MENYEWA KANTOR", "Pihak Pertama: Budi Santoso, Jakarta"],
        tabel=[["Sewa bulanan", "Rp 5.000.000"]],
    )
    dokumen_b = _tandatangani(kontrak_b, private_pem)
    # Tempel gambar QR milik dokumen A ke arsip .docx dokumen B.
    docx_tukar = tukar_qr(dokumen_a.docx, dokumen_b.docx)
    verifikasi = verifikasi_docx(docx_tukar, public_pem)
    assert verifikasi.valid is False
    # Signature QR A sah dengan kunci ini, tetapi digest-nya milik dokumen A.
    assert verifikasi.hash_signature == dokumen_a.digest_hex
    assert verifikasi.hash_dokumen == dokumen_b.digest_hex
    assert verifikasi.hash_dokumen != verifikasi.hash_signature
