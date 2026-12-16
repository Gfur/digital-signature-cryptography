"""Operasi hash, tanda tangan, dan verifikasi tanda tangan RSA lewat `cryptography`."""

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa, utils

# Pemetaan nama algoritma hash (untuk UI/QR) ke kelas hash milik `cryptography`.
NAMA_HASH: dict[str, type[hashes.HashAlgorithm]] = {
    "SHA-256": hashes.SHA256,
    "SHA-384": hashes.SHA384,
    "SHA-512": hashes.SHA512,
    "SHA3-256": hashes.SHA3_256,
}


def algoritma_hash(nama_hash: str) -> hashes.HashAlgorithm:
    """Mengubah nama hash menjadi objek algoritma `cryptography`.

    Input: nama_hash salah satu kunci NAMA_HASH (mis. "SHA-256").
    Proses: memeriksa nama lalu membuat instance kelas hash-nya.
    Output: objek HashAlgorithm yang siap dipakai library.
    """
    # Tolak nama yang tidak dikenal agar tidak salah pilih algoritma diam-diam.
    if nama_hash not in NAMA_HASH:
        raise ValueError(f"Algoritma hash tidak didukung: {nama_hash}.")
    return NAMA_HASH[nama_hash]()


def hash_teks(teks: str, nama_hash: str = "SHA-256") -> bytes:
    """Menghitung digest dari teks dokumen setelah whitespace dibuang.

    Input: teks mentah (mis. hasil ekstraksi .docx) dan nama algoritma hash.
    Proses: membuang semua karakter whitespace, mengubah ke UTF-8, lalu
    menghitung hash memakai API `cryptography`.
    Output: digest (message digest) dalam bentuk bytes.
    """
    # Normalisasi: semua spasi, tab, dan baris baru dibuang agar perbedaan
    # pembungkusan baris/format teks tidak memengaruhi digest. Aturan ini
    # dipakai simetris saat sign & verify.
    teks_tanpa_spasi = "".join(teks.split())
    # Hitung hash dengan API streaming `cryptography` (bukan implementasi manual).
    penghitung = hashes.Hash(algoritma_hash(nama_hash))
    penghitung.update(teks_tanpa_spasi.encode("utf-8"))
    return penghitung.finalize()


def tandatangani_digest(digest: bytes, kunci_privat: rsa.RSAPrivateKey, nama_hash: str) -> bytes:
    """Menandatangani digest dengan kunci privat RSA (skema PKCS#1 v1.5).

    Input: digest bytes, kunci privat RSA, dan nama hash yang dipakai.
    Proses: meminta `cryptography` menandatangani digest yang sudah dihitung
    (Prehashed) memakai padding PKCS#1 v1.5.
    Output: signature RSA dalam bentuk bytes.
    """
    # Prehashed memberi tahu library bahwa `digest` sudah dihitung oleh hash_teks,
    # sehingga library tidak menghash ulang data.
    return kunci_privat.sign(
        digest,
        padding.PKCS1v15(),
        utils.Prehashed(algoritma_hash(nama_hash)),
    )


def verifikasi_digest(
    digest: bytes, signature: bytes, kunci_publik: rsa.RSAPublicKey, nama_hash: str
) -> bool:
    """Memeriksa apakah signature cocok dengan digest dan kunci publik.

    Input: digest yang dihitung dari dokumen, signature dari QR, kunci publik.
    Proses: meminta `cryptography` memverifikasi signature; jika tidak cocok
    library melempar InvalidSignature.
    Output: True jika signature valid, False jika tidak.
    """
    try:
        # Library mencocokkan isi signature dengan digest memakai kunci publik.
        kunci_publik.verify(
            signature,
            digest,
            padding.PKCS1v15(),
            utils.Prehashed(algoritma_hash(nama_hash)),
        )
        return True
    except InvalidSignature:
        # Signature palsu/berbeda/rusak dilaporkan sebagai False, bukan error.
        return False


def pulihkan_digest(signature: bytes, kunci_publik: rsa.RSAPublicKey, nama_hash: str) -> bytes | None:
    """Memulihkan digest asli dengan membuka signature memakai kunci publik.

    Input: signature bytes, kunci publik RSA, dan nama hash yang dipakai.
    Proses: `recover_data_from_signature` membuka bungkus PKCS#1 v1.5 dan
    mengembalikan DigestInfo (DER); bytes digest berada di bagian akhirnya.
    Output: digest bytes, atau None bila signature tidak bisa dipulihkan
    (misalnya kunci publik salah atau signature rusak).
    """
    algoritma = algoritma_hash(nama_hash)
    try:
        # Kebalikan dari sign: "dekripsi" signature dengan kunci publik.
        digest_info = kunci_publik.recover_data_from_signature(
            signature, padding.PKCS1v15(), algoritma
        )
    except (InvalidSignature, ValueError):
        # Padding atau struktur DigestInfo tidak valid -> kunci publik hampir pasti salah.
        return None
    if digest_info is None:
        return None
    # DigestInfo berformat ASN.1 dan diakhiri digest mentah; potong sesuai ukuran hash.
    return digest_info[-algoritma.digest_size:]
