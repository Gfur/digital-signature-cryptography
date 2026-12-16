# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Tim legal dan profesional yang sehari-hari menandatangani atau memeriksa kontrak digital
(mis. legal ops, notaris, procurement, manajer kontrak). Mereka memakai aplikasi ini saat
harus membubuhkan tanda tangan digital pada dokumen `.docx` pihak sendiri dan saat menerima
dokumen bertanda yang perlu dipastikan keasliannya. (Ditetapkan dari jawaban pengguna.)

## Product Purpose

Menandatangani dokumen `.docx` milik sendiri secara digital dan memverifikasi keaslian
dokumen bertanda. Aplikasi bekerja pada salinan: menempelkan blok tanda tangan dua kolom
dengan segel QR berisi signature RSA, tanpa mengubah file asli. Verifikasi membuktikan
apakah teks dokumen masih sama dengan yang ditandatangani memakai kunci publik penandatangan.
Sukses berarti pengguna bisa menandatangani cepat, mengunduh dokumen yang terlihat seperti
kontrak sungguhan, dan memeriksa keaslian dengan jawaban VALID / TIDAK VALID yang tidak
ambigu.

## Positioning

Tanda tangan digital dihitung dari seluruh teks `.docx` (paragraf + tabel) dan disematkan
sebagai gambar QR murni di dalam sel gabungan tabel tanda tangan dua kolom — satu file
`.docx` utuh, tanpa metadata segel yang terlihat, tanpa server, tanpa penyimpanan kunci.
Verifikasi dilakukan dari file `.docx` itu sendiri: hash ulang teks, decode QR, cek kunci
publik.

## Operating Context

- Dokumen sumber dibuat di Word/LibreOffice dan diunggah sebagai `.docx`.
- Kunci RSA (privat/publik, PEM) dibuat di halaman Generate Kunci dan didistribusikan manual
  oleh pengguna; aplikasi tidak menyimpan kunci siapa pun.
- Alur tiga halaman: Generate Kunci → Tandatangani Dokumen → Verifikasi Kontrak.
- Bahasa antarmuka: Bahasa Indonesia.
- Pengguna membutuhkan ketelitian dan kepercayaan: status verifikasi harus terbaca dalam
  sekejap, digest dan signature mudah dibandingkan, tidak ada gimmick.

## Capabilities and Constraints

- Generate pasangan kunci RSA 2048/4096 (PEM) dan unduh.
- Tandatangani: unggah `.docx`, nama pihak pertama, identitas opsional pihak pertama
  (label + nilai; hanya dicetak bila keduanya terisi), nama pihak kedua, pilih hash
  (SHA-256, SHA-384, SHA-512, SHA3-256), kunci privat → ringkasan digest hex + signature
  base64 + unduh `namafile-signed.docx`.
- Blok tanda tangan di akhir dokumen: tabel 2 kolom × 6 baris tanpa border, semua sel rata
  tengah, header "Pihak pertama," | "Pihak kedua,", QR murni di sel gabungan vertikal kolom
  kanan baris 2–4, nama kedua pihak di baris 5, identitas opsional di baris 6 kiri.
  Dilarang menambah penanda atau teks metadata segel apa pun.
- Verifikasi: unggah `.docx` bertanda + kunci publik → VALID/TIDAK VALID + penjelasan
  (digest dokumen vs digest hasil dekripsi signature, waktu penandatanganan, algoritma).
- Batasan: hanya `.docx`; header/footer/text box/shape tidak ikut di-hash; tanpa PKI/CA,
  multi-signer, database, login, atau penyimpanan kunci.
- Stack tetap: Python 3.12, uv workspace, Streamlit, `signature_core` (cryptography,
  python-docx, qrcode, opencv-python-headless), pytest. `uv sync`,
  `uv run streamlit run apps/web/app.py`, dan `uv run pytest` harus tetap berjalan.

## Brand Commitments

- Bahasa Indonesia di seluruh antarmuka dan komentar kode.
- Kesan resmi, teliti, dan terpercaya layaknya instrumen kontrak; tanpa gimmick.
- Nama "Digital Signature" pada navigasi boleh dipertahankan atau dirapikan selama maksud
  produk tetap jelas.

## Evidence on Hand

- `PRD.md` — rencana produk awal (alur PDF sudah digantikan).
- `INSTRUKSI_PERUBAHAN_ALUR.md` — aturan alur `.docx` dan blok tanda tangan yang berlaku.
- `Pertemuan14-15_Digital_Signatures.md` — referensi konsep kriptografi.
- `contoh tabel tanda tangan.docx` — struktur acuan blok tanda tangan.
- Implementasi berjalan di `packages/core` dan `apps/web` (Streamlit).

## Product Principles

1. Keaslian dibuktikan, bukan diklaim: setiap status VALID/TIDAK VALID disertai alasan dan
   perbandingan digest yang bisa diperiksa.
2. Dokumen tetap terlihat seperti kontrak sungguhan: segel hanya QR, tanpa teks metadata.
3. File asli pengguna tidak pernah diubah; semua operasi pada salinan di memori.
4. Sedikit langkah, jelas urutannya: tiga tugas utama, satu aksi utama per halaman.
5. Kunci tetap milik pengguna: tidak ada penyimpanan kunci, tidak ada server state.

## Accessibility & Inclusion

- Status VALID/TIDAK VALID tidak boleh dibedakan hanya lewat warna; selalu ada teks dan
  ikon/bentuk yang jelas.
- Kontras teks memenuhi WCAG AA (≥4.5:1 untuk teks isi, ≥3:1 untuk teks besar).
- Semua kontrol dapat dioperasikan dengan keyboard dan memiliki label yang jelas.
