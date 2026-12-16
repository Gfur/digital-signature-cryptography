"""Test unit untuk kunci RSA, normalisasi hash, dan tanda tangan digest."""

import pytest

from signature_core import (
    NAMA_HASH,
    buat_pasangan_kunci,
    hash_teks,
    muat_kunci_privat,
    muat_kunci_publik,
    pulihkan_digest,
    tandatangani_digest,
    verifikasi_digest,
)


def test_buat_pasangan_kunci_menghasilkan_pem_rsa() -> None:
    """Kunci baru harus berupa PEM dan bisa dimuat kembali sebagai RSA 2048."""
    private_pem, public_pem = buat_pasangan_kunci(2048)
    # Format PEM yang dihasilkan memuat penanda standar private/public key.
    assert b"-----BEGIN PRIVATE KEY-----" in private_pem
    assert b"-----BEGIN PUBLIC KEY-----" in public_pem
    # Muat ulang membuktikan PEM valid dan ukurannya sesuai permintaan.
    assert muat_kunci_privat(private_pem).key_size == 2048
    assert muat_kunci_publik(public_pem).key_size == 2048


def test_ukuran_kunci_tidak_didukung_ditolak() -> None:
    """Ukuran kunci di luar 2048/4096 harus ditolak dengan ValueError."""
    with pytest.raises(ValueError):
        buat_pasangan_kunci(1024)


def test_muat_kunci_menolak_teks_salah() -> None:
    """Teks bukan PEM atau kunci dengan tipe salah harus memicu ValueError."""
    with pytest.raises(ValueError):
        muat_kunci_privat("bukan kunci")
    with pytest.raises(ValueError):
        muat_kunci_publik("bukan kunci")
    # Kunci publik yang dimasukkan sebagai kunci privat juga harus ditolak.
    private_pem, public_pem = buat_pasangan_kunci(2048)
    with pytest.raises(ValueError):
        muat_kunci_privat(public_pem)
    with pytest.raises(ValueError):
        muat_kunci_publik(private_pem)


def test_hash_teks_mengabaikan_semua_whitespace() -> None:
    """Dua teks yang hanya berbeda whitespace harus menghasilkan digest sama."""
    # Perbedaan spasi, tab, dan baris baru tidak boleh mengubah digest.
    assert hash_teks("Halo dunia\n\tini kontrak") == hash_teks("Haloduniainikontrak")
    # Mengubah satu huruf tetap mengubah digest.
    assert hash_teks("kontrak A") != hash_teks("kontrak B")


def test_hash_teks_semua_algoritma_didukung() -> None:
    """Setiap algoritma di NAMA_HASH menghasilkan digest dengan panjang benar."""
    # Panjang digest (byte) sesuai spesifikasi masing-masing fungsi hash.
    panjang = {"SHA-256": 32, "SHA-384": 48, "SHA-512": 64, "SHA3-256": 32}
    for nama in NAMA_HASH:
        assert len(hash_teks("contoh isi kontrak", nama)) == panjang[nama]


def test_hash_tidak_didukung_ditolak() -> None:
    """Nama hash yang tidak dikenal harus memicu ValueError."""
    with pytest.raises(ValueError):
        hash_teks("contoh", "MD5")


def test_tandatangan_dan_verifikasi_digest_semua_hash(pasangan_kunci) -> None:
    """Signature valid untuk digest asli, gugur bila digest diubah."""
    private_pem, public_pem = pasangan_kunci
    kunci_privat = muat_kunci_privat(private_pem)
    kunci_publik = muat_kunci_publik(public_pem)
    for nama in NAMA_HASH:
        digest = hash_teks(f"Isi kontrak untuk {nama}", nama)
        signature = tandatangani_digest(digest, kunci_privat, nama)
        # Digest asli harus lolos verifikasi.
        assert verifikasi_digest(digest, signature, kunci_publik, nama) is True
        # Digest yang diubah satu bit harus gagal.
        digest_palsu = bytes([digest[0] ^ 0xFF]) + digest[1:]
        assert verifikasi_digest(digest_palsu, signature, kunci_publik, nama) is False


def test_pulihkan_digest_dan_kunci_salah(pasangan_kunci, pasangan_kunci_lain) -> None:
    """Digest bisa dipulihkan dengan kunci benar, gagal dengan kunci lain."""
    private_pem, public_pem = pasangan_kunci
    kunci_privat = muat_kunci_privat(private_pem)
    kunci_publik = muat_kunci_publik(public_pem)
    kunci_publik_lain = muat_kunci_publik(pasangan_kunci_lain[1])
    digest = hash_teks("Kontrak rahasia", "SHA-256")
    signature = tandatangani_digest(digest, kunci_privat, "SHA-256")
    # Kunci publik pasangan penandatangan memulihkan digest yang sama persis.
    assert pulihkan_digest(signature, kunci_publik, "SHA-256") == digest
    # Kunci publik lain tidak bisa membuka signature (padding tidak valid).
    assert pulihkan_digest(signature, kunci_publik_lain, "SHA-256") is None
