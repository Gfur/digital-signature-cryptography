"""Halaman Generate Kunci: membuat pasangan kunci RSA dan mengunduhnya."""

import html

import streamlit as st

from signature_core import buat_pasangan_kunci
from ui import tampilan

# Ukuran kunci RSA yang ditawarkan di dropdown (bit).
PILIHAN_UKURAN = [2048, 4096]


def tampilkan() -> None:
    """Menampilkan formulir pembuatan kunci RSA beserta pelat unduhan PEM.

    Input: tidak ada.
    Proses: memanggil `buat_pasangan_kunci` dari core saat tombol ditekan,
    menyimpan hasil di session_state, lalu menampilkan kunci privat & publik
    dalam pelat "Lembaran Kunci" dengan tombol unduh masing-masing.
    Output: tidak ada (menggambar halaman Streamlit).
    """
    # Status folio mengikuti apakah sesi ini sudah memiliki pasangan kunci.
    ada_kunci = "kunci_privat" in st.session_state
    kolom_isi = tampilan.mulai_halaman(
        nomor="01",
        bagian="Kunci",
        label_folio="Kunci",
        judul="Generate Kunci",
        deskripsi_html=(
            "Buat sepasang kunci RSA: <b>kunci privat</b> untuk menandatangani (rahasia) "
            "dan <b>kunci publik</b> untuk verifikasi (boleh dibagikan)."
        ),
        status="AKTIF" if ada_kunci else "SIAP",
        nada="ok" if ada_kunci else "netral",
    )
    with kolom_isi:
        # Dua kolom: formulir & ketentuan di kiri, pelat kunci di kanan.
        kolom_kiri, kolom_kanan = st.columns([0.92, 1.08], gap="large")
        with kolom_kiri:
            tampilan.bab("1", "Parameter kunci")
            # Formulir hanya berisi pilihan ukuran dan tombol Generate.
            with st.form("form_generate_kunci", border=False):
                ukuran = st.selectbox(
                    "Ukuran kunci RSA (bit)",
                    PILIHAN_UKURAN,
                    index=0,
                    help="2048 sudah aman untuk edukasi; 4096 lebih kuat tetapi QR lebih padat.",
                )
                tekan = st.form_submit_button("Generate Kunci", type="primary")
            # Hanya jalankan pembuatan kunci saat tombol ditekan.
            if tekan:
                with st.spinner("Membuat pasangan kunci RSA..."):
                    private_pem, public_pem = buat_pasangan_kunci(ukuran)
                # Simpan di session_state lalu rerun agar stempel folio ikut berubah.
                st.session_state["kunci_privat"] = private_pem
                st.session_state["kunci_publik"] = public_pem
                st.session_state["ukuran_kunci"] = ukuran
                st.rerun()
            tampilan.bab("2", "Ketentuan")
            # Peringatan keamanan: kunci privat tidak boleh dibagikan.
            tampilan.pesan(
                "info",
                "Kunci privat tetap milik Anda",
                "Jangan bagikan kunci privat: siapa pun yang memegangnya dapat menandatangani "
                "dokumen atas namamu. Aplikasi tidak menyimpan kunci; unduh dan simpan sendiri.",
            )
        with kolom_kanan:
            # Pelat kanan: lembar kunci (kosong sebelum generate, terisi sesudahnya).
            kotak = tampilan.mulai_pelat("FOLIO 01—KUNCI", "Lembaran Kunci")
            with kotak:
                if not ada_kunci:
                    tampilan.badan_pelat(
                        '<div class="ds-kosong"><b>Belum ada kunci</b>Pilih ukuran di kiri lalu '
                        "tekan Generate Kunci. Pasangan kunci akan tampil di sini dalam format PEM."
                        "</div>"
                    )
                    tampilan.kaki_pelat("RSA 2048 / 4096", "PEM PKCS#8")
                else:
                    # Ambil kunci dari session_state (bytes PEM) lalu tampilkan sebagai teks.
                    ukuran_aktif = st.session_state.get("ukuran_kunci", 2048)
                    privat_pem = st.session_state["kunci_privat"].decode("ascii")
                    publik_pem = st.session_state["kunci_publik"].decode("ascii")
                    st.markdown(
                        '<div class="ds-plate-body" style="padding-bottom:0">'
                        '<div class="ds-subhead rahasia">Kunci privat <em>RAHASIA — jangan dibagikan</em></div>'
                        f'<div class="ds-kunci">{html.escape(privat_pem)}</div></div>',
                        unsafe_allow_html=True,
                    )
                    # Tombol unduh kunci privat (PEM).
                    st.download_button(
                        "Unduh Kunci Privat (.pem)",
                        data=st.session_state["kunci_privat"],
                        file_name="private_key.pem",
                        mime="application/x-pem-file",
                    )
                    st.markdown(
                        '<div class="ds-plate-body" style="padding-top:0;padding-bottom:0">'
                        '<div class="ds-subhead">Kunci publik <em>untuk verifikasi</em></div>'
                        f'<div class="ds-kunci">{html.escape(publik_pem)}</div></div>',
                        unsafe_allow_html=True,
                    )
                    # Tombol unduh kunci publik (PEM).
                    st.download_button(
                        "Unduh Kunci Publik (.pem)",
                        data=st.session_state["kunci_publik"],
                        file_name="public_key.pem",
                        mime="application/x-pem-file",
                    )
                    tampilan.kaki_pelat(f"RSA-{ukuran_aktif} · PEM PKCS#8", "Tanpa penyimpanan kunci")
