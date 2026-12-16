"""Pembacaan payload QR dari gambar di dalam file .docx (arsip zip)."""

import io
import zipfile

import cv2
import numpy as np
from PIL import Image


def cari_payload_qr_docx(docx_bytes: bytes) -> str | None:
    """Mencari dan men-decode QR dari gambar media di dalam .docx.

    Input: docx_bytes adalah isi file .docx (format zip).
    Proses: membuka zip dengan stdlib `zipfile`, mengambil berkas di bawah
    `word/media/` satu per satu, mengubahnya ke skala abu-abu, lalu men-decode
    QR memakai QRCodeDetectorAruco OpenCV sampai payload ditemukan.
    Output: payload QR pertama yang terbaca, atau None bila tidak ada.
    """
    # zipfile membaca arsip .docx langsung dari memori (tanpa file sementara).
    with zipfile.ZipFile(io.BytesIO(docx_bytes)) as arsip:
        detektor = cv2.QRCodeDetectorAruco()
        for nama in arsip.namelist():
            # Hanya gambar di folder media yang perlu diperiksa.
            if not nama.startswith("word/media/"):
                continue
            try:
                # Gambar vektor (mis. EMF/WMF) atau media non-gambar gagal dibuka
                # PIL; lewati saja lalu lanjut ke media berikutnya.
                gambar = Image.open(io.BytesIO(arsip.read(nama))).convert("L")
            except Exception:
                continue
            # OpenCV bekerja pada array numpy; skala abu-abu cukup untuk QR.
            teks, _, _ = detektor.detectAndDecode(np.array(gambar))
            if teks:
                return teks  # payload QR ditemukan
    return None  # tidak ada QR yang terbaca di seluruh media
