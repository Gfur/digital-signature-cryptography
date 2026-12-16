"""Pipeline verifikasi dokumen .docx bertanda tangan digital."""

import base64
import binascii
import json
from dataclasses import dataclass

from .docx_qr import cari_payload_qr_docx
from .docx_text import ekstrak_teks_docx
from .keys import muat_kunci_publik
from .signing import NAMA_HASH, hash_teks, pulihkan_digest, verifikasi_digest


@dataclass
class HasilVerifikasi:
    """Ringkasan hasil verifikasi untuk ditampilkan mencolok di UI."""

    valid: bool  # True = VALID, False = TIDAK VALID
    alasan: str  # penjelasan singkat dalam Bahasa Indonesia
    waktu: str | None = None  # waktu penandatanganan dari payload QR
    algoritma: str | None = None  # algoritma kunci + hash dari payload QR
    hash_dokumen: str | None = None  # digest teks dokumen yang dihitung ulang (hex)
    hash_signature: str | None = None  # digest hasil dekripsi signature (hex)


def _baca_payload(payload_qr: str) -> dict | None:
    """Mengurai payload QR (JSON) dan memastikan field minimalnya ada.

    Input: string payload QR hasil decode gambar QR.
    Proses: json.loads lalu memeriksa field waktu, algoritma, dan signature
    semuanya ada dan bertipe string.
    Output: dict payload, atau None jika JSON/field tidak valid.
    """
    try:
        payload = json.loads(payload_qr)  # ubah teks JSON menjadi dict Python
    except json.JSONDecodeError:
        return None  # QR berisi teks yang bukan JSON
    if not isinstance(payload, dict):
        return None  # JSON valid tetapi bukan objek (mis. list/angka)
    wajib = ("waktu", "algoritma", "signature")
    # Semua field minimal harus ada dan berupa string.
    if not all(isinstance(payload.get(kunci), str) for kunci in wajib):
        return None
    return payload


def _pisah_algoritma(algoritma: str) -> tuple[str, str] | None:
    """Memisahkan string algoritma "RSA-<ukuran> + <hash>" menjadi dua bagian.

    Input: algoritma dari payload QR, mis. "RSA-2048 + SHA-256".
    Proses: memecah pada pemisah " + ", lalu memeriksa algoritma kunci RSA
    dan nama hash yang didukung aplikasi.
    Output: tuple (algoritma_kunci, nama_hash), atau None bila tidak didukung.
    """
    if " + " not in algoritma:
        return None
    # Pisah hanya pada " + " pertama; nama hash tidak mengandung pemisah itu.
    algoritma_kunci, nama_hash = algoritma.split(" + ", 1)
    if not algoritma_kunci.startswith("RSA-"):
        return None
    if nama_hash not in NAMA_HASH:
        return None
    return algoritma_kunci, nama_hash


def verifikasi_docx(docx_bytes: bytes, public_pem: bytes | str) -> HasilVerifikasi:
    """Memverifikasi keaslian dokumen .docx bertanda tangan digital.

    Input:
        docx_bytes: isi file .docx yang akan diperiksa.
        public_pem: kunci publik penandatangan format PEM (bytes/str).
    Proses:
        1. Muat kunci publik (ValueError bila formatnya salah).
        2. Cari gambar QR di word/media/* di dalam zip .docx lalu decode.
        3. Ekstrak teks SELURUH dokumen (termasuk blok dua kolom), buang
           whitespace, lalu hitung digest dengan fungsi yang sama saat sign.
        4. Pulihkan digest dari signature memakai kunci publik.
        5. Bandingkan kedua digest dan verifikasi signature lewat library.
    Output:
        HasilVerifikasi berisi status VALID/TIDAK VALID, alasan, waktu,
        algoritma, dan kedua digest untuk penjelasan.
    """
    # Kunci publik yang salah format langsung dilaporkan sebagai error input.
    kunci_publik = muat_kunci_publik(public_pem)

    # Langkah 0: temukan payload QR di antara gambar media dalam .docx.
    try:
        payload_qr = cari_payload_qr_docx(docx_bytes)
    except Exception:
        # Bukan file zip/.docx yang valid atau arsip rusak.
        return HasilVerifikasi(False, "File bukan dokumen .docx yang dapat dibaca.")
    if payload_qr is None:
        return HasilVerifikasi(False, "QR code tidak ditemukan di gambar dalam dokumen .docx.")

    payload = _baca_payload(payload_qr)
    if payload is None:
        return HasilVerifikasi(False, "Isi QR bukan payload tanda tangan yang dikenali.")

    # Pisahkan algoritma dari payload dan pastikan masih didukung aplikasi.
    bagian_algoritma = _pisah_algoritma(payload["algoritma"])
    if bagian_algoritma is None:
        return HasilVerifikasi(False, f"Algoritma di QR tidak didukung: {payload['algoritma']}.")
    _, nama_hash = bagian_algoritma

    # Data dari QR yang tetap ditampilkan walau verifikasi nanti gagal.
    identitas = {"waktu": payload["waktu"], "algoritma": payload["algoritma"]}

    # Signature di QR disimpan sebagai base64; kembalikan ke bytes aslinya.
    try:
        signature = base64.b64decode(payload["signature"], validate=True)
    except (binascii.Error, ValueError):
        return HasilVerifikasi(False, "Signature di QR bukan base64 yang valid.", **identitas)

    # Langkah 1: ekstrak teks seluruh dokumen lalu hash ulang dengan aturan sama.
    try:
        teks = ekstrak_teks_docx(docx_bytes)
    except Exception:
        return HasilVerifikasi(False, "File bukan dokumen .docx yang dapat dibaca.", **identitas)
    digest_dokumen = hash_teks(teks, nama_hash)  # whitespace dibuang di hash_teks
    hash_dokumen_hex = digest_dokumen.hex()

    # Langkah 2: pulihkan digest asli dari signature memakai kunci publik.
    digest_signature = pulihkan_digest(signature, kunci_publik, nama_hash)
    if digest_signature is None:
        # Kunci publik salah atau signature tidak utuh -> digest tidak bisa dipulihkan.
        return HasilVerifikasi(
            False,
            "Signature tidak dapat dibuka dengan kunci publik ini — kemungkinan kunci "
            "publik salah (bukan pasangan penandatangan) atau isi QR telah diubah.",
            hash_dokumen=hash_dokumen_hex,
            hash_signature=None,
            **identitas,
        )
    hash_signature_hex = digest_signature.hex()

    # Langkah 3: bandingkan digest dokumen dengan digest signature, lalu minta
    # library memverifikasi signature secara kriptografis dengan kunci publik.
    digest_cocok = digest_dokumen == digest_signature
    tanda_tangan_sah = verifikasi_digest(digest_dokumen, signature, kunci_publik, nama_hash)
    if digest_cocok and tanda_tangan_sah:
        return HasilVerifikasi(
            True,
            "Digest dokumen sama dengan digest pada signature, dan signature sah "
            "untuk kunci publik ini.",
            hash_dokumen=hash_dokumen_hex,
            hash_signature=hash_signature_hex,
            **identitas,
        )
    # Digest berbeda -> teks dokumen diubah atau QR berasal dari dokumen lain.
    return HasilVerifikasi(
        False,
        "Digest dokumen TIDAK sama dengan digest pada signature — teks dokumen telah "
        "diubah atau segel QR berasal dari dokumen lain.",
        hash_dokumen=hash_dokumen_hex,
        hash_signature=hash_signature_hex,
        **identitas,
    )
