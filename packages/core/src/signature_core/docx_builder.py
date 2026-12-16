"""Penandatanganan dokumen .docx dalam dua tahap: blok pihak dulu, lalu QR."""

import base64
import io
import json
from dataclasses import dataclass
from datetime import datetime

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm

from .docx_text import buka_docx, ekstrak_teks_docx
from .keys import muat_kunci_privat
from .qr import buat_qr_png
from .signing import NAMA_HASH, hash_teks, tandatangani_digest


@dataclass
class HasilTandaTangan:
    """Hasil penandatanganan dokumen yang siap ditampilkan dan diunduh UI."""

    docx: bytes  # isi file .docx bertanda (salinan baru; file asli tak diubah)
    signature_base64: str  # signature RSA dalam base64 (sama dengan isi QR)
    digest_hex: str  # digest teks dokumen yang ditandatangani (heksadesimal)
    waktu: str  # timestamp penandatanganan (ISO 8601)
    algoritma: str  # algoritma kunci + hash, mis. "RSA-2048 + SHA-256"
    payload_qr: str  # teks JSON yang disandikan ke dalam QR


def _tambah_blok_pihak(
    dokumen,
    nama_pihak_pertama: str,
    nama_pihak_kedua: str,
    label_identitas: str,
    nilai_identitas: str,
):
    """Menambahkan tabel blok tanda tangan 2 kolom x 6 baris tanpa garis.

    Input:
        dokumen: objek Document python-docx yang akan diubah.
        nama_pihak_pertama, nama_pihak_kedua: nama yang dicetak di baris ke-5.
        label_identitas, nilai_identitas: identitas opsional pihak pertama
            (baris ke-6 hanya diisi bila keduanya terisi).
    Proses:
        meniru struktur `contoh tabel tanda tangan.docx` tanpa border: baris 1
        header "Pihak pertama," | "Pihak kedua,"; baris 2-4 kolom kanan
        di-merge vertikal sebagai tempat QR; baris 5 nama kedua pihak; baris 6
        identitas pihak pertama | kosong. Semua paragraf dalam sel rata tengah.
        Tabel memakai style bawaan "Normal Table" (tanpa garis).
    Output:
        objek sel gabungan kolom kanan baris 2-4 (tempat QR disisipkan nanti).
    """
    # Paragraf kosong memberi jarak visual sebelum blok tanda tangan.
    dokumen.add_paragraph("")
    # Tabel polos 6 baris x 2 kolom; default python-docx = Normal Table tanpa garis.
    tabel = dokumen.add_table(rows=6, cols=2)
    # Baris 1 (indeks 0): header kolom pihak pertama dan pihak kedua.
    tabel.cell(0, 0).text = "Pihak pertama,"
    tabel.cell(0, 1).text = "Pihak kedua,"
    # Baris 2-4 (indeks 1-3) kolom kanan: merge vertikal jadi satu sel QR.
    sel_qr = tabel.cell(1, 1).merge(tabel.cell(3, 1))
    # Rapikan sel gabungan: sisakan satu paragraf kosong sebagai wadah QR.
    for paragraf_lebih in sel_qr.paragraphs[1:]:
        paragraf_lebih._p.getparent().remove(paragraf_lebih._p)
    sel_qr.paragraphs[0].text = ""
    # Baris 5 (indeks 4): nama pihak pertama (kiri) dan pihak kedua (kanan).
    tabel.cell(4, 0).text = nama_pihak_pertama
    tabel.cell(4, 1).text = nama_pihak_kedua
    # Baris 6 (indeks 5): identitas pihak pertama hanya bila label & nilai terisi.
    if label_identitas and nilai_identitas:
        tabel.cell(5, 0).text = f"{label_identitas}: {nilai_identitas}"
    # Semua sel berteks rata tengah (termasuk sel kosong) agar rapi seperti contoh.
    for baris in tabel.rows:
        for sel in baris.cells:
            for paragraf in sel.paragraphs:
                paragraf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return sel_qr


def _tambah_qr_ke_sel(sel_qr, qr_png: bytes) -> None:
    """Menyisipkan gambar QR ke dalam sel gabungan (rata tengah).

    Input: sel gabungan pemilik paragraf kosong dan qr_png bytes gambar QR.
    Proses: menambahkan gambar QR pada run di paragraf pertama sel tersebut
    dengan lebar 4,5 cm. Karena gambar bukan teks, isi teks sel tetap kosong
    sehingga hash dokumen tidak berubah.
    Output: tidak ada (sel dimodifikasi di tempat).
    """
    paragraf = sel_qr.paragraphs[0]
    # Rata tengah agar QR berada di tengah sel gabungan kolom pihak kedua.
    paragraf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # add_picture pada run menyimpan PNG ke word/media/ di dalam arsip .docx.
    paragraf.add_run().add_picture(io.BytesIO(qr_png), width=Cm(4.5))


def tanda_tangani_docx(
    docx_bytes: bytes,
    private_pem: bytes | str,
    nama_pihak_pertama: str,
    nama_pihak_kedua: str,
    nama_hash: str = "SHA-256",
    label_identitas: str = "",
    nilai_identitas: str = "",
    waktu: str | None = None,
) -> HasilTandaTangan:
    """Membuat salinan .docx bertanda tangan dengan tabel tanda tangan + QR.

    Input:
        docx_bytes: isi file .docx asli yang diunggah (tidak akan diubah).
        private_pem: kunci privat penandatangan format PEM.
        nama_pihak_pertama, nama_pihak_kedua: nama yang dicetak di blok tanda tangan.
        nama_hash: algoritma hash, salah satu kunci NAMA_HASH.
        label_identitas, nilai_identitas: identitas opsional pihak pertama; baris
            identitas hanya dicetak bila keduanya terisi.
        waktu: timestamp ISO 8601; jika None dipakai waktu lokal saat ini.
    Proses (dua tahap, sesuai aturan hash):
        1. Salin dokumen di memori, tambahkan tabel blok tanda tangan lengkap
           (header, nama, identitas; sel QR dibiarkan kosong) TANPA gambar QR,
           simpan sementara, ekstrak teksnya dengan fungsi yang sama seperti
           verifikasi, buang whitespace, hash, lalu sign dengan kunci privat.
        2. Buat QR dari signature, sisipkan gambar ke sel gabungan kolom pihak
           kedua (baris 2-4), lalu simpan sebagai bytes .docx final.
    Output:
        HasilTandaTangan berisi .docx bertanda, signature, digest, dan payload QR.
    """
    # Validasi kunci privat, hash, dan nama kedua pihak sebelum memproses.
    kunci_privat = muat_kunci_privat(private_pem)
    if nama_hash not in NAMA_HASH:
        raise ValueError(f"Algoritma hash tidak didukung: {nama_hash}.")
    nama_pihak_pertama = nama_pihak_pertama.strip()
    nama_pihak_kedua = nama_pihak_kedua.strip()
    if not nama_pihak_pertama or not nama_pihak_kedua:
        raise ValueError("Nama pihak pertama dan pihak kedua wajib diisi.")
    # Spasi di tepi label/nilai dirapikan; baris identitas hanya dipakai bila
    # label DAN nilai keduanya tidak kosong.
    label_identitas = label_identitas.strip()
    nilai_identitas = nilai_identitas.strip()
    # Timestamp dimasukkan ke QR, jadi nilainya harus sama dengan hasil di UI.
    waktu = waktu or datetime.now().astimezone().isoformat(timespec="seconds")
    algoritma = f"RSA-{kunci_privat.key_size} + {nama_hash}"  # mis. "RSA-2048 + SHA-256"

    # Tolak dokumen yang tidak punya teks isi sama sekali sebelum menempel blok.
    if not ekstrak_teks_docx(docx_bytes).strip():
        raise ValueError("Dokumen tidak memiliki teks yang bisa ditandatangani.")

    # --- Tahap 1: salinan + blok pihak TANPA QR -> ekstrak teks -> sign ---
    dokumen = buka_docx(docx_bytes)
    sel_qr = _tambah_blok_pihak(
        dokumen, nama_pihak_pertama, nama_pihak_kedua, label_identitas, nilai_identitas
    )
    tahap1 = io.BytesIO()
    dokumen.save(tahap1)  # simpan salinan tahap 1 untuk diekstrak teksnya
    teks = ekstrak_teks_docx(tahap1.getvalue())  # teks persis seperti file tahap 1
    digest = hash_teks(teks, nama_hash)  # whitespace dibuang di hash_teks
    signature = tandatangani_digest(digest, kunci_privat, nama_hash)
    signature_base64 = base64.b64encode(signature).decode("ascii")

    # --- Payload QR minimal: waktu, algoritma, signature (base64) ---
    payload = {"waktu": waktu, "algoritma": algoritma, "signature": signature_base64}
    # separators tanpa spasi menekan jumlah karakter agar QR tidak terlalu rapat.
    payload_qr = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    qr_png = buat_qr_png(payload_qr)

    # --- Tahap 2: sisipkan QR ke sel gabungan lalu simpan file final ---
    _tambah_qr_ke_sel(sel_qr, qr_png)
    keluaran = io.BytesIO()
    dokumen.save(keluaran)  # file asli (docx_bytes) tidak pernah disentuh
    docx_bertanda = keluaran.getvalue()

    # Penjaga simetri: QR adalah gambar, jadi teks hasil ekstraksi file final
    # wajib sama persis dengan teks tahap 1 yang di-hash. Bila tidak, gagal keras.
    if ekstrak_teks_docx(docx_bertanda) != teks:
        raise RuntimeError("Teks dokumen berubah setelah QR ditempel; tanda tangan dibatalkan.")

    return HasilTandaTangan(
        docx=docx_bertanda,
        signature_base64=signature_base64,
        digest_hex=digest.hex(),
        waktu=waktu,
        algoritma=algoritma,
        payload_qr=payload_qr,
    )
