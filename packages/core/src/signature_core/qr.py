"""Pembuatan gambar QR code dari payload teks (JSON)."""

import io

import qrcode
from qrcode.constants import ERROR_CORRECT_Q


def buat_qr_png(data: str) -> bytes:
    """Mengubah teks payload menjadi gambar QR berformat PNG.

    Input: data berupa string (payload JSON berisi signature).
    Proses: membuat QR dengan koreksi error level Q (±25%) agar tetap terbaca
    walau gambar sedikit buram, lalu menyimpannya ke buffer PNG.
    Output: isi file PNG dalam bentuk bytes.
    """
    # box_size=10 dan border=4 (quiet zone standar QR) memberi resolusi cukup
    # saat QR disisipkan ke .docx lalu di-decode ulang dari media gambarnya.
    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_Q, box_size=10, border=4)
    qr.add_data(data)  # payload teks yang akan disandikan ke pola QR
    qr.make(fit=True)  # pilih versi QR terkecil yang masih memuat payload
    gambar = qr.make_image(fill_color="black", back_color="white")
    buffer = io.BytesIO()  # buffer in-memory agar tidak perlu file sementara
    gambar.save(buffer, format="PNG")  # serialisasi gambar QR ke PNG
    return buffer.getvalue()
