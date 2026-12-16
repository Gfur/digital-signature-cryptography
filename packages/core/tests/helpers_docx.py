"""Helper test: membuat dan memodifikasi .docx seperti yang dilakukan Word."""

import io
import zipfile

from docx import Document


def buat_docx(
    paragraf: list[str],
    tabel: list[list[str]] | None = None,
    gambar: bytes | None = None,
) -> bytes:
    """Membuat file .docx sederhana di memori.

    Input:
        paragraf: daftar teks paragraf yang ditulis berurutan.
        tabel: opsional, daftar baris berisi daftar teks sel (matriks persegi).
        gambar: opsional, bytes gambar (mis. PNG) yang disisipkan setelah isi.
    Proses: membuat Document baru, menambah paragraf, tabel, dan gambar sesuai
    urutan, lalu menyimpannya ke buffer BytesIO.
    Output: bytes file .docx.
    """
    dokumen = Document()
    # Tambahkan setiap paragraf teks apa adanya.
    for teks in paragraf:
        dokumen.add_paragraph(teks)
    # Bila ada tabel, buat baris x kolom lalu isi tiap sel dengan teksnya.
    if tabel:
        tabel_docx = dokumen.add_table(rows=len(tabel), cols=len(tabel[0]))
        for nomor_baris, baris in enumerate(tabel):
            for nomor_kolom, isi in enumerate(baris):
                tabel_docx.cell(nomor_baris, nomor_kolom).text = isi
    # Gambar opsional (mis. logo) untuk menguji pemindaian media non-QR.
    if gambar is not None:
        dokumen.add_picture(io.BytesIO(gambar))
    keluaran = io.BytesIO()
    dokumen.save(keluaran)
    return keluaran.getvalue()


def buat_png_warna(warna: str = "blue", ukuran: int = 48) -> bytes:
    """Membuat gambar PNG polos (bukan QR) untuk menguji media lain di .docx.

    Input: warna RGB dan panjang sisi gambar dalam piksel.
    Proses: membuat objek Image PIL satu warna lalu menyimpannya sebagai PNG.
    Output: bytes gambar PNG.
    """
    from PIL import Image  # import lokal agar helper tetap ringan

    gambar = Image.new("RGB", (ukuran, ukuran), warna)
    keluaran = io.BytesIO()
    gambar.save(keluaran, format="PNG")
    return keluaran.getvalue()


def ubah_paragraf(docx_bytes: bytes, teks_lama: str, teks_baru: str) -> bytes:
    """Mengganti teks satu paragraf di dalam .docx (simulasi edit di Word).

    Input: bytes .docx, teks paragraf lama yang dicari, dan teks penggantinya.
    Proses: membuka dokumen dengan python-docx, mencari paragraf yang teksnya
    sama dengan teks_lama, mengganti isinya, lalu menyimpan ulang ke bytes.
    Output: bytes .docx hasil edit.
    """
    dokumen = Document(io.BytesIO(docx_bytes))
    # Cari paragraf target; gagal keras bila tidak ada agar test tidak lolos palsu.
    for paragraf in dokumen.paragraphs:
        if paragraf.text == teks_lama:
            paragraf.text = teks_baru
            break
    else:
        raise AssertionError("Paragraf yang akan diubah tidak ditemukan.")
    keluaran = io.BytesIO()
    dokumen.save(keluaran)
    return keluaran.getvalue()


def ubah_sel_tabel(
    docx_bytes: bytes, baris: int, kolom: int, teks_baru: str, indeks_tabel: int = 0
) -> bytes:
    """Mengganti seluruh teks satu sel tabel di dalam .docx (simulasi edit Word).

    Input: bytes .docx, indeks baris & kolom sel, teks pengganti, dan indeks
    tabel (default 0; -1 berarti tabel terakhir, mis. blok tanda tangan).
    Proses: membuka dokumen, mengganti isi sel, lalu menyimpan ulang ke bytes.
    Output: bytes .docx hasil edit.
    """
    dokumen = Document(io.BytesIO(docx_bytes))
    dokumen.tables[indeks_tabel].cell(baris, kolom).text = teks_baru
    keluaran = io.BytesIO()
    dokumen.save(keluaran)
    return keluaran.getvalue()


def ubah_paragraf_sel(
    docx_bytes: bytes,
    indeks_tabel: int,
    baris: int,
    kolom: int,
    teks_lama: str,
    teks_baru: str,
) -> bytes:
    """Mengganti teks satu paragraf di dalam sel tabel (simulasi edit Word).

    Input: bytes .docx, indeks tabel, posisi sel (baris, kolom), teks lama
    yang dicari, dan teks pengganti.
    Proses: membuka dokumen, mencari paragraf di sel yang teksnya sama dengan
    teks_lama, menggantinya, lalu menyimpan ulang ke bytes.
    Output: bytes .docx hasil edit.
    """
    dokumen = Document(io.BytesIO(docx_bytes))
    sel = dokumen.tables[indeks_tabel].cell(baris, kolom)
    # Ganti hanya paragraf yang cocok; gagal keras bila tidak ditemukan.
    for paragraf in sel.paragraphs:
        if paragraf.text == teks_lama:
            paragraf.text = teks_baru
            break
    else:
        raise AssertionError("Paragraf di dalam sel tidak ditemukan.")
    keluaran = io.BytesIO()
    dokumen.save(keluaran)
    return keluaran.getvalue()


def tukar_qr(docx_sumber: bytes, docx_tujuan: bytes) -> bytes:
    """Menyalin gambar QR dari .docx sumber ke .docx tujuan di tingkat zip.

    Input: bytes .docx sumber (memuat QR sah) dan bytes .docx tujuan.
    Proses: mengambil berkas media terakhir (gambar QR) dari arsip sumber, lalu
    menulis ulang arsip tujuan dengan mengganti berkas media terakhirnya.
    Output: bytes .docx tujuan yang kini memakai gambar QR dari dokumen sumber.
    """
    # Ambil isi media terakhir dari arsip sumber (QR selalu ditempel paling akhir).
    with zipfile.ZipFile(io.BytesIO(docx_sumber)) as arsip:
        media_sumber = sorted(n for n in arsip.namelist() if n.startswith("word/media/"))
        isi_qr = arsip.read(media_sumber[-1])
    with zipfile.ZipFile(io.BytesIO(docx_tujuan)) as arsip:
        media_tujuan = sorted(n for n in arsip.namelist() if n.startswith("word/media/"))
        nama_tujuan = media_tujuan[-1]
        # Salin seluruh entri arsip tujuan; hanya media QR yang diganti isinya.
        keluaran = io.BytesIO()
        with zipfile.ZipFile(keluaran, "w", zipfile.ZIP_DEFLATED) as arsip_baru:
            for info in arsip.infolist():
                data = isi_qr if info.filename == nama_tujuan else arsip.read(info.filename)
                arsip_baru.writestr(info.filename, data)
    return keluaran.getvalue()
