---
name: Digital Signature — Risalah Hukum
description: Alat tanda tangan digital .docx yang disusun seperti komentar undang-undang: kertas bond dingin, tinta, oxblood, dan bukti mesin di catatan pinggir.
colors:
  paper: "#F2F2EE"
  paper-raised: "#F7F7F3"
  paper-input: "#FAFAF7"
  ink: "#15181B"
  ink-soft: "#2B3036"
  ink-hover: "#23272B"
  on-accent: "#FFFFFF"
  oxblood: "#7B1E2B"
  oxblood-deep: "#5F151F"
  green-valid: "#1B6249"
  green-wash: "#EDF4F0"
  red-invalid: "#B3261E"
  red-wash: "#FBEFEE"
  amber-warn: "#7A5310"
  amber-wash: "#FBF5E8"
  rule: "#C9CDD1"
  rule-soft: "#DDDFE0"
  red-line: "#D9A5A1"
  green-line: "#A9C7BA"
  amber-line: "#DCC49B"
  slate: "#5B6470"
  rail-text: "#D7D9D6"
  accent-soft: "#F2C9CE"
  rail-muted: "#A9AFB5"
typography:
  display:
    fontFamily: "Spectral, Georgia, 'Times New Roman', serif"
    fontSize: "46px"
    fontWeight: 600
    lineHeight: 1.05
    letterSpacing: "-0.015em"
  display-compact:
    fontFamily: "Spectral, Georgia, 'Times New Roman', serif"
    fontSize: "34px"
    fontWeight: 600
    lineHeight: 1.05
    letterSpacing: "-0.015em"
  verdict:
    fontFamily: "Spectral, Georgia, 'Times New Roman', serif"
    fontSize: "82px"
    fontWeight: 700
    lineHeight: 0.95
    letterSpacing: "-0.025em"
  verdict-compact:
    fontFamily: "Spectral, Georgia, 'Times New Roman', serif"
    fontSize: "48px"
    fontWeight: 700
    lineHeight: 0.95
    letterSpacing: "-0.025em"
  brand:
    fontFamily: "Spectral, Georgia, 'Times New Roman', serif"
    fontSize: "23px"
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.015em"
  folio:
    fontFamily: "Spectral, Georgia, 'Times New Roman', serif"
    fontSize: "30px"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "-0.02em"
  folio-compact:
    fontFamily: "Spectral, Georgia, 'Times New Roman', serif"
    fontSize: "24px"
    fontWeight: 600
    lineHeight: 1
    letterSpacing: "-0.02em"
  plate-title:
    fontFamily: "Spectral, Georgia, 'Times New Roman', serif"
    fontSize: "17px"
    fontWeight: 600
    lineHeight: 1.2
  body:
    fontFamily: "Archivo, 'Helvetica Neue', Arial, sans-serif"
    fontSize: "14.5px"
    fontWeight: 400
    lineHeight: 1.55
  body-sm:
    fontFamily: "Archivo, 'Helvetica Neue', Arial, sans-serif"
    fontSize: "13.5px"
    fontWeight: 400
    lineHeight: 1.55
  compact:
    fontFamily: "Archivo, 'Helvetica Neue', Arial, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.5
  note:
    fontFamily: "Archivo, 'Helvetica Neue', Arial, sans-serif"
    fontSize: "12.5px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Archivo, 'Helvetica Neue', Arial, sans-serif"
    fontSize: "10.5px"
    fontWeight: 500
    lineHeight: 1.5
    letterSpacing: "0.08em"
  mono:
    fontFamily: "'Spline Sans Mono', ui-monospace, Menlo, Consolas, monospace"
    fontSize: "11.5px"
    fontWeight: 400
    lineHeight: 1.65
    fontFeature: "tnum"
  stamp:
    fontFamily: "'Spline Sans Mono', ui-monospace, Menlo, Consolas, monospace"
    fontSize: "9.5px"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0.08em"
  mono-md:
    fontFamily: "'Spline Sans Mono', ui-monospace, Menlo, Consolas, monospace"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.4
rounded:
  none: "0px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "14px"
  lg: "22px"
  xl: "32px"
  page-gutter: "46px"
components:
  button-primary:
    backgroundColor: "{colors.oxblood}"
    textColor: "#FFFFFF"
    rounded: "{rounded.none}"
    typography: "{typography.body}"
    padding: "10px 22px"
    height: "42px"
  button-primary-hover:
    backgroundColor: "{colors.oxblood-deep}"
    textColor: "#FFFFFF"
  button-outline:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    typography: "{typography.body}"
    padding: "10px 16px"
    height: "42px"
  input:
    backgroundColor: "{colors.paper-input}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    typography: "{typography.body}"
    height: "41px"
  plate:
    backgroundColor: "{colors.paper-raised}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
  plate-head:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    typography: "{typography.plate-title}"
    padding: "10px 14px"
  rail:
    backgroundColor: "{colors.ink}"
    textColor: "#D7D9D6"
    width: "252px"
  stamp:
    backgroundColor: "transparent"
    textColor: "{colors.slate}"
    rounded: "{rounded.none}"
    typography: "{typography.mono}"
    padding: "5px 7px"
---

# Design System: Digital Signature — Risalah Hukum

## Overview

**Creative North Star: "Risalah Hukum" (Statutory Commentary)**

Aplikasi ini adalah alat kerja tim legal, bukan halaman marketing. Dunianya adalah jurnal hukum dan komentar undang-undang: kertas bond dingin, tinta hampir hitam, oxblood sebagai satu-satunya aksen, garis rambut yang menyatukan formulir dengan bukti mesin, dan margin folio `§` yang mencatat bagian serta status seperti catatan pinggir. Tugas tetap dikenali seketika — rail navigasi di kiri, formulir sebagai pasal bernomor, pelat ringkasan berbingkai tinta, dan putusan verifikasi sebagai judul besar.

Dunia hanya menyumbang tipografi, palet, kepadatan, dan satu gerakan khas: **putusan verifikasi editorial** — kata VALID / TIDAK VALID diset besar dalam Spectral berwarna state, diikuti garis tinta dan konkordansi dua digest yang tidak dicampur. Kontrol tetap kontrol web standar (tombol, input, select, unggah berkas, tab) yang direstyle ke dalam kosakata dunia; tidak ada kostum kertas tua, tidak ada dasbor SaaS biru-putih, tidak ada gradien atau bayangan hias.

**Key Characteristics:**
- Kertas bond dingin (`#F2F2EE`) dengan tinta `#15181B` dan satu aksen oxblood `#7B1E2B`; hijau botol untuk VALID, merah sinyal untuk TIDAK VALID.
- Sudut siku 0px, garis rambut 1px, pelat berbingkai tinta dengan kepala gelap.
- Tiga suara huruf: Spectral (display & putusan), Archivo (kontrol & teks), Spline Sans Mono (digest, signature, folio, angka tabular).
- Rail tinta 252px dengan navigasi bernomor 01–03 dan catatan teknis di kaki.
- Putusan verifikasi berskala 82px dengan konkordansi dua kolom.

## Colors

Palet editorial yang tenang; warna hanya bekerja untuk peran nyata (aksi, status, struktur).

### Primary
- **Oxblood** (`#7B1E2B`): tombol aksi utama, penanda bagian aktif di rail, nomor pasal `§`, label konkordansi, fokus input.
- **Oxblood Deep** (`#5F151F`): keadaan hover/aktif tombol utama.

### Neutral
- **Bond Paper** (`#F2F2EE`): latar seluruh halaman kerja.
- **Raised Paper** (`#F7F7F3`): latar pelat dan panel hasil.
- **Input Paper** (`#FAFAF7`): latar field input, select, dropzone.
- **Ink** (`#15181B`): teks utama, rail, kepala pelat, garis batas tegas.
- **Ink Soft** (`#2B3036`): teks penjelasan panjang di dalam putusan.
- **Slate** (`#5B6470`): teks sekunder, label, placeholder, footer pelat.
- **Rule** (`#C9CDD1`) dan **Rule Soft** (`#DDDFE0`): garis rambut pemisah, border input, garis dalam pelat.
- **Ink Hover** (`#23272B`): latar hover item rail di atas tinta.
- **On Accent** (`#FFFFFF`): teks di atas oxblood dan tinta.
- **Rail Text** (`#D7D9D6`) dan **Accent Soft** (`#F2C9CE`): teks navigasi rail dan nomor aktif di atas oxblood.
- **Rail Muted** (`#A9AFB5`): teks sekunder di atas rail tinta.

### Status
- **Bottle Green** (`#1B6249`) di atas **Green Wash** (`#EDF4F0`), garis **Green Line** (`#A9C7BA`): status VALID / SAH / tersegel.
- **Signal Red** (`#B3261E`) di atas **Red Wash** (`#FBEFEE`), garis **Red Line** (`#D9A5A1`): status TIDAK VALID / gagal.
- **Amber** (`#7A5310`) di atas **Amber Wash** (`#FBF5E8`), garis **Amber Line** (`#DCC49B`): peringatan keamanan kunci privat.

### Named Rules
**The State Pair Rule.** Warna status tidak pernah berdiri sendiri: selalu berpasangan dengan kata (VALID / TIDAK VALID / SAH / TIDAK SAH), ikon SVG garis, dan teks alasan, sehingga status tetap terbaca tanpa warna.

## Typography

**Display / Body / Label-Mono Fonts:** Spectral (500–700, self-hosted WOFF2), Archivo (variable 100–900), Spline Sans Mono (variable 100–900). Ketiganya dimuat lokal dari `apps/web/static/fonts/`.

### Hierarchy
- **Display** (Spectral 600, `clamp(34px, 3.4vw, 46px)`, line-height 1.05, tracking -0.015em): judul halaman seperti "Tandatangani Dokumen"; versi mobile 34px.
- **Verdict** (Spectral 700, `clamp(48px, 5.4vw, 82px)`, line-height 0.95, tracking -0.025em): satu-satunya kata terbesar di aplikasi, khusus putusan verifikasi; versi mobile 48px.
- **Brand / Folio** (Spectral 700 23px untuk wordmark rail; Spectral 600 30px untuk angka `§`, 24px di mobile).
- **Plate Title** (Spectral 600, 17px): judul pelat "Lembaran Ringkasan", "Lembaran Kunci", "Putusan Verifikasi".
- **Lead / Body / Small** (Archivo 400: lead & body 14.5px line-height 1.55; alert 13.5px; teks kecil 13px; catatan & caption 12.5px).
- **Label / Stamp** (Archivo 500 10.5px tracking 0.08em uppercase untuk label field, judul pasal `§`, kepala kolom; Spline Sans Mono 600 9.5px untuk stamp & label folio).
- **Mono** (Spline Sans Mono 400–600, 10–11.5px line-height 1.65, `tnum`): digest, signature, kunci PEM, folio, tombol metadata; select & input kompak 13px.

## Layout

- **Shell:** rail tinta tetap 252px di kiri; area kerja `max-width: 1440px` dengan padding kiri 30px dan kanan 46px (mobile: 20px, padding atas 56px untuk header Menu).
- **Halaman:** strip meta topline (bagian aktif + folio/tanggal) di atas garis tinta; di bawahnya grid kolom `[1, 12]` — margin folio `§` bergaris rambut kanan, lalu kolom isi dengan judul + lead.
- **Kolom kerja:** dua kolom asimetris dalam kolom isi — formulir di kiri (rasio ±1.18fr) dan pelat di kanan (±0.82fr); verifikasi memakai 0.86fr : 1.14fr agar putusan lebih lebar.
- **Ritme spasi:** 4 / 8 / 14 / 22 / 32 px; lebih banyak ruang di atas judul pasal daripada di bawahnya; jarak antarkolom 32px.
- **Breakpoint:** 900px — rail menjadi drawer (tombol "Menu" / "Tutup"), margin folio berubah menjadi baris horizontal, kolom menumpuk, judul 34px, putusan 48px.

## Elevation & Depth

Sistem ini **datar** (flat): kedalaman dibuat lewat tinta vs kertas, garis rambut, dan pelat berbingkai — bukan bayangan. Satu-satunya lapisan mengambang adalah rail/drawer di mobile. Tidak ada `box-shadow` dekoratif pada kartu atau tombol.

**Shadow Vocabulary:** tidak ada (flat).

## Shapes

- **Sudut:** 0px di seluruh permukaan — tombol, input, select, dropzone, pelat, alert, stamp, tab. Tidak ada sudut membulat.
- **Garis:** 1px solid tinta untuk batas pelat, tombol outline, dan garis atas pasal; 1px rule untuk pemisah dalam pelat; input memakai border 1px rule dengan border-bottom 1px tinta.
- **Bingkai khas:** pelat `Lembaran …` (border tinta + kepala tinta penuh) dan putusan (border tinta + kepala tinta + garis tinta 2px di bawah kata putusan).

## Components

**Buttons.** Siku, tegas, tanpa bayangan. Primer: latar oxblood, teks putih, padding 10×22px, tinggi 42px; hover oxblood-deep; focus-visible outline 2px oxblood offset 2px; disabled opacity 0.45. Sekunder/unduh: latar transparan, border 1px tinta, teks tinta; hover latar tinta dan teks kertas.

**Inputs & Select.** Latar `#FAFAF7`, border 1px rule dengan border-bottom 1px tinta, radius 0, tinggi 41px; fokus border oxblood + ring 1px oxblood; placeholder slate kontras 5.7:1. Textarea kunci memakai Spline Sans Mono 11.5px.

**File Uploader.** Dropzone satu baris bergaya field: latar `#FAFAF7`, border rule + bawah tinta; keadaan kosong menampilkan tombol outline "Pilih berkas" dan teks "Tarik berkas .docx ke sini atau pilih dari perangkat · maks. 200 MB"; keadaan terisi menampilkan chip berkas (ikon dokumen SVG, nama, ukuran mono) dan tombol outline "Ganti berkas".

**Tabs (Tempel / Unggah kunci).** Dua tab kapital Archivo 600 11px tracking 0.07em di atas garis rule; tab aktif oxblood dengan indikator 2px oxblood.

**Rail Navigation.** Latar tinta, wordmark "Digital Signature" Spectral 700 23px + subjudul kapital berjarak, nav bernomor 01–03 (mono untuk nomor), item aktif berlatar oxblood dengan garis kiri putih 4px; kaki rail berisi catatan teknis mono.

**Plate ("Lembaran Ringkasan" / "Lembaran Kunci" / "Putusan Verifikasi").** Border 1px tinta, latar raised paper, kepala tinta dengan judul serif dan kode folio mono, isi berupa baris kunci–nilai (label kapital 112px | nilai mono), tombol unduh outline selebar pelat, kaki mono dengan garis atas rule.

**Stamp (margin folio).** Kotak border 1px currentColor, teks mono 9.5px kapital berjarak; warna slate (SIAP), hijau (AKTIF/TERSEGEL/SAH), merah (TIDAK SAH).

**Alert.** Kotak border penuh 1px berwarna state dengan latar wash dan judul mono kapital; tidak memakai garis samping.

**Signature Component — Putusan Verifikasi.** Blok berbingkai tinta dengan animasi masuk 0.55s (ease-out eksponensial) dan garis tinta yang memanjang 0.7s; kata putusan Spectral 700 hingga 82px dengan ikon SVG centang/silang; alasan Archivo 14px; baris meta waktu & algoritma; **Konkordansi Digest** dua kolom terpisah (digest dokumen dihitung ulang | digest signature hasil dekripsi kunci publik), hijau bila sama, merah bila berbeda, abu bila tidak dapat dipulihkan; `prefers-reduced-motion` mematikan animasi.

## Do's and Don'ts

### Do:
- **Do** pertahankan sudut 0px, border 1px tinta, dan latar kertas bond dingin `#F2F2EE` di semua permukaan.
- **Do** tampilkan status VALID / TIDAK VALID dengan kata besar, ikon SVG, dan warna state sekaligus.
- **Do** tampilkan digest dokumen dan digest signature di dua kolom terpisah yang tidak dicampur.
- **Do** gunakan Spline Sans Mono untuk semua data mesin (digest, signature, PEM, folio, waktu) dengan `tnum`.
- **Do** pastikan tombol dan tautan memiliki focus-visible outline 2px oxblood dan kontras teks ≥4.5:1.

### Don't:
- **Don't** memakai sudut membulat, bayangan dekoratif, gradien, atau efek kaca.
- **Don't** memakai emoji atau glyph Unicode sebagai ikon; gunakan SVG garis.
- **Don't** menambah eyebrow/kicker dekoratif di atas judul; topline hanya untuk wayfinding bagian & folio.
- **Don't** memakai warna state untuk dekorasi; hijau khusus VALID/SAH, merah khusus TIDAK VALID/gagal, amber khusus peringatan.
- **Don't** menampilkan teks bawaan berbahasa Inggris dari komponen Streamlit (tombol unggah, instruksi input) — label antarmuka wajib Bahasa Indonesia.
