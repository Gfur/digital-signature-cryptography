"""Halaman Tandatangani Dokumen: unggah .docx menjadi salinan bertanda tangan."""

import html
from pathlib import Path

import streamlit as st

from signature_core import NAMA_HASH, tanda_tangani_docx
from ui import tampilan
from ui.komponen import input_kunci

# MIME type resmi .docx untuk tombol unduh.
MIME_DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def nama_file_bertanda(nama_asli: str) -> str:
    """Menyusun nama file hasil, mis. "kontrak.docx" -> "kontrak-signed.docx".

    Input: nama_asli nama file yang diunggah pengguna.
    Proses: mengambil nama tanpa ekstensi lalu menambahkan akhiran "-signed.docx".
    Output: nama file .docx baru untuk diunduh.
    """
    # Path(...).stem membuang folder dan ekstensi dari nama file apa pun.
    return f"{Path(nama_asli).stem}-signed.docx"


def _kode_folio(digest_hex: str) -> str:
    """Membuat kode folio pendek dari digest untuk kepala pelat ringkasan.

    Input: digest_hex (heksadesimal hasil hash dokumen).
    Proses: mengambil empat karakter pertama lalu mengubahnya ke huruf besar.
    Output: string kode seperti "FOLIO 02—9F2C".
    """
    return f"FOLIO 02—{digest_hex[:4].upper()}"


def _tampilkan_pelat(hasil, nama_asli: str) -> None:
    """Menampilkan pelat 'Lembaran Ringkasan' berisi hasil tanda tangan.

    Input: objek HasilTandaTangan dari core dan nama file asli pengguna.
    Proses: menyusun baris berkas hasil, algoritma, waktu, digest, signature,
    tombol unduh .docx bertanda, dan kaki pelat.
    Output: tidak ada (menggambar elemen Streamlit di kolom kanan).
    """
    # Pelat berbingkai tinta dengan kepala gelap dan kode folio dari digest.
    kotak = tampilan.mulai_pelat(_kode_folio(hasil.digest_hex), "Lembaran Ringkasan")
    with kotak:
        # Baris-baris bukti: digest & signature dipecah per 32–34 karakter agar terbaca.
        isi = (
            tampilan.baris("Berkas hasil", html.escape(nama_file_bertanda(nama_asli)), "sans")
            + tampilan.baris("Algoritma", html.escape(hasil.algoritma))
            + tampilan.baris("Waktu", html.escape(hasil.waktu))
            + tampilan.baris("Digest dokumen", tampilan.bungkus(hasil.digest_hex, 32))
            + tampilan.baris("Signature", tampilan.bungkus(hasil.signature_base64, 40))
        )
        tampilan.badan_pelat(isi)
        # Tombol unduh salinan .docx yang sudah berisi blok tanda tangan + QR.
        st.download_button(
            "Unduh Dokumen Bertanda (.docx)",
            data=hasil.docx,
            file_name=nama_file_bertanda(nama_asli),
            mime=MIME_DOCX,
        )
        # Kaki pelat: waktu ringkas di kiri, nama fungsi hash di kanan.
        nama_hash = hasil.algoritma.split(" + ")[-1]
        tampilan.kaki_pelat(tampilan.waktu_ringkas(hasil.waktu), nama_hash)


def _tampilkan_pelat_kosong() -> None:
    """Menampilkan pelat ringkasan dalam keadaan kosong sebelum ada tanda tangan.

    Input: tidak ada.
    Proses: menulis pelat "Lembaran Ringkasan" dengan pesan arahan singkat.
    Output: tidak ada (menggambar elemen Streamlit di kolom kanan).
    """
    kotak = tampilan.mulai_pelat("FOLIO 02—RINGKASAN", "Lembaran Ringkasan")
    with kotak:
        tampilan.badan_pelat(
            '<div class="ds-kosong"><b>Belum ada dokumen ditandatangani</b>Setelah formulir '
            "dikirim, berkas hasil, digest dokumen, dan signature tampil di sini.</div>"
        )
        tampilan.kaki_pelat("RSA 2048 / 4096", "SHA-256 · SHA-384 · SHA-512 · SHA3-256")


def tampilkan() -> None:
    """Menampilkan formulir unggah .docx, memanggil core, dan ringkasan hasil.

    Input: unggahan .docx, data kedua pihak, dan kunci privat dari pengguna.
    Proses: validasi isian, panggil `tanda_tangani_docx`, simpan hasil/error
    di session_state lalu rerun agar stempel folio sinkron.
    Output: tidak ada (menggambar halaman Streamlit).
    """
    # Status folio mengikuti hasil tanda tangan terakhir di sesi ini.
    hasil_tersimpan = st.session_state.get("hasil_tanda_tangan")
    kolom_isi = tampilan.mulai_halaman(
        nomor="02",
        bagian="Tandatangani",
        label_folio="Tanda tangan",
        judul="Tandatangani Dokumen",
        deskripsi_html=(
            "Unggah kontrak <b>.docx</b> milik Anda. Aplikasi menempelkan tabel tanda tangan "
            "dua kolom dengan segel QR di dalam salinan — berkas asli tidak pernah disentuh."
        ),
        status="TERSEGEL" if hasil_tersimpan else "SIAP",
        nada="ok" if hasil_tersimpan else "netral",
    )
    with kolom_isi:
        # Dua kolom: formulir sebagai pasal § 1–§ 3 di kiri, pelat ringkasan di kanan.
        kolom_kiri, kolom_kanan = st.columns([1.18, 0.82], gap="large")
        with kolom_kiri:
            # Seluruh isian dikumpulkan dalam satu form agar tidak rerun tiap ketikan.
            with st.form("form_dokumen", border=False):
                tampilan.bab("1", "Dokumen yang ditandatangani")
                berkas = st.file_uploader(
                    "Unggah dokumen .docx", type=["docx"], key="docx_tandatangan"
                )
                tampilan.bab("2", "Para pihak")
                # Baris pertama: nama pihak pertama & pihak kedua berdampingan.
                kiri_a, kanan_a = st.columns(2, gap="medium")
                with kiri_a:
                    nama_pihak_pertama = st.text_input("Nama pihak pertama", placeholder="mis. Budi Santoso")
                with kanan_a:
                    nama_pihak_kedua = st.text_input("Nama pihak kedua", placeholder="mis. Andi Wijaya")
                # Baris kedua: identitas opsional pihak pertama (label & nilai).
                kiri_b, kanan_b = st.columns(2, gap="medium")
                with kiri_b:
                    label_identitas = st.text_input("Label identitas pihak pertama (opsional)", placeholder="mis. NIP / NPP / Jabatan")
                with kanan_b:
                    nilai_identitas = st.text_input("Nilai identitas pihak pertama (opsional)", placeholder="mis. 19700101")
                st.caption("Baris identitas hanya dicetak jika label dan nilainya keduanya diisi.")
                tampilan.bab("3", "Algoritma & kunci")
                # Fungsi hash sesuai PRD; daftar diambil dari core agar sinkron.
                nama_hash = st.selectbox("Fungsi hash", list(NAMA_HASH.keys()), index=0)
                # Kunci privat dimasukkan lewat tab tempel/unggah.
                kunci_privat = input_kunci("Kunci Privat", "private_key.pem")
                # Tombol submit memproses dokumen menjadi salinan .docx bertanda tangan.
                tekan = st.form_submit_button("Tandatangani Dokumen", type="primary")
            # Proses hanya saat tombol ditekan.
            if tekan:
                # Validasi isian wajib sebelum memanggil core.
                galat = None
                if berkas is None:
                    galat = "Unggah dokumen .docx terlebih dahulu."
                elif not nama_pihak_pertama.strip() or not nama_pihak_kedua.strip():
                    galat = "Nama pihak pertama dan pihak kedua wajib diisi."
                elif kunci_privat is None:
                    galat = "Kunci privat wajib diisi (tempel teks PEM atau unggah file)."
                elif nama_hash not in NAMA_HASH:
                    galat = f"Algoritma hash tidak didukung: {nama_hash}."
                if galat is not None:
                    # Gagal validasi: hapus hasil lama dan simpan pesan error untuk rerun.
                    st.session_state.pop("hasil_tanda_tangan", None)
                    st.session_state.pop("nama_file_docx", None)
                    st.session_state["galat_tanda_tangan"] = galat
                    st.rerun()
                try:
                    # Seluruh ekstraksi teks, hash, sign, dan tempel blok + QR ada di core.
                    with st.spinner("Menghitung hash, menandatangani, dan menempel segel QR..."):
                        hasil = tanda_tangani_docx(
                            berkas.getvalue(),
                            kunci_privat,
                            nama_pihak_pertama,
                            nama_pihak_kedua,
                            nama_hash,
                            label_identitas,
                            nilai_identitas,
                        )
                except ValueError as kesalahan:
                    # Pesan ValueError dari core sudah berbahasa Indonesia.
                    st.session_state.pop("hasil_tanda_tangan", None)
                    st.session_state.pop("nama_file_docx", None)
                    st.session_state["galat_tanda_tangan"] = str(kesalahan)
                    st.rerun()
                # Sukses: simpan hasil beserta nama berkas asli, lalu rerun.
                st.session_state["hasil_tanda_tangan"] = hasil
                st.session_state["nama_file_docx"] = berkas.name
                st.session_state.pop("galat_tanda_tangan", None)
                st.rerun()
            # Pesan error terakhir (bila ada) ditampilkan di bawah formulir.
            galat_tersimpan = st.session_state.get("galat_tanda_tangan")
            if galat_tersimpan:
                tampilan.pesan("bad", "Gagal menandatangani", galat_tersimpan)
            # Bila ada hasil tersimpan, tampilkan konfirmasi & detail teknis QR.
            if hasil_tersimpan is not None:
                tampilan.pesan(
                    "ok",
                    "Tersegel",
                    "Dokumen bertanda tangan berhasil dibuat. File asli tidak diubah.",
                )
                with st.expander("Detail teknis penandatanganan"):
                    st.markdown("**Isi QR (JSON):**")
                    st.markdown(f'<div class="ds-kunci">{html.escape(hasil_tersimpan.payload_qr)}</div>', unsafe_allow_html=True)
        with kolom_kanan:
            # Pelat kanan: ringkasan hasil atau keadaan kosong sebelum menandatangani.
            if hasil_tersimpan is None:
                _tampilkan_pelat_kosong()
            else:
                _tampilkan_pelat(hasil_tersimpan, st.session_state.get("nama_file_docx", "dokumen.docx"))
