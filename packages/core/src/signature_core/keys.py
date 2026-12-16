"""Operasi kunci RSA: membuat pasangan kunci dan memuatnya dari teks PEM."""

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

# Ukuran kunci yang ditawarkan aplikasi (bit); 2048 adalah minimum aman saat ini.
UKURAN_KUNCI = (2048, 4096)


def buat_pasangan_kunci(ukuran: int = 2048) -> tuple[bytes, bytes]:
    """Membuat pasangan kunci RSA baru.

    Input:
        ukuran: panjang modulus dalam bit, harus salah satu dari UKURAN_KUNCI.
    Proses:
        meminta library `cryptography` membangkitkan kunci privat RSA dengan
        eksponen publik 65537, lalu menyerialkannya ke format PEM.
    Output:
        tuple (private_key_pem, public_key_pem) dalam bentuk bytes.
    """
    # Tolak ukuran yang tidak didukung agar tidak ada kunci lemah tanpa sengaja.
    if ukuran not in UKURAN_KUNCI:
        raise ValueError(f"Ukuran kunci harus salah satu dari {UKURAN_KUNCI}, bukan {ukuran}.")
    # Bangkitkan kunci privat; seluruh matematika RSA dikerjakan library.
    kunci_privat = rsa.generate_private_key(public_exponent=65537, key_size=ukuran)
    # Serialisasi kunci privat ke PEM PKCS#8 tanpa enkripsi (siap diunduh pengguna).
    private_pem = kunci_privat.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    # Ambil kunci publik pasangannya lalu serialisasi ke PEM SubjectPublicKeyInfo.
    public_pem = kunci_privat.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return private_pem, public_pem


def muat_kunci_privat(pem: bytes | str) -> rsa.RSAPrivateKey:
    """Memuat kunci privat RSA dari teks/bytes PEM.

    Input: pem berisi kunci privat format PEM (boleh berupa str dari text area).
    Proses: mengubah str ke bytes, lalu meminta `cryptography` mem-parse PEM.
    Output: objek RSAPrivateKey yang siap dipakai untuk menandatangani.
    """
    # text_area Streamlit memberi str, sedangkan library membutuhkan bytes.
    data = pem.encode("utf-8") if isinstance(pem, str) else pem
    try:
        # password=None karena kunci dibuat tanpa enkripsi.
        kunci = serialization.load_pem_private_key(data, password=None)
    except Exception as galat:
        # Seragamkan semua kegagalan parsing menjadi pesan berbahasa Indonesia.
        raise ValueError("Kunci privat tidak valid atau bukan format PEM.") from galat
    # Aplikasi hanya mendukung RSA; tolak tipe kunci lain (mis. Ed25519/ECDSA).
    if not isinstance(kunci, rsa.RSAPrivateKey):
        raise ValueError("Kunci privat harus bertipe RSA.")
    return kunci


def muat_kunci_publik(pem: bytes | str) -> rsa.RSAPublicKey:
    """Memuat kunci publik RSA dari teks/bytes PEM.

    Input: pem berisi kunci publik format PEM.
    Proses: mengubah str ke bytes, lalu meminta `cryptography` mem-parse PEM.
    Output: objek RSAPublicKey yang siap dipakai untuk verifikasi.
    """
    # Samakan tipe input menjadi bytes agar bisa dibaca library.
    data = pem.encode("utf-8") if isinstance(pem, str) else pem
    try:
        # Kunci publik tidak pernah butuh password.
        kunci = serialization.load_pem_public_key(data)
    except Exception as galat:
        # Semua kegagalan parsing dilaporkan dengan pesan yang sama.
        raise ValueError("Kunci publik tidak valid atau bukan format PEM.") from galat
    # Aplikasi hanya mendukung RSA; tolak tipe kunci lain.
    if not isinstance(kunci, rsa.RSAPublicKey):
        raise ValueError("Kunci publik harus bertipe RSA.")
    return kunci
