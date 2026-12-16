# Aplikasi Digital Signature — Dokumen .docx Bertanda Tangan Digital

Aplikasi web untuk menandatangani dan memverifikasi **dokumen .docx** milik sendiri.
Konsepnya mengikuti materi kuliah Pertemuan 14–15 (Hash → Sign dengan kunci privat RSA →
QR → Verify dengan kunci publik): pengguna mengunggah `.docx` yang dibuat di Word/LibreOffice,
aplikasi menghitung hash teks isi dokumen, menandatanganinya dengan kunci privat RSA, lalu
menempelkan blok tanda tangan dua kolom (mengikuti struktur `contoh tabel tanda tangan.docx`,
tanpa border) dengan **segel QR berisi signature** di sel kolom pihak kedua. File asli tidak
pernah diubah; hasilnya salinan baru `namafile-signed.docx`.

Tanda tangan digital di sini adalah **nilai kriptografis** (bukan tanda tangan tulisan tangan
yang dipindai). Hash dihitung dari seluruh teks dokumen — mengubah isi, nama pihak, atau
identitas walau satu karakter membuat verifikasi menjadi **TIDAK VALID**. Siapa pun dapat
memverifikasi `.docx` bertanda asalkan memegang kunci publik penandatangan; aplikasi tidak
menyimpan kunci siapa pun dan tidak memakai PKI/certificate authority (kunci publik
didistribusikan manual).

## Struktur Monorepo

```
digital-signature-cryptography/
├── pyproject.toml          # root: uv workspace (members: apps/*, packages/*)
├── Dockerfile              # image aplikasi (python:3.12-slim + uv)
├── compose.yaml            # jalankan dengan: docker compose up --build
├── apps/
│   └── web/                # aplikasi Streamlit (UI saja, 3 halaman)
│       ├── app.py          # entry point + navigasi sidebar
│       └── ui/             # kunci, tanda_tangan, verifikasi, komponen
├── packages/
│   └── core/               # library inti (tanpa Streamlit)
│       ├── src/signature_core/
│       │   ├── keys.py         # generate & muat kunci RSA (PEM)
│       │   ├── signing.py      # hash teks, sign, verify, pulihkan digest
│       │   ├── qr.py           # buat gambar QR (PNG)
│       │   ├── docx_text.py    # SATU fungsi ekstraksi teks (paragraf + tabel)
│       │   ├── docx_builder.py # sign dua tahap: blok 2 kolom → hash/sign → QR
│       │   ├── docx_qr.py      # cari & decode QR dari word/media/* di zip .docx
│       │   └── verification.py # pipeline verifikasi .docx
│       └── tests/              # pytest: ekstraksi, penandatanganan, verifikasi
└── README.md
```

Aturan dependensi: `apps/web` hanya memanggil API `signature_core` (tidak menyentuh library
kripto/docx/QR langsung), sedangkan `packages/core` dapat dites dan dipakai terpisah dari UI.

## Cara Menjalankan

```bash
uv sync
uv run pytest
uv run streamlit run apps/web/app.py
```

`uv sync` dari root memasang Python 3.12 (via `uv`), seluruh dependensi, aplikasi web, dan
library inti. Lalu buka URL yang ditampilkan Streamlit (biasanya http://localhost:8501).

### Menjalankan dengan Docker

```bash
# Opsi 1: Docker Compose
docker compose up --build

# Opsi 2: Docker langsung
docker build -t digital-signature-cryptography .
docker run --rm -p 8501:8501 digital-signature-cryptography
```

Buka http://localhost:8501. Image memakai `python:3.12-slim`, memasang dependensi dari
`uv.lock` lewat `uv sync --frozen --no-dev`, dan menyertakan health check pada
`/_stcore/health`. Berkas `Dockerfile`, `compose.yaml`, dan `.dockerignore` ada di root repo.

## Halaman Aplikasi

1. **Generate Kunci** — pilih RSA 2048/4096, unduh `private_key.pem` dan `public_key.pem`.
2. **Tandatangani Dokumen** — unggah `.docx`, isi nama pihak pertama, identitas opsional
   pihak pertama (label bebas + nilai; baris identitas hanya dicetak bila keduanya terisi),
   nama pihak kedua, pilih fungsi hash (SHA-256, SHA-384, SHA-512, SHA3-256), tempel/unggah
   kunci privat → tampil ringkasan (digest hex, signature base64) + unduh `.docx` bertanda.
3. **Verifikasi Kontrak** — unggah `.docx` bertanda + kunci publik → hasil **VALID** atau
   **TIDAK VALID** beserta penjelasan (digest dokumen vs digest hasil dekripsi signature,
   waktu penandatanganan, algoritma).

## Blok Tanda Tangan di Dokumen

Di akhir dokumen hasil ada tabel **2 kolom × 6 baris tanpa border** yang mengikuti struktur
`contoh tabel tanda tangan.docx`, dengan semua teks sel rata tengah:

| Baris | Kolom kiri | Kolom kanan |
|---|---|---|
| 1 | `Pihak pertama,` | `Pihak kedua,` |
| 2–4 | ruang tanda tangan (kosong) | **sel gabungan vertikal** berisi gambar QR murni |
| 5 | nama pihak pertama | nama pihak kedua |
| 6 | identitas pihak pertama (`label: nilai`) bila diisi | (kosong) |

Baris identitas hanya diisi jika label **dan** nilai keduanya diisi. Tidak ada penanda atau
teks metadata apa pun di sekitar QR; segelnya murni gambar QR di dalam sel gabungan kolom
pihak kedua. QR berisi JSON minimal:

```json
{"waktu": "<timestamp ISO 8601>", "algoritma": "RSA-2048 + SHA-256", "signature": "<base64>"}
```

## Aturan Hash (Kunci Kebenaran)

1. **Satu fungsi ekstraksi teks** (`ekstrak_teks_docx`) dipakai saat sign maupun verify:
   membaca semua paragraf dan isi tabel sesuai urutan XML dokumen (termasuk tabel bersarang
   dan tabel blok tanda tangan).
2. Saat **sign** (dua tahap):
   - **Tahap 1:** salin `.docx` di memori, tambahkan tabel blok tanda tangan lengkap sesuai
     struktur di atas (header, nama, identitas; sel gabungan dibiarkan kosong) **tanpa QR**
     → ekstrak teks salinan itu → buang semua whitespace → hash → sign dengan kunci privat
     RSA (PKCS#1 v1.5) → dapat signature.
   - **Tahap 2:** buat QR dari signature, sisipkan gambar QR ke sel gabungan kolom pihak
     kedua (baris 2–4), simpan sebagai `namafile-signed.docx`. QR adalah gambar sehingga
     tidak terbaca sebagai teks — simetri sign ↔ verify dijamin oleh konstruksi.
3. Saat **verify**: ekstrak teks seluruh dokumen bertanda → buang whitespace → hash →
   decode QR dari gambar di `word/media/*` di dalam zip `.docx` (dicoba satu per satu dengan
   OpenCV sampai QR ditemukan) → pulihkan digest dengan kunci publik → bandingkan digest.
4. File asli tidak pernah diubah: aplikasi hanya membaca unggahan dan menghasilkan salinan
   baru (`namafile-signed.docx`).

## Batasan yang Disengaja

- Hanya dokumen **.docx** yang dapat ditandatangani (bukan .odt, .txt, gambar scan, atau PDF).
- Header, footer, serta teks di text box/shape **tidak ikut di-hash** (isi kontrak ada di
  paragraf & tabel); hanya perubahan teks di paragraf/tabel yang terdeteksi.
- Bukan pengganti PKI/PAdES: tanpa certificate authority, tanpa database/login, tanpa
  multi-signer; ini aplikasi untuk menunjukkan cara kerja tanda tangan digital.

## Teknologi

Python 3.12, `uv` workspace, Streamlit, `cryptography` (RSA + hash), `python-docx`
(baca/tulis `.docx`), `qrcode[pil]` (buat QR), `opencv-python-headless` (decode QR), dan
`pytest` (+ helper PIL untuk membuat gambar uji).
