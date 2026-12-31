# 🎬 nekopoi-renamer

Python-based automation tool untuk **merapikan, menstandarkan, mengelompokkan, dan mengelola koleksi video NekoPoi & JAV** secara otomatis.

Walaupun namanya `nekopoi-renamer`, script ini pada dasarnya bisa memproses berbagai file video. Fokus utamanya adalah membuat filename lebih konsisten sekaligus memisahkan file berdasarkan kategori, sumber, dan kondisi tertentu.

> ⚠️ **Catatan:** README ini mendokumentasikan perilaku script versi terbaru. Beberapa fitur bergantung pada isi `author.txt`, `keyword.txt`, dan `cosplay.txt` milik pengguna.

---

## ✨ Fitur Utama

### 🎯 Smart Renaming

Mendukung file video:

- `.mp4`
- `.mkv`
- `.mov`
- `.webm`

Script mencoba mengenali bagian penting dari filename, kemudian menyusunnya kembali menjadi format yang konsisten.

Secara umum hasil rename dapat berisi:

```text
[NTR] - [CODE] - [STUDIO/AUTHOR] - [TITLE] - [EPISODE/VOLUME/PART] [UNCENSORED] [RESOLUTION]
```

Bagian yang tidak ditemukan akan dilewati secara otomatis.

---

## 🧠 Automatic Detection

### 🎟️ JAV / Video Code

Script menggunakan daftar pola dan whitelist code untuk menghindari salah deteksi terhadap angka biasa di dalam judul.

Beberapa kelompok code yang didukung antara lain:

- FC2 / FC2-PPV
- SSNI
- SSIS
- DLDSS
- MIAA
- MIDV
- IPX
- STARS
- CAWD
- HMN
- FSDSS
- JUQ
- FOCS
- RCTD
- REAL
- KBJ
- HEYZO
- SIRO
- 1PON
- CARIB
- FPRE
- JDKR
- MDWP
- PMA
- MIAB
- MIDA
- MIMK
- SNOS
- START
- MUDR
- ABF / ABP / ADN / ATID
- BF / BLK / EBOD / EBWH
- GANA / GOPJ / JUR / MEYD
- NIMA / NSFS / PRED
- S-Cute / SUPA / TEK / WANZ / XVSR
- dan beberapa prefix custom lainnya

Selain prefix yang dikenal, pola generic digunakan secara terbatas untuk menangani format code tertentu tanpa menganggap setiap kombinasi huruf + angka sebagai code.

Contoh normalisasi:

```text
ABP123      → ABP-123
FC21234567  → FC2-PPV-1234567
```

> Daftar code sengaja tidak dibuat terlalu bebas karena angka seperti `Episode-12`, `Part-03`, `Season-02`, atau `NTR-01` dapat menyebabkan false positive jika pola dibuat terlalu umum.

---

### 📺 Resolution Detection

Mendeteksi resolution berikut:

- `360P`
- `480P`
- `720P`
- `1080P`
- `1440P`
- `2160P`

Resolution yang ditemukan akan dipindahkan ke bagian akhir filename.

Contoh:

```text
Some Title 1080p.mp4
→ Some Title 1080P.mp4
```

---

### 🔒 UNCENSORED Detection

Mendeteksi penanda seperti:

- `U`
- `UC`
- `UNCEN`
- `UNCENSORED`
- beberapa suffix terkait seperti `LEAK` / `MR` pada code yang mendukungnya

Penanda yang berhasil dikenali dapat digunakan sebagai suffix filename.

---

### 🧩 Dimension Detection

Mendeteksi:

- `2D`
- `3D`
- `LIVE2D`
- `L2D`

Informasi ini digunakan sebagai bagian dari title ketika ditemukan.

---

## 🔞 NTR Detection

Script mempunyai daftar keyword NTR yang cukup luas, termasuk istilah bahasa Inggris dan Indonesia.

Contoh keyword:

```text
ntr
netorare
netori
netorase
cheating
cuckold
cuck
affair
adultery
infidelity
betrayal
unfaithful
side piece
stolen wife
wife sharing
sharing
istri orang
suami orang
selingkuh
selingkuhan
perselingkuhan
pihak ketiga
istri dicuri
berbagi istri
berbagi pasangan
```

Deteksi NTR hanya diperlakukan sebagai prefix ketika keyword ditemukan pada posisi yang sesuai. Kemunculan kata `ntr` di tengah judul tidak otomatis membuat seluruh judul menjadi NTR.

Contoh:

```text
NTR Some Title.mp4
→ NTR - Some Title.mp4
```

Sedangkan judul seperti:

```text
I Made My Girlfriend Love NTR Part.mp4
```

tidak dipotong hanya karena memiliki kata `NTR` di tengah judul.

---

## 👤 Studio / Author Detection

Studio atau author dapat dikenali melalui:

### `author.txt`

Daftar author/studio dapat dikelola melalui file:

```text
author.txt
```

### Format `by StudioName`

Filename dengan pola seperti:

```text
Some Title by StudioName.mp4
```

dapat diproses sebagai informasi studio/author.

Nama author yang baru ditemukan melalui pola `by ...` juga dapat ditambahkan ke `author.txt` ketika script dijalankan dalam mode non-dry-run.

---

## 🧹 Intelligent Cleaning

Sebelum proses rename, script membersihkan berbagai noise dari filename.

Yang ditangani antara lain:

- URL
- domain spam
- domain downloader
- `nekopoi` / variasi penulisan tertentu
- `alqanime`
- bracket `[]`, `{}`, `()`
- underscore
- spasi berulang
- dash berlebihan
- metadata subtitle
- metadata resolution
- metadata uncensored
- code dan studio yang sudah berhasil diekstrak

Domain spam yang dikenali mencakup berbagai TLD umum seperti `.care`, `.fun`, `.tv`, `.id`, `.io`, `.xyz`, `.site`, `.club`, `.live`, dan lainnya.

---

## 🔤 Keyword Preservation

Keyword tertentu dapat dipertahankan menggunakan:

```text
keyword.txt
```

File ini digunakan untuk menentukan keyword yang perlu dipertahankan ketika proses cleaning / normalisasi filename dilakukan.

---

# 🚫 Smart Bypass System

Tidak semua file seharusnya diproses oleh rename engine. Karena itu script mempunyai beberapa **hard bypass**.

File yang terkena hard bypass akan langsung diarahkan ke folder tujuan tanpa masuk ke proses rename normal.

### #️⃣ Hashtag

Hashtag diproses berdasarkan kategori yang dikenali script. **Hashtag khusus** akan diarahkan ke subfolder masing-masing, sedangkan hashtag umum yang tidak cocok dengan kategori khusus tetap masuk ke `Lainnya/`.

#### Hashtag khusus

Kategori yang dikenali:

- `#funfact` → `Lainnya/Fun Fact/`
- `#cosplay` atau `#cosplayer` → `Lainnya/Cosplay/`
- `#tiktok` → `Lainnya/TikTok/`
- `#douyin` → `Lainnya/Douyin/`
- `#vtuber` → `Lainnya/Vtuber/`
- `#hot` → `Lainnya/Hot/`
- Hashtag game → `Lainnya/Game/<Nama Game>/` (daftar lengkap di tabel berikut).
- `#meme` → `Lainnya/Meme/`
- `#tutorial` → `Lainnya/Tutorial/`
- `#mmd` → `Lainnya/MMD/`
- `#hentai` atau `#anime` → `Lainnya/Anime/`
- `#doujin`, `#manga`, `#manwha`, atau `#manhwa` → `Lainnya/Komik/`

#### Game Tags

Hashtag game dikelompokkan ke dalam folder `Lainnya/Game/`. Beberapa game menerima alias hashtag agar variasi penulisan tetap masuk ke folder yang sama.

| Hashtag | Folder tujuan |
|---|---|
| `#genshinimpact` | `Lainnya/Game/Genshin Impact/` |
| `#zzzero` | `Lainnya/Game/Zenless Zone Zero/` |
| `#wutheringwaves` atau `#wuwa` | `Lainnya/Game/Wuthering Waves/` |
| `#bluearchive` | `Lainnya/Game/Blue Archive/` |
| `#hsr` atau `#honkaistarrail` | `Lainnya/Game/Honkai Star Rail/` |
| `#arknightsendfield` atau `#endfield` | `Lainnya/Game/Arknights Endfield/` |
| `#arknights` | `Lainnya/Game/Arknights/` |
| `#azurlane` | `Lainnya/Game/Azur Lane/` |
| `#nikke` | `Lainnya/Game/Goddess of Victory NIKKE/` |
| `#reverse1999` | `Lainnya/Game/Reverse 1999/` |
| `#pgr` atau `#punishinggrayraven` | `Lainnya/Game/Punishing Gray Raven/` |
| `#girlsfrontline2` atau `#gfl2` | `Lainnya/Game/Girls Frontline 2/` |
| `#infinitynikki` | `Lainnya/Game/Infinity Nikki/` |
| `#duetnightabyss` | `Lainnya/Game/Duet Night Abyss/` |
| `#nte` atau `#nevernesstoeverness` | `Lainnya/Game/Neverness to Everness/` |
| `#browndust2` | `Lainnya/Game/Brown Dust 2/` |
| `#snowbreak` | `Lainnya/Game/Snowbreak/` |
| `#limbuscompany` | `Lainnya/Game/Limbus Company/` |
| `#pathtonowhere` | `Lainnya/Game/Path to Nowhere/` |
| `#umamusume` | `Lainnya/Game/Umamusume/` |

Game tag diproses sebagai kategori hashtag khusus. Jika beberapa hashtag game terdeteksi dalam satu filename, script memilih satu berdasarkan urutan prioritas internalnya; file tidak diduplikasi ke beberapa folder.

Kombinasi kategori tertentu memiliki folder khusus:

| Hashtag | Tujuan |
|---|---|
| `#tiktok #hot` | `Lainnya/TikTok/Hot/` |
| `#douyin #hot` | `Lainnya/Douyin/Hot/` |
| `#vtuber #hot` | `Lainnya/Vtuber/Hot/` |
| `#cosplay #hot` atau `#cosplayer #hot` | `Lainnya/Cosplay/Hot/` |

#### Prioritas #funfact

Jika `#funfact` muncul bersama hashtag kategori yang didukung oleh aturan kombinasi di bawah, `Fun Fact` menjadi folder induk dan kategori tersebut ditempatkan sebagai subfolder. Hashtag yang belum memiliki aturan kombinasi khusus tidak otomatis dibuatkan subfolder.

Contoh:

| Hashtag | Tujuan |
|---|---|
| `#funfact` | `Lainnya/Fun Fact/` |
| `#funfact #tiktok` | `Lainnya/Fun Fact/TikTok/` |
| `#funfact #tiktok #hot` | `Lainnya/Fun Fact/TikTok/Hot/` |
| `#funfact #douyin #hot` | `Lainnya/Fun Fact/Douyin/Hot/` |
| `#funfact #vtuber` | `Lainnya/Fun Fact/Vtuber/` |
| `#funfact #vtuber #hot` | `Lainnya/Fun Fact/Vtuber/Hot/` |
| `#funfact #cosplay #hot` | `Lainnya/Fun Fact/Cosplay/Hot/` |
| `#funfact #genshinimpact` | `Lainnya/Fun Fact/Game/Genshin Impact/` |
| `#funfact #wuwa` | `Lainnya/Fun Fact/Game/Wuthering Waves/` |
| `#funfact #meme` | `Lainnya/Fun Fact/Meme/` |

> **Catatan:** kategori `Tutorial`, `MMD`, `Anime`, dan `Komik` sudah dikenali sebagai kategori tunggal, tetapi belum memiliki aturan subfolder khusus di dalam `Fun Fact`. Kategori game sudah memiliki aturan khusus dan masuk ke `Fun Fact/Game/<Nama Game>/`.

Jika tidak ada hashtag khusus yang dikenali, file dengan hashtag tetap diarahkan ke `Lainnya/` seperti sebelumnya.

Nama file tetap dipertahankan; proses ini hanya mengatur lokasi file.

---

### 😀 Emoji / Unicode Symbol

Script mempunyai deteksi emoji/symbol Unicode yang cukup agresif untuk mencegah file dengan emoji lolos ke rename engine.

Jika terdeteksi:

```text
→ Lainnya/
```

Nama file tetap dipertahankan.

---

### 📱 WhatsApp Video

File yang namanya diawali dengan `WhatsApp Video` (tidak membedakan huruf besar/kecil) dipisahkan ke:

```text
Lainnya/WhatsApp Video/
```

Contoh:

```text
WhatsApp Video 2026-05-02 at 20.15.08.mp4
→ Lainnya/WhatsApp Video/WhatsApp Video 2026-05-02 at 20.15.08.mp4
```

Nama file dipertahankan. Kategori ini diproses sebelum bypass hashtag umum dan filter berikutnya.

---

### 📥 Social Media Downloader

Filename yang mengandung penanda downloader tertentu akan langsung diarahkan ke `Lainnya/`.

Contoh penanda yang dikenali:

- `snapsave`
- `fbdownload`
- `fdownloader`
- `savefrom`
- `fbcdn`
- `ssstik`
- `facebook`

---

### 🇬🇧 English Subtitle

File yang jelas ditandai sebagai English subtitle akan diarahkan ke:

```text
English/
```

Penanda yang dikenali antara lain:

- `english`
- `engsub`
- `engsubs`
- `eng sub`
- `eng subs`
- `subtitle english`
- `subtitle eng`
- `sub eng`
- `sub english`
- `subbed english`
- `subbed eng`
- `v1x`

File English bypass tidak masuk ke rename engine normal.

---

## 🎭 Cosplay Detection

Script mempunyai file konfigurasi khusus:

```text
cosplay.txt
```

Setiap nama yang ditulis di dalam file tersebut dapat digunakan sebagai keyword cosplay.

Jika filename cocok dengan salah satu nama cosplay, file langsung diarahkan ke:

```text
Real/Cosplay/
```

Cosplay diperlakukan sebagai **hard bypass**, sehingga filename tidak diubah oleh rename engine.

Contoh:

```text
Raiden OL Video - Meenfox.mp4
→ Real/Cosplay/Raiden OL Video - Meenfox.mp4
```

Pencocokan menggunakan batas kata agar nama yang hanya menjadi bagian dari kata lain tidak mudah terkena false positive.

---

## 📦 Non-NekoPoi Routing

Setelah hard bypass diproses, file yang tidak memiliki code atau resolution yang dikenali dan juga tidak memenuhi indikator NekoPoi akan diarahkan ke:

```text
Lainnya/
```

Tujuannya agar file random / non-target tidak ikut masuk ke koleksi `Real/`.

---

# 📁 Auto Folder Routing

Folder yang digunakan script:

```text
Real/
Real/Cosplay/
English/
Lainnya/
Lainnya/WhatsApp Video/
Lainnya/Fun Fact/
Lainnya/Cosplay/
Lainnya/TikTok/
Lainnya/Douyin/
Lainnya/Vtuber/
Lainnya/Tutorial/
Lainnya/MMD/
Lainnya/Anime/
Lainnya/Komik/
_DUPLICATE/
_DUPLICATE/Large/
Log/
Log/Debug/
Log/Stable/
```

Routing utama:

| Kondisi | Tujuan |
|---|---|
| File dengan code valid | `Real/` |
| File cosplay | `Real/Cosplay/` |
| English subtitle | `English/` |
| Hashtag umum / tidak dikenal | `Lainnya/` |
| Hashtag khusus | Subfolder kategori di dalam `Lainnya/` (termasuk `Lainnya/Game/<Nama Game>/`) |
| `#funfact` + kategori yang didukung | `Lainnya/Fun Fact/<kategori>/` (game: `Game/<Nama Game>/`) |
| WhatsApp Video | `Lainnya/WhatsApp Video/` |
| Emoji / symbol | `Lainnya/` |
| Social downloader | `Lainnya/` |
| Non-NekoPoi tanpa config/code | `Lainnya/` |
| Duplicate | `_DUPLICATE/` |
| Duplicate berukuran besar (≥ 150 MiB) | `_DUPLICATE/Large/` |

Folder yang belum ada akan dibuat otomatis oleh script, termasuk folder log. Folder kategori hashtag seperti `Tutorial`, `MMD`, `Anime`, dan `Komik` dibuat ketika ada file yang cocok.

---

# 🧠 Duplicate Detection

Script melakukan pengecekan duplicate berdasarkan title yang telah diproses.

Registry judul disimpan pada:

```text
judul.txt
```

Perbandingan dilakukan secara case-insensitive.

Jika title sudah pernah ditemukan dalam sesi pemrosesan, file berikutnya dapat diarahkan ke:

```text
_DUPLICATE/
```

---

## 📦 Large Duplicate

Duplicate dengan ukuran file besar dipisahkan lagi ke:

```text
_DUPLICATE/Large/
```

Ambang batas saat ini ditetapkan langsung di script:

```python
LARGE_DUP_SIZE = 150 * 1024 * 1024  # 150 MiB
```

File duplicate dengan ukuran **150 MiB atau lebih** masuk ke `Large/`; sisanya masuk ke folder `_DUPLICATE/` biasa.

---

# 📝 Title Registry — `judul.txt`

`judul.txt` berfungsi sebagai registry judul.

Kegunaannya meliputi:

- menyimpan title yang sudah diproses
- membantu pengecekan duplicate antar sesi
- perbandingan case-insensitive
- menjaga daftar title tetap persisten
- menghindari pemrosesan ulang title yang sama

---

# 🛠️ Configuration Files

### `author.txt`

Daftar studio / author yang dikenal script.

### `keyword.txt`

Daftar keyword yang perlu dipertahankan saat proses cleaning.

### `cosplay.txt`

Daftar nama / keyword cosplay untuk routing ke `Real/Cosplay/`.

### `judul.txt`

Registry title yang telah diproses.

---

# 🔄 DRY RUN & Log

Script utama dan script preview menggunakan nilai `DRY_RUN` yang berbeda:

| Script | Nilai default | Perilaku |
|---|---:|---|
| `debug.py` (Main / Stable) | `False` | Rename dan memindahkan file sungguhan. |
| `debug2.py` (Debug Only) | `True` | Simulasi; tidak mengubah file atau registry. |

**PENTING:** `debug.py` sekarang menggunakan `DRY_RUN = False` secara default. Artinya, menjalankannya langsung akan melakukan rename/move sungguhan. Gunakan opsi **Debug Only (`debug2.py`)** terlebih dahulu untuk memeriksa hasil, atau ubah `DRY_RUN = True` pada script utama sebelum pengujian.

### 🐛 DRY RUN — Debug Log

Saat `DRY_RUN = True`, script **tidak melakukan perubahan file sebenarnya**. Hasil proses dicatat ke folder:

```text
Log/Debug/
```

Contoh struktur:

```text
Log/
└── Debug/
    └── <timestamp>.txt
```

Mode ini cocok untuk mengecek hasil rename, routing, duplicate detection, dan masalah parsing sebelum menjalankan perubahan sebenarnya.

### ✅ Stable Mode — Stable Log

Saat:

```python
DRY_RUN = False
```

script menjalankan rename/move sebenarnya dan log sesi disimpan ke:

```text
Log/Stable/
```

Contoh:

```text
Log/
└── Stable/
    └── <timestamp>.txt
```

Setiap sesi mendapatkan nama log berdasarkan timestamp sehingga log dari eksekusi sebelumnya tidak tertimpa.

Log juga mencatat ringkasan hasil sesi, termasuk jumlah rename, file yang sudah rapi, title kosong, author baru, file `Real`, `Lainnya`, duplicate, file yang tetap, English, Cosplay, hashtag khusus, dan WhatsApp Video.

---

# 🛡️ Safe Move & Collision Handling

Pemindahan file menggunakan mekanisme safe move untuk menangani kondisi ketika nama tujuan sudah ada.

Tujuannya agar proses tidak sembarangan menimpa file yang sudah ada.

Script juga tidak mengubah isi video. Operasinya berfokus pada:

- membaca filename
- rename
- memindahkan file
- mencatat registry
- mencatat log sesi

---

# 📂 Struktur Repository

File utama repository:

```text
nekopoi-renamer/
├── debug.py              # Main / Stable script (DRY_RUN = False)
├── debug2.py             # Debug Only / Preview (DRY_RUN = True)
├── cleaner.py            # Legacy cleaner (deprecated)
├── cleaner.bat           # Windows launcher and menu
├── debug.ps1             # Legacy PowerShell script (deprecated)
├── author.txt
├── keyword.txt
├── cosplay.txt
├── judul.txt
└── README.md
```

`debug.py` adalah script utama (Stable), sedangkan `debug2.py` adalah script preview (Debug Only). `cleaner.py` dan `debug.ps1` merupakan versi lama yang sudah deprecated.

Log runtime dibuat otomatis di folder kerja saat script dijalankan:

```text
Log/
├── Debug/     # DRY_RUN = True
└── Stable/    # DRY_RUN = False
```

---

# 🚀 Cara Penggunaan

1. Letakkan script dan file konfigurasi pada folder kerja yang sesuai.
2. Isi `author.txt`, `keyword.txt`, dan `cosplay.txt` bila diperlukan.
3. Pastikan video yang ingin diproses berada pada folder kerja script.
4. Jalankan `cleaner.bat`, lalu pilih **2 — Python (Debug Only Script)** untuk melihat simulasi terlebih dahulu. `debug2.py` menggunakan `DRY_RUN = True`; hasil log masuk ke `Log/Debug/`.
5. Jika hasil sudah sesuai, kembali ke menu dan pilih **1 — Python (Main Script)** untuk menjalankan proses sebenarnya. `debug.py` menggunakan `DRY_RUN = False` secara default, sehingga rename dan pemindahan file akan langsung dilakukan. Log masuk ke `Log/Stable/`.

Menu launcher lainnya:

| Pilihan | Fungsi |
|---|---|
| `1` | Menjalankan Main / Stable (`debug.py`). |
| `2` | Menjalankan Debug Only / Preview (`debug2.py`). |
| `3` | Menjalankan `cleaner.py` (deprecated). |
| `4` | Menjalankan `debug.ps1` (deprecated). |
| `5` | Keluar. |
| `6` | Memeriksa / memasang Python jika belum tersedia. |

`cleaner.bat` juga memeriksa dan memasang dependency `colorama` jika belum tersedia.

---

# 🎯 Contoh

### NekoPoi / JAV

```text
[NekoPoi]_SSNI123_U_1080p.mp4
```

Dapat diproses menjadi format seperti:

```text
SSNI-123 - 1080P.mp4
```

Hasil akhirnya kemudian diarahkan sesuai rule routing script.

---

### NTR

```text
NTR - Some Title 720p.mp4
```

Menjadi title dengan prefix NTR yang tetap dipertahankan dan resolution di bagian akhir.

---

### Cosplay

```text
Raiden OL Video - Meenfox.mp4
```

Jika `Meenfox` terdaftar di `cosplay.txt`:

```text
Real/
└── Cosplay/
    └── Raiden OL Video - Meenfox.mp4
```

Tidak dilakukan rename normal.

---

### Hashtag khusus

```text
Video #tiktok #hot.mp4
```

Hasil:

```text
Lainnya/
└── TikTok/
    └── Hot/
        └── Video #tiktok #hot.mp4
```

Jika disertai `#funfact`, Fun Fact menjadi folder induk:

```text
Video #funfact #vtuber #hot.mp4
```

Hasil:

```text
Lainnya/
└── Fun Fact/
    └── Vtuber/
        └── Hot/
            └── Video #funfact #vtuber #hot.mp4
```

### Game

```text
Video #wuwa.mp4
```

Hasil:

```text
Lainnya/
└── Game/
    └── Wuthering Waves/
        └── Video #wuwa.mp4
```

### WhatsApp Video

```text
WhatsApp Video 2026-05-02 at 20.15.08.mp4
```

Hasil:

```text
Lainnya/
└── WhatsApp Video/
    └── WhatsApp Video 2026-05-02 at 20.15.08.mp4
```

---

### English Subtitle

```text
Some Title ENG SUB 1080p.mp4
```

Jika memenuhi rule English subtitle:

```text
English/
└── Some Title ENG SUB 1080p.mp4
```

---

### Duplicate

Jika title sudah terdeteksi sebagai duplicate:

```text
_DUPLICATE/
└── <filename>
```

Jika ukurannya melewati threshold large duplicate:

```text
_DUPLICATE/
└── Large/
    └── <filename>
```

---

### Log

Saat simulasi:

```text
DRY_RUN = True
→ Log/Debug/<timestamp>.txt
```

Saat eksekusi sebenarnya:

```text
DRY_RUN = False
→ Log/Stable/<timestamp>.txt
```

---

# ⚡ Cocok Untuk

- Koleksi JAV
- Arsip NekoPoi
- Koleksi video besar
- Folder dengan ribuan file
- Storage jangka panjang
- Persiapan media server / library pribadi
- Koleksi yang membutuhkan naming dan folder routing konsisten

---

# ⚠️ Catatan Penting

Script ini bekerja berdasarkan pola filename. Tidak ada parser isi video untuk menentukan isi sebenarnya.

- Menu **Debug Only** menjalankan `debug2.py` dengan `DRY_RUN = True` secara default.
- Menu **Main Script** menjalankan `debug.py` dengan `DRY_RUN = False` secara default. Opsi ini langsung melakukan perubahan file.
- `cleaner.py` dan `debug.ps1` sudah berstatus deprecated dan tidak direkomendasikan untuk penggunaan normal.

Karena itu:

- false positive tetap mungkin terjadi
- filename yang sangat tidak standar mungkin tidak dikenali
- daftar code sengaja menggunakan whitelist agar angka biasa tidak mudah dianggap sebagai code
- keyword pada `author.txt`, `keyword.txt`, dan `cosplay.txt` memengaruhi hasil
- gunakan `DRY_RUN = True` sebelum menjalankan batch processing pada koleksi besar

---

# 🧘 Philosophy

```text
Minimal manual work.
Less chaos in filenames.
Deterministic organization.
Archive-friendly collection management.
```

---

## 📜 License / Usage

Gunakan dan modifikasi script sesuai kebutuhan pribadi. Pastikan penggunaan script dan koleksi yang diproses tetap sesuai dengan hukum serta ketentuan layanan yang berlaku di wilayah masing-masing.


## Universal artifact metadata

This repository uses `org.thekingtermux.artifact-metadata` schema v1. The canonical fields are
Author, Owner, Title, Subject, Created, Modified, Keywords, Copyright, Archive ID,
Signature Status, and Trust Status.

Generate adjacent source-file sidecars and the package-level manifest with:

```bash
python scripts/generate_source_metadata.py --root .
python scripts/generate_artifact_metadata.py --file README.md --title "nekopoi-renamer" --subject "First-party source repository metadata" --signature-status unsigned --trust-status not_applicable --output artifact-metadata.json
```

Unsigned source is explicitly marked `unsigned` / `not_applicable`; metadata does not claim
that an artifact has a valid signature or trusted publisher. The GitHub Actions workflow
generates and validates the metadata bundle on pushes and pull requests.
