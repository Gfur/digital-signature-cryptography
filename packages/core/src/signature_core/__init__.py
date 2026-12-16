"""Library inti tanda tangan digital dokumen .docx.

API publik yang dipakai aplikasi web (UI tidak perlu menyentuh library
kripto/docx/QR secara langsung):
- Kunci: buat_pasangan_kunci, muat_kunci_privat, muat_kunci_publik
- Hash & tanda tangan: NAMA_HASH, hash_teks, tandatangani_digest,
  verifikasi_digest, pulihkan_digest
- Dokumen bertanda: HasilTandaTangan, tanda_tangani_docx
- Teks & QR .docx: ekstrak_teks_docx, cari_payload_qr_docx
- Verifikasi: HasilVerifikasi, verifikasi_docx
"""

from .docx_builder import HasilTandaTangan, tanda_tangani_docx
from .docx_qr import cari_payload_qr_docx
from .docx_text import ekstrak_teks_docx
from .keys import buat_pasangan_kunci, muat_kunci_privat, muat_kunci_publik
from .signing import (
    NAMA_HASH,
    hash_teks,
    pulihkan_digest,
    tandatangani_digest,
    verifikasi_digest,
)
from .verification import HasilVerifikasi, verifikasi_docx

__all__ = [
    "NAMA_HASH",
    "HasilTandaTangan",
    "HasilVerifikasi",
    "buat_pasangan_kunci",
    "cari_payload_qr_docx",
    "ekstrak_teks_docx",
    "hash_teks",
    "muat_kunci_privat",
    "muat_kunci_publik",
    "pulihkan_digest",
    "tanda_tangani_docx",
    "tandatangani_digest",
    "verifikasi_digest",
    "verifikasi_docx",
]
