"""Fixture bersama untuk pengujian package signature_core."""

import pytest

from signature_core import buat_pasangan_kunci


@pytest.fixture(scope="session")
def pasangan_kunci() -> tuple[bytes, bytes]:
    """Membuat satu pasangan kunci RSA-2048 sekali untuk seluruh test.

    Output: tuple (private_pem, public_pem) dalam bytes.
    """
    # scope="session" agar pembuatan kunci yang relatif mahal hanya sekali.
    return buat_pasangan_kunci(2048)


@pytest.fixture(scope="session")
def pasangan_kunci_lain() -> tuple[bytes, bytes]:
    """Membuat pasangan kunci RSA-2048 kedua untuk menguji kunci publik salah.

    Output: tuple (private_pem, public_pem) dalam bytes.
    """
    # Kunci ini tidak berpasangan dengan fixture pasangan_kunci di atas.
    return buat_pasangan_kunci(2048)


@pytest.fixture
def docx_contoh() -> bytes:
    """Menyediakan dokumen .docx contoh berisi paragraf dan tabel.

    Output: bytes file .docx yang dibuat di memori lewat helper test.
    """
    # Import di dalam fixture agar folder tests sudah ada di sys.path pytest.
    from helpers_docx import buat_docx

    # Dokumen ini mensimulasikan kontrak yang dibuat pengguna di Word/LibreOffice.
    return buat_docx(
        paragraf=[
            "PERJANJIAN KERJA SAMA PENGEMBANGAN APLIKASI",
            "Pihak Pertama: Budi Santoso, Jakarta",
            "Pihak Kedua: Siti Aminah, Bandung",
            "Para pihak sepakat untuk bekerja sama dalam pengembangan aplikasi digital.",
        ],
        tabel=[
            ["Ketentuan", "Nilai"],
            ["Nilai kontrak", "Rp 25.000.000"],
            ["Jangka waktu", "3 bulan"],
        ],
    )
