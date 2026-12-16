"""Halaman Verifikasi Kontrak: unggah .docx bertanda + kunci publik."""

import html

import streamlit as st

from signature_core import verifikasi_docx
from ui import tampilan
from ui.komponen import input_kunci


def _ikon_putusan(valid: bool) -> str:
    """Mengembalikan ikon SVG garis (centang/silang) untuk kata putusan.

    Input: valid (True = centang, False = silang).
    Proses: memilih path SVG satu warna (currentColor) bergaris tebal tanpa isi.
    Output: string HTML <svg> yang aman disisipkan.
    """
    if valid:
        jalur = '<path d="M20 6L9 17l-5-5"/>'  # centang
    else:
        jalur = '<path d="M18 6L6 18M6 6l12 12"/>'  # silang
    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" '
        f'stroke-linecap="square" stroke-linejoin="miter" aria-hidden="true">{jalur}</svg>'
    )


def _html_putusan(hasil) -> str:
    """Menyusun blok putusan verifikasi (signature move halaman ini).

    Input: objek HasilVerifikasi dari core.
    Proses: menulis kata putusan besar (VALID / TIDAK VALID) berwarna state,
    alasan, waktu & algoritma dari QR, lalu konkordansi dua digest dalam dua
    kolom terpisah (dokumen vs signature) beserta catatan penafsiran.
    Output: string HTML lengkap siap ditulis dengan unsafe_allow_html.
    """
    valid = hasil.valid
    kelas = "valid" if valid else "tidak-valid"
    kata = "VALID" if valid else "TIDAK VALID"
    judul_alasan = "Dokumen asli dan utuh." if valid else "Dokumen tidak dapat dipercaya."
    # Waktu & algoritma berasal dari payload QR (tidak tersedia bila QR gagal dibaca).
    waktu = html.escape(tampilan.waktu_ringkas(hasil.waktu))
    algoritma = html.escape(hasil.algoritma or "(tidak tersedia)")
    # Kolom digest dokumen: selalu ada bila QR terbaca; hijau bila cocok, merah bila beda.
    if hasil.hash_dokumen:
        isi_dok = tampilan.bungkus(hasil.hash_dokumen, 32)
        kelas_dok = "sama" if valid else ("beda" if hasil.hash_signature else "")
    else:
        isi_dok, kelas_dok = "(tidak tersedia)", "kosong"
    # Kolom digest signature: kosong (abu) bila kunci publik gagal memulihkannya.
    if hasil.hash_signature is None:
        isi_sig, kelas_sig = "(tidak dapat dipulihkan)", "kosong"
    else:
        isi_sig = tampilan.bungkus(hasil.hash_signature, 32)
        kelas_sig = "sama" if valid else "beda"
    # Catatan penafsiran singkat sesuai keadaan verifikasi.
    if valid:
        catatan = "Kedua digest sama persis dan signature sah untuk kunci publik ini."
    elif hasil.hash_signature is not None:
        catatan = "Kedua digest berbeda — teks dokumen berubah atau segel QR dipindah dari dokumen lain."
    else:
        catatan = (
            "Digest signature tidak dapat dipulihkan — kemungkinan kunci publik bukan "
            "pasangan penandatangan."
        )
    # Kode folio pendek diturunkan dari digest dokumen (atau 0000 bila tidak ada).
    kode = f"FOLIO 03—{(hasil.hash_dokumen or '0000')[:4].upper()}"
    return f"""
    <div class="ds-putusan {kelas}">
      <div class="ds-putusan-top"><span>Putusan Verifikasi</span><span>{kode}</span></div>
      <div class="ds-putusan-isi">
        <p class="ds-putusan-kata">{_ikon_putusan(valid)}{kata}</p>
        <div class="ds-putusan-garis"></div>
        <p class="ds-putusan-alasan"><strong>{judul_alasan}</strong> {html.escape(hasil.alasan)}</p>
        <div class="ds-putusan-meta">
          <span>Waktu <b>{waktu}</b></span>
          <span>Algoritma <b>{algoritma}</b></span>
        </div>
        <div class="ds-konkordan">
          <div class="ds-konkordan-judul">Konkordansi Digest</div>
          <div class="ds-konkordan-grid">
            <div class="ds-konkordan-kol {kelas_dok}">
              <div class="ds-k">Digest dokumen · dihitung ulang</div>
              <div class="ds-v">{isi_dok}</div>
            </div>
            <div class="ds-konkordan-kol {kelas_sig}">
              <div class="ds-k">Digest signature · hasil dekripsi kunci publik</div>
              <div class="ds-v">{isi_sig}</div>
            </div>
          </div>
          <div class="ds-putusan-catatan">{catatan}</div>
        </div>
      </div>
    </div>"""


def _tampilkan_pelat_kosong() -> None:
    """Menampilkan pelat putusan dalam keadaan kosong sebelum verifikasi.

    Input: tidak ada.
    Proses: menulis pelat "Putusan Verifikasi" berisi arahan singkat.
    Output: tidak ada (menggambar elemen Streamlit di kolom kanan).
    """
    kotak = tampilan.mulai_pelat("FOLIO 03—PUTUSAN", "Putusan Verifikasi")
    with kotak:
        tampilan.badan_pelat(
            '<div class="ds-kosong"><b>Belum ada putusan</b>Unggah dokumen bertanda dan kunci '
            "publik di kiri, lalu tekan Verifikasi Kontrak. Putusan dan perbandingan digest "
            "akan tercetak di sini.</div>"
        )
        tampilan.kaki_pelat("VALID / TIDAK VALID", "SHA-256 · SHA-384 · SHA-512 · SHA3-256")


def tampilkan() -> None:
    """Menampilkan formulir verifikasi dan putusan VALID/TIDAK VALID yang mencolok.

    Input: tidak ada (pengguna mengunggah .docx bertanda dan kunci publik).
    Proses: memanggil `verifikasi_docx` dari core, menyimpan hasil/error di
    session_state lalu rerun (agar stempel folio sinkron), lalu menampilkan
    putusan besar berisi alasan, waktu, algoritma, dan konkordansi digest.
    Output: tidak ada (menggambar halaman Streamlit).
    """
    # Status folio mengikuti putusan verifikasi terakhir di sesi ini.
    hasil_tersimpan = st.session_state.get("hasil_verifikasi")
    if hasil_tersimpan is None:
        status, nada = "SIAP", "netral"
    elif hasil_tersimpan.valid:
        status, nada = "SAH", "ok"
    else:
        status, nada = "TIDAK SAH", "bad"
    kolom_isi = tampilan.mulai_halaman(
        nomor="03",
        bagian="Verifikasi",
        label_folio="Verifikasi",
        judul="Verifikasi Kontrak",
        deskripsi_html=(
            "Unggah dokumen <b>.docx bertanda tangan</b> dan kunci publik penandatangan. "
            "Aplikasi memindai QR di gambar dokumen, menghitung ulang hash seluruh teks, "
            "lalu membandingkannya dengan digest di dalam signature."
        ),
        status=status,
        nada=nada,
    )
    with kolom_isi:
        # Dua kolom: formulir di kiri, putusan verifikasi di kanan.
        kolom_kiri, kolom_kanan = st.columns([0.86, 1.14], gap="large")
        with kolom_kiri:
            tampilan.bab("1", "Dokumen bertanda tangan")
            # Input dokumen .docx bertanda tangan yang akan diverifikasi.
            berkas_docx = st.file_uploader(
                "Unggah dokumen .docx bertanda tangan", type=["docx"], key="docx_verifikasi"
            )
            tampilan.bab("2", "Kunci publik")
            # Input kunci publik lewat tab tempel/unggah.
            kunci_publik = input_kunci("Kunci Publik", "public_key.pem")
            # Tombol memicu proses verifikasi.
            if st.button("Verifikasi Kontrak", type="primary"):
                galat = None
                if berkas_docx is None:
                    galat = "Unggah dokumen .docx terlebih dahulu."
                elif kunci_publik is None:
                    galat = "Kunci publik wajib diisi (tempel teks PEM atau unggah file)."
                if galat is not None:
                    # Gagal validasi: hapus putusan lama dan simpan pesan error untuk rerun.
                    st.session_state.pop("hasil_verifikasi", None)
                    st.session_state["galat_verifikasi"] = galat
                    st.rerun()
                try:
                    # Baca zip, decode QR, ekstraksi teks, hash, dan cek signature di core.
                    with st.spinner("Memverifikasi dokumen..."):
                        hasil = verifikasi_docx(berkas_docx.getvalue(), kunci_publik)
                except ValueError as kesalahan:
                    # Kunci publik yang bukan PEM valid dilaporkan sebagai error input.
                    st.session_state.pop("hasil_verifikasi", None)
                    st.session_state["galat_verifikasi"] = str(kesalahan)
                    st.rerun()
                # Simpan putusan lalu rerun agar stempel margin & putusan sinkron.
                st.session_state["hasil_verifikasi"] = hasil
                st.session_state.pop("galat_verifikasi", None)
                st.rerun()
            # Pesan error terakhir (bila ada) ditampilkan di bawah tombol.
            galat_tersimpan = st.session_state.get("galat_verifikasi")
            if galat_tersimpan:
                tampilan.pesan("bad", "Verifikasi gagal", galat_tersimpan)
        with kolom_kanan:
            # Pelat putusan atau keadaan kosong sebelum verifikasi dijalankan.
            if hasil_tersimpan is None:
                _tampilkan_pelat_kosong()
            else:
                st.markdown(_html_putusan(hasil_tersimpan), unsafe_allow_html=True)
