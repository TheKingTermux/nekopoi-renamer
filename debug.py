from colorama import init
from datetime import datetime
import os
import re
import shutil

init(autoreset=True)

# ==============================
# CONFIG
# ==============================

# Sesuaikan ekstensi video yang mau diproses, bisa ditambahin atau dikurangin sesuai kebutuhan. Pastikan semua ekstensi dalam bentuk lowercase untuk memudahkan pengecekan.
VIDEO_EXT = [".mp4", ".mkv", ".mov", ".webm"]
BASE_DIR = os.getcwd()
AUTHOR_FILE = "author.txt"
KEYWORD_FILE = "keyword.txt"
COSPLAY_FILE = "cosplay.txt"
TITLE_REGISTRY = "judul.txt"

# ANSI color codes untuk output yang lebih menarik dan mudah dibaca di terminal, terutama untuk membedakan antara berbagai jenis pesan seperti error, warning, info, dll. Ini akan membantu meningkatkan pengalaman pengguna saat menjalankan script ini di terminal, dengan memberikan visual cues yang jelas untuk setiap jenis pesan yang muncul.
class C:
    # Palet khusus HASHTAG: setiap kategori (termasuk kombinasi) punya warna sendiri.
    TAG_HOT = "\033[38;5;196m"          # merah terang
    TAG_COSPLAY = "\033[38;5;201m"      # pink-magenta
    TAG_TIKTOK = "\033[38;5;45m"       # turquoise
    TAG_DOUYIN = "\033[38;5;208m"       # oranye
    TAG_MEME = "\033[38;5;226m"         # kuning
    TAG_FUNFACT = "\033[38;5;46m"       # hijau terang
    TAG_TIKTOK_HOT = "\033[38;5;33m"    # biru tua untuk kombinasi
    TAG_DOUYIN_HOT = "\033[38;5;214m"   # kuning-oranye untuk kombinasi
    TAG_VTUBER = "\033[38;5;165m"       # ungu untuk VTuber
    TAG_VTUBER_HOT = "\033[38;5;177m"   # ungu muda untuk VTuber + Hot
    TAG_TUTORIAL = "\033[38;5;123m"     # biru muda untuk Tutorial
    TAG_MMD = "\033[38;5;141m"          # lavender untuk MMD
    TAG_ANIME = "\033[38;5;207m"        # pink muda khusus kategori Anime
    TAG_KOMIK = "\033[38;5;180m"        # peach khusus kategori Komik
    TAG_GAME = "\033[38;5;112m"         # hijau limau khusus kategori Game
    TAG_RULE34 = "\033[38;5;203m"      # merah muda-merah untuk Rule 34
    TAG_LIVEACTION = "\033[38;5;75m"   # biru terang untuk Live Action

    # Palet khusus FILTER NON-HASHTAG: sengaja berbeda dari warna TAG_* di atas.
    FILTER_HASHTAG = "\033[38;5;244m"   # hashtag umum
    FILTER_EMOJI = "\033[38;5;255m"     # emoji
    FILTER_DOWNLOADER = "\033[38;5;129m"# downloader
    FILTER_ENGLISH = "\033[38;5;81m"    # subtitle Inggris
    FILTER_COSPLAY = "\033[38;5;175m"   # deteksi cosplay dari cosplay.txt
    FILTER_NON_NEKOPOI = "\033[38;5;160m"# non-Nekopoi
    FILTER_TITLE_NULL = "\033[38;5;166m"# judul kosong
    FILTER_RENAMED = "\033[38;5;75m"    # rename
    FILTER_LARGE_DUP = "\033[38;5;99m"   # duplikat besar
    FILTER_DUPLICATE = "\033[38;5;220m" # duplikat biasa
    FILTER_MOVED = "\033[38;5;118m"     # dipindah ke Real
    FILTER_AUTHOR = "\033[38;5;112m"    # author baru
    FILTER_WHATSAPP = "\033[38;5;87m"   # WhatsApp Video

    # Warna terang yang sebelumnya sudah digunakan skrip.
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    RESET = "\033[0m"
    
# Ubah ke True kalau mau test tanpa rename/move, Ubah ke False kalau mau langsung rename/move
DRY_RUN = False

# Daftar keyword NTR yang akan dideteksi di filename, termasuk variasi dan sinonimnya, supaya bisa langsung ditangkap sebagai indikasi NTR dan ditambahkan prefix "NTR" di title. Ini akan membantu memastikan kalau ada file dengan tema NTR, bisa langsung dikenali dan diproses dengan benar.
NTR_KEYWORDS = [
    "ntr", "netorare", "netori", "netorase", "cheating", "cuckold", "cuck", "affair", "cuckolded", "cucked", "cuckolding", "cuckoldry", "adultery", "infidelity", "betrayal", "unfaithful", "side piece", "stolen wife", "wife sharing", "partner sharing", "stolen", "sharing", "shared", "nettori", "nettorare", "nettorase", "istri orang", "suami orang", "pasangan orang", "selingkuh", "selingkuhan", "perselingkuhan", "tidak setia", "pihak ketiga", "istri dicuri", "berbagi istri", "berbagi pasangan", "berselingkuh"
]

# Daftar gelar kehormatan Jepang yang sering muncul di filename, supaya bisa dikenali dan diproses dengan benar, terutama kalau ada nama karakter yang disertai dengan gelar kehormatan ini, kita bisa langsung tangkap dan pisahkan dengan benar di title. Ini akan membantu memastikan nama karakter yang muncul di title bisa lebih lengkap dan akurat, terutama kalau ada kasus-kasus di mana gelar kehormatan ini jadi bagian penting dari identitas karakter tersebut.
japanese_honorific_title = [
    "chan", "san", "kun", "sama", "sensei", "senpai"
    ]

# Fungsi untuk memindahkan file dengan aman, memastikan kalau ada file dengan nama yang sama di tujuan, file yang dipindahkan gak akan menimpa file yang sudah ada, tapi akan diberi suffix angka untuk membedakan. Ini akan membantu mencegah kehilangan data akibat penimpaan file, terutama kalau ada kasus duplikat yang gak terdeteksi sebelumnya.
def safe_move(src, dst):
    if os.path.exists(dst):
        base, ext = os.path.splitext(dst)
        counter = 1
        while os.path.exists(f"{base}_{counter}{ext}"):
            counter += 1
        dst = f"{base}_{counter}{ext}"
    shutil.move(src, dst)
    
# Setup folder untuk log, dengan struktur yang rapi untuk memisahkan antara log untuk file yang berhasil diproses (Stable) dan log untuk file yang mengalami masalah atau yang perlu diperiksa lebih lanjut (Debug). Ini akan membantu memudahkan proses review dan troubleshooting setelah script dijalankan, dengan memberikan tempat yang terorganisir untuk menyimpan semua catatan terkait proses rename/move file.
LOG_ROOT = "Log"
STABLE_LOG_DIR = os.path.join(LOG_ROOT, "Stable")
DEBUG_LOG_DIR = os.path.join(LOG_ROOT, "Debug")

os.makedirs(STABLE_LOG_DIR, exist_ok=True)
os.makedirs(DEBUG_LOG_DIR, exist_ok=True)

# Fungsi untuk mendapatkan nama file log yang unik berdasarkan timestamp saat script dijalankan, dan menempatkannya di folder yang sesuai berdasarkan apakah ini dry run atau bukan. Ini akan membantu memastikan setiap kali script dijalankan, log yang dihasilkan akan disimpan dengan nama yang unik dan terorganisir dengan baik, sehingga memudahkan proses review dan troubleshooting setelahnya.
def get_log_file():
    now = datetime.now().strftime("%d-%m-%Y %H-%M-%S")

    if DRY_RUN:
        log_dir = DEBUG_LOG_DIR
    else:
        log_dir = STABLE_LOG_DIR

    return os.path.join(log_dir, f"{now}.txt")

# Fungsi untuk menulis log ke file log yang sudah disiapkan, dengan format timestamp di awal setiap pesan, supaya bisa memberikan catatan yang jelas dan terstruktur tentang apa saja yang terjadi selama proses rename/move file, terutama untuk keperluan review dan troubleshooting setelahnya.
LOG_FILE = get_log_file()

def write_log(msg):
    global LOG_FILE

    if LOG_FILE is None:
        LOG_FILE = get_log_file()
        
    timestamp = datetime.now().strftime("[%H:%M:%S]")

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{timestamp} {msg}\n")
        
write_log("=" * 60)
write_log("START SESSION")
write_log(f"MODE: {'DEBUG' if DRY_RUN else 'STABLE'}")
write_log("=" * 60)

# Fungsi untuk mendapatkan semua emoji
def contains_emoji(text):
    # Pemeriksaan dilakukan berdasarkan kode Unicode, bukan regex rentang karakter.
    # Ini menghindari peringatan CodeQL tentang rentang regex yang dianggap terlalu luas.
    emoji_ranges = [
        (0x1F600, 0x1F64F),  # Emoticon
        (0x1F300, 0x1F5FF),  # Miscellaneous Symbols & Pictographs
        (0x1F680, 0x1F6FF),  # Transport & Map
        (0x1F700, 0x1F77F),  # Alchemical Symbols
        (0x1F780, 0x1F7FF),  # Geometric Shapes Extended
        (0x1F800, 0x1F8FF),  # Supplemental Arrows-C
        (0x1F900, 0x1F9FF),  # Supplemental Symbols & Pictographs
        (0x1FA00, 0x1FA6F),  # Symbols & Pictographs Extended-A
        (0x1FA70, 0x1FAFF),  # Symbols & Pictographs Extended-A
        (0x2700, 0x27BF),    # Dingbats
        (0x2600, 0x26FF),    # Miscellaneous Symbols
        (0x2300, 0x23FF),    # Miscellaneous Technical
        (0x2B00, 0x2BFF),    # Supplemental Symbols and Arrows
        (0x1F100, 0x1F1FF),  # Enclosed Alphanumeric Supplement
        (0x1F200, 0x1F2FF),  # Enclosed Ideographic Supplement
        (0x1F000, 0x1F0FF),  # Mahjong / Playing Cards
        (0x1F1E6, 0x1F1FF),  # Regional Indicator Symbols (bendera)
    ]
    # Simbol tunggal tambahan yang sebelumnya ikut dikenali oleh regex.
    emoji_codepoints = {
        0x200D,  # Zero Width Joiner
        0xFE0F,  # Variation Selector-16
        0x20E3,  # Combining Enclosing Keycap
        0x00A9, 0x00AE, 0x2122,  # ©, ®, ™
        0x2764, 0x2665, 0x2661, 0x2605, 0x2606,  # hati dan bintang
    }

    # True jika setidaknya satu karakter berada dalam salah satu rentang/simbol di atas.
    return any(
        ord(char) in emoji_codepoints
        or any(start <= ord(char) <= end for start, end in emoji_ranges)
        for char in text
    )

# ==============================
# LOAD FILES
# ==============================

# Load author list dan buat map untuk case-sensitive matching, supaya bisa deteksi nama studio dengan lebih akurat berdasarkan daftar di author.txt, tapi tetap mempertahankan case aslinya untuk ditampilkan di title. Juga termasuk handling untuk memastikan kalau ada nama studio baru yang valid ditemukan di filename, bisa langsung di-auto-add ke author.txt tanpa harus restart script.
author_list = []
author_map = {}

# Load author list dari author.txt, simpan dalam bentuk lowercase di author_list untuk matching yang case-insensitive, dan simpan mapping ke case asli di author_map supaya bisa ditampilkan dengan benar di title nanti. Ini akan membantu memastikan nama studio yang terdeteksi dari filename bisa dicocokkan dengan daftar di author.txt dengan lebih akurat, tanpa khawatir soal perbedaan kapitalisasi.
if os.path.exists(AUTHOR_FILE):
    with open(AUTHOR_FILE, "r", encoding="utf-8") as f:
        for line in f:
            clean = line.strip()
            if clean:
                author_list.append(clean.lower())
                author_map[clean.lower()] = clean

# Load keyword list untuk enforce keywords, supaya bisa memastikan keyword tertentu selalu dalam format yang konsisten di title, misal "Live2D" selalu jadi "LIVE2D", "NTR" selalu jadi "NTR", dll, tanpa mempedulikan bagaimana aslinya di filename. Ini akan membantu menjaga konsistensi penamaan di seluruh koleksi.
keyword_list = []
if os.path.exists(KEYWORD_FILE):
    with open(KEYWORD_FILE, "r", encoding="utf-8") as f:
        keyword_list = [line.strip() for line in f if line.strip()]

# Load existing titles dari judul.txt untuk deteksi duplikat, simpan dalam bentuk lowercase di seen_titles_lower untuk matching yang case-insensitive, dan simpan juga dalam bentuk aslinya di existing_titles untuk nanti disimpan kembali ke judul.txt dengan format yang rapi. Ini akan membantu memastikan kalau ada title baru yang sudah pernah muncul sebelumnya, bisa langsung dideteksi sebagai duplikat tanpa khawatir soal perbedaan kapitalisasi atau format penulisan.
seen_titles_lower = set()
existing_titles = []

if os.path.exists(TITLE_REGISTRY):
    with open(TITLE_REGISTRY, "r", encoding="utf-8") as f:
        for line in f:
            clean_line = line.strip()
            if clean_line:
                existing_titles.append(clean_line)
                seen_titles_lower.add(clean_line.lower())

# Load cosplay list untuk deteksi koleksi Adult Cosplay
cosplay_names = set()

if os.path.exists(COSPLAY_FILE):
    with open(COSPLAY_FILE, "r", encoding="utf-8") as f:
        cosplay_names = {
            line.strip().lower()
            for line in f
            if line.strip() and not line.strip().startswith("#")
        }


# ==============================
# STATS
# ==============================

renamed_count = 0
skip_clean_count = 0
title_null_count = 0
real_count = 0
lainnya_count = 0
duplicate_move_count = 0
tetap_count = 0
author_count = 0
english_count = 0
cosplay_count = 0
special_tag_count = 0
whatsapp_video_count = 0
rule34_count = 0

# ==============================
# CLEANING FUNCTIONS
# ==============================

# Fungsi untuk membersihkan simbol-simbol yang tidak diinginkan dari nama file, seperti tanda kurung, underscore, titik, dan mengganti multiple spasi dengan single space. Juga termasuk handling khusus untuk tanda hubung yang sering muncul di filename, supaya gak jadi noise di title. Fungsi ini akan memastikan nama yang dihasilkan lebih bersih dan rapi sebelum diproses lebih lanjut.
def clean_symbols(name):
    name = re.sub(r'[\[\]{}()]', ' ', name)
    name = re.sub(r'[_]+', ' ', name)
    name = re.sub(r'\s{2,}', ' ', name)
    name = re.sub(r'\s*\.\s*', ' ', name)
    name = re.sub(r'-{3,}.*$', '', name)
    return name.strip(" -").strip()

# Fungsi untuk menghapus domain, URL, dan variasi "nekopoi" dari nama file, supaya gak muncul di title. Ini termasuk deteksi berbagai macam TLD yang umum dipakai di situs-situs semacam ini, serta handling khusus untuk variasi "nekopoi" yang sering muncul dengan spasi atau simbol di antaranya.
def remove_domains(name):
    name = re.sub(r'https?://\S+', '', name, flags=re.I)
    name = re.sub(r'www\.\S+', '', name, flags=re.I)
    name = re.sub(r'(?i)nekopoi[-_]?care', '', name)
    name = re.sub(r'(?i)\bcare\b', '', name)
    name = re.sub(r'\b[a-z0-9-]+\.(care|fun|tv|id|io|xyz|site|club|live|win|net|org|cc|me|pw|biz|info|asia|us|uk|pro|lol|trade|host|band|top|cam|red|pink|sexy|ninja|download|stream|watch|video|porn|sex|adult|cyou)\b', '', name, flags=re.I)
    return name

# Fungsi untuk mengekstrak resolusi dengan berbagai variasi format yang mungkin muncul di filename, dan memastikan hasilnya selalu dalam format standar (misal "1080P" atau "720P") kalau terdeteksi, atau "" kalau tidak terdeteksi.
def extract_resolution(name):
    m = re.search(r'(360|480|720|1080|1440|2160)p?\b', name, re.I)
    return m.group(0).upper() if m else ""

# Fungsi untuk mengekstrak status uncensored, dengan berbagai variasi keyword yang mungkin muncul di filename, dan memastikan hasilnya selalu "UNCENSORED" kalau terdeteksi, atau "" kalau tidak terdeteksi.
def extract_uncen(name):
    if re.search(r'\b(U|UC|UNCEN|UNCENSORED)\b', name, re.I):
        return "UNCENSORED"
    return ""

# Fungsi untuk mengekstrak kode dengan berbagai pola, termasuk deteksi aman untuk menghindari ketuker antara prefix dan number, serta handling khusus untuk FC2 yang punya format unik. Fungsi ini juga sudah termasuk safety fix untuk kasus kebalik prefix-number, dan memastikan hasilnya selalu dalam format PREFIX-NUMBER, serta menghapus kode dari nama utama supaya gak muncul lagi di title.
def extract_code(name):
    name = re.sub(r'#\s*[A-Z0-9]+', '', name)
    name = re.sub(r'#', '', name)
    patterns = [
        r'(?i)FC2[-_\s]*PPV[-_\s]*(\d{3,9})',
        r'(?i)FC2[-_\s]*(\d{3,9})',
        r'(?i)(KBJ)[-_\s]?(\d{6,12})',
        r'(?i)(CN)[-_\s]?(\d{6,12})',
        r'(?i)(CUS)[-_\s]?(\d{3,4})(-\d+)?',
        r'(?i)(MD)[-_\s]?(\d{3,6})(-\d+)?',
        r'(?i)\b(SSNI|SSIS|DLDSS|MIAA|MIDV|IPX|STARS|CAWD|HMN|FSDSS|JUQ|FOCS|RCTD|REAL|KBJ|HEYZO|SIRO|1PON|CARIB|FPRE|JDKR|MDWP|PMA|MIAB|MIDA|MIMK|SNOS|START|MUDR|ABF|ABP|ADN|ATID|BF|BLK|EBOD|EBWH|GANA|GOPJ|JUR|MEYD|NIMA|NSFS|PRED|S-Cute|SUPA|TEK|WANZ|XVSR|546EROFV|JD|MT|420STH|COSH|420HHL|BOBB|DVRT|EYAN|29ID|BOINBB|LY|OS|XSJYH|420HPT|TTP|476MLA|758REFUCK|413INSTV|326FCT|348NTR)[-_\s]*(\d{3,12})(?:[-_\s]*(U|UC|UNCEN|LEAK|MR))?(\b|$)',
        r'(?i)\b([A-Z0-9]{3,5})[-_\s]*(\d{3,12})(?:[-_\s]*(U|UC|UNCEN|LEAK|MR))?(\b|$)',
        r'(?i)\b([A-Z]{3,5})[-_\s]*(\d{3,6})(?:[-_\s]*\d)?(?:[-_\s]*(U|UC|UNCEN|LEAK|MR))?(\b|$)'
    ]

    # Coba semua pattern satu per satu, kalau match, langsung proses untuk memastikan formatnya benar, dan return hasilnya. Kalau gak ada yang match, return "".
    for pat in patterns:
        match = re.search(pat, name)
        if match:
            # kalau pattern punya prefix + number
            if match.lastindex and match.lastindex >= 2:
                g1 = match.group(1)
                g2 = match.group(2)

                prefix = ""
                number = ""

                # DETEKSI AMAN (anti ketuker)
                if g1 and g2:
                    if re.match(r'^[A-Z0-9]+$', g1) and g2.isdigit():
                        prefix, number = g1.upper(), g2
                    elif re.match(r'^[A-Z0-9]+$', g2) and g1.isdigit():
                        prefix, number = g2.upper(), g1
                    else:
                        # skip kalau ambigu atau gak jelas mana prefix dan mana number, untuk menghindari kesalahan deteksi yang bisa bikin kode jadi kacau. Ini akan membantu memastikan kode yang dihasilkan tetap akurat dan konsisten, terutama kalau ada kasus-kasus yang agak rumit atau gak standar di filename.
                        continue

                suffix = match.group(3) if match.lastindex >= 3 else None

                # Format kode dengan benar, pastikan prefix di depan dan number di belakang, dan tambahkan suffix kalau ada. Ini akan membantu memastikan kode yang dihasilkan selalu dalam format yang konsisten, dan menghindari kasus-kasus ketuker antara prefix dan number yang sering terjadi di filename.
                code = f"{prefix}-{number}"
                if suffix:
                    code += f"-{suffix.upper()}"

                # SAFETY FIX (anti kebalik 2.0)
                m_fix = re.match(r'^(\d+)-([A-Z0-9]+)$', code)
                if m_fix:
                    code = f"{m_fix.group(2)}-{m_fix.group(1)}"

                return code

            # kalau pattern cuma punya satu group, anggap itu sebagai raw code yang perlu dibersihkan dulu sebelum diproses lebih lanjut, untuk memastikan formatnya benar. Ini akan membantu menangkap kode-kode yang mungkin muncul dalam format yang agak kacau di filename, tapi sebenarnya bisa dibersihkan dan diformat dengan benar untuk dijadikan kode yang valid.
            raw = match.group(0)
            raw = raw.upper()
            raw = re.sub(r'\s+', '', raw)
            raw = raw.replace('_', '-')

            # ===== FC2 HANDLING =====
            fc2_ppv = re.search(r'FC2[-_\s]*PPV[-_\s]*(\d+)', raw, re.I)
            fc2_plain = re.search(r'FC2[-_\s]*(\d+)', raw, re.I)

            if fc2_ppv:
                return f"FC2-PPV-{fc2_ppv.group(1)}"
            if fc2_plain:
                return f"FC2-PPV-{fc2_plain.group(1)}"

            # ===== NORMAL PREFIX-NUMBER FIX =====
            m = re.match(r'^([A-Z]+)(\d+)$', raw)
            if m:
                return f"{m.group(1)}-{m.group(2)}"

            # kalau sudah ada dash
            raw = re.sub(r'-+', '-', raw).strip('-')
            return raw

    return ""

# Fungsi untuk mengekstrak nama studio dengan prioritas dari author.txt dulu, baru dari pola "by XXX" di filename. Juga termasuk auto-add ke author.txt kalau nemu studio baru yang valid.
def extract_studio(name):
    global author_count
    # Prioritas 1: dari author list
    for author_lower in author_list:
        patterns = [
            # di awal atau setelah simbol/sapasi, dengan spasi/dash/underscore setelahnya (untuk menghindari ketuker dengan kata lain yang mengandung nama studio sebagai substring)
            rf'^(?:\[.*?\]\s*)?{re.escape(author_lower)}(?:\s|-|_)',

            # di akhir atau sebelum simbol/spasi, dengan spasi/dash/underscore sebelumnya (untuk menghindari ketuker dengan kata lain yang mengandung nama studio sebagai substring)
            rf'[\[\(]{re.escape(author_lower)}[\]\)]',
        ]
        for pat in patterns:
            if re.search(pat, name, re.I):
                return author_map[author_lower]
        
    # Prioritas 2: by XXX
    by_match = re.findall(
        r'(?i)\bby\s+([A-Za-z0-9][A-Za-z0-9\s&\'\-\.\(\)]+?)(?=\s+(?:\d{3,4}p?|U|UC|UNCEN|UNCENSORED|2D|3D|LIVE2D)\b|[\[\]\(\)]|$)',
        name
    )
    
    # Kalau ketemu pola "by XXX", lakukan cleanup dan validasi tambahan untuk memastikan ini benar-benar nama studio yang layak, bukan kata umum atau noise. Kalau valid, cek juga apakah sudah ada di author.txt, kalau belum, langsung auto-add ke author.txt supaya nanti bisa dikenali sebagai studio yang valid di file-file berikutnya tanpa harus restart script.
    if by_match:
        # Ambil yang terakhir kalau ada multiple "by XXX", karena biasanya yang terakhir itu yang paling relevan sebagai nama studio, sementara yang sebelumnya bisa jadi noise atau bagian dari title. Ini akan membantu memastikan nama studio yang diambil memang yang paling mungkin benar, terutama kalau ada kasus-kasus di mana ada beberapa "by XXX" di filename.
        by_studio = by_match[-1].strip()

        # cleanup
        by_studio = re.sub(r'[\s_]+$', '', by_studio)
        by_studio = re.sub(r'\s{2,}', ' ', by_studio)
        by_studio = by_studio.strip(" -_()")

        # filter
        BAD_WORDS = ["the", "my", "your", "this", "that", "with", "from", "video", "uncensored", "episode"]

        # Validasi tambahan untuk memastikan ini benar-benar nama studio yang layak, bukan kata umum atau noise
        if (
            len(by_studio) >= 2 and
            not any(re.search(rf'\b{re.escape(b)}\b', by_studio, re.I) for b in BAD_WORDS) and
            not by_studio.lower().startswith(("http", "www", "by ")) and
            not re.search(r'\d{3,4}p', by_studio, re.I)
        ):
            by_studio_lower = by_studio.lower()

            # Auto-add ke author.txt kalau belum ada di list, supaya nanti bisa dikenali sebagai studio yang valid di file-file berikutnya tanpa harus restart script. Ini akan membantu memperkaya database author.txt secara otomatis berdasarkan temuan di filename, tanpa harus repot-repot edit manual setiap kali nemu studio baru yang valid.
            if by_studio_lower not in author_list:
                print(f"{C.FILTER_AUTHOR}[AUTO-ADD AUTHOR]{C.RESET} {by_studio} → tidak ada di author.txt")
                write_log(f"[AUTO-ADD AUTHOR] {by_studio} → tidak ada di author.txt")

                if not DRY_RUN:
                    print(f"   ↳ ditambahkan ke author.txt")
                    write_log(f"[AUTO-ADD AUTHOR] {by_studio} → ditambahkan ke author.txt")
                    with open(AUTHOR_FILE, "a", encoding="utf-8") as f:
                        f.write(by_studio + "\n")
                    author_count += 1
                else:
                    print(f"   ↳ (DRY RUN) tidak ditulis ke file")
                    write_log(f"[AUTO-ADD AUTHOR] {by_studio} → (DRY RUN) tidak ditulis ke file")
                # Update list dan map di runtime juga supaya langsung bisa dipakai untuk file berikutnya tanpa harus reload
                author_list.append(by_studio_lower)
                author_map[by_studio_lower] = by_studio

            return by_studio

    return ""

# Fungsi untuk memastikan keyword tertentu selalu dalam format yang konsisten, misal "Live2D" selalu jadi "LIVE2D", "NTR" selalu jadi "NTR", dll, tanpa mempedulikan bagaimana aslinya di filename
def enforce_keywords(name):
    for keyword in keyword_list:
        pattern = re.compile(rf'\b{re.escape(keyword)}\b', re.I)
        name = pattern.sub(keyword, name)
    return name

# Fungsi untuk title case yang lebih pintar, mempertahankan uppercase kalau memang sudah uppercase (misal kode atau akronim), dan tetap kapitalisasi normal untuk kata biasa
def smart_title_case(text):
    def fix_word(w):
        
        # jangan ubah kalau ini adalah gelar kehormatan Jepang yang sering muncul di filename, supaya bisa dikenali dan diproses dengan benar, terutama kalau ada nama karakter yang disertai dengan gelar kehormatan ini, kita bisa langsung tangkap dan pisahkan dengan benar di title. Ini akan membantu memastikan nama karakter yang muncul di title bisa lebih lengkap dan akurat, terutama kalau ada kasus-kasus di mana gelar kehormatan ini jadi bagian penting dari identitas karakter tersebut.
        if re.search(rf'-(?:{"|".join(japanese_honorific_title)})$', w, re.I):
            return w
        
        # pisahkan simbol di depan kata (misal ~shadow)
        m = re.match(r'^([^A-Za-z0-9]*)(.*)$', w)
        if not m:
            return w

        prefix = m.group(1)
        core = m.group(2)

        if not core:
            return w

        if core.isupper():
            return prefix + core
        if any(c.isdigit() for c in core):
            return prefix + core

        return prefix + core.capitalize()

    return " ".join(fix_word(w) for w in text.split())

# Fungsi untuk mengekstrak dimension (Live2D, 2D, 3D) dari nama file, dengan berbagai variasi penulisan yang mungkin muncul, dan memastikan hasilnya selalu dalam format standar (misal "LIVE2D", "2D", "3D") kalau terdeteksi, atau "" kalau tidak terdeteksi.
def extract_dimension(name):
    m = re.search(r'(?i)\b(LIVE2D|L2D|2D|3D)\b', name)
    return m.group(0).upper() if m else ""

# Fungsi untuk memperbaiki suffix Jepang yang sering muncul di filename, seperti "Mast_s" yang seharusnya "Mast's", dan juga handling untuk gelar kehormatan Jepang yang sering muncul di filename, supaya bisa dikenali dan diproses dengan benar, terutama kalau ada nama karakter yang disertai dengan gelar kehormatan ini, kita bisa langsung tangkap dan pisahkan dengan benar di title. Ini akan membantu memastikan nama karakter yang muncul di title bisa lebih lengkap dan akurat, terutama kalau ada kasus-kasus di mana gelar kehormatan ini jadi bagian penting dari identitas karakter tersebut.
def fix_japanese_suffix(name):
    # Fix Mast_s → Mast's
    name = re.sub(r"\b([A-Za-z]+)_s\b", r"\1's", name)

    # Loop honorific
    for suffix in japanese_honorific_title:
        name = re.sub(
            rf'(?i)\b([A-Z][a-z]+)[-]{suffix}\b',
            lambda m: f"{m.group(1)}-{suffix.capitalize()}",
            name
        )

    return name

# Fungsi untuk menghapus alias duplikat yang sering muncul di filename, seperti "リル (ReeL) ReeL" yang seharusnya cukup "リル (ReeL)", atau "ReeL ReeL" yang seharusnya cukup "ReeL". Ini akan membantu memastikan title yang dihasilkan lebih bersih dan rapi, tanpa duplikasi alias yang bisa bikin bingung atau terlihat kacau.
def remove_duplicate_author(studio):
    if not studio:
        return studio

    words = studio.split()
    result = []

    i = 0
    while i < len(words):
        current = words[i]
        next_word = words[i + 1] if i + 1 < len(words) else None

        if next_word and current.lower() == next_word.lower():
            result.append(current)
            i += 2
        else:
            result.append(current)
            i += 1

    return " ".join(result)

# ==============================
# BUILD NAME
# ==============================

def build_name(filename):
    name, ext = os.path.splitext(filename)
    # Simpan original untuk deteksi NTR
    original_name = name

    # Deteksi NTR Dari Original Filename
    has_ntr = any(
        re.search(rf'(?<![a-z0-9]){re.escape(keyword_ntr)}(?=[^a-z0-9]|$)', original_name.lower())
        for keyword_ntr in NTR_KEYWORDS
    )

    # Hapus domain, simbol, variasi "nekopoi" dan "alqanime"
    name = remove_domains(name)
    name = re.sub(r'(?i)ne\s*k\s*o\s*poi', '', name)
    name = re.sub(r'(?i)al\s*q\s*a\s*nime', '', name)
    name = clean_symbols(name)
    
    # Slug detection (kalau dash terlalu banyak → kemungkinan dari URL)
    if name.count("-") >= 3:
        name = name.replace("-", " ")

    # Extract code, studio, resolution, uncensored, dimension dulu supaya bisa dihapus dari name sebelum proses selanjutnya
    code = extract_code(name)
    studio = extract_studio(name)
    studio = remove_duplicate_author(studio)
    reso = extract_resolution(name)
    uncen = extract_uncen(name)
    dim = extract_dimension(name)

    # Hapus kode dari nama utama supaya gak muncul lagi di title, tapi tetap simpan di variable code untuk nanti dijadikan prefix
    if code:
        # Hapus semua variasi kode fleksibel
        flexible = code.replace('-', r'[-_\s]*')
        name = re.sub(rf'(?i)\b{flexible}\b', '', name)

    # Khusus FC2 → hapus angka mentahnya juga
    if code and code.startswith("FC2-PPV-"):
        number = code.split("-")[-1]
        name = re.sub(rf'(?i)\b{number}\b', '', name)

    # Hapus nama studio dari nama utama supaya gak muncul lagi di title, tapi tetap simpan di variable studio untuk nanti dijadikan prefix
    if studio:
        name = re.sub(re.escape(studio), '', name, flags=re.I)
        # hapus "By ", "by ", "BY " dll dari name supaya gak muncul lagi di title, karena udah diambil sebagai nama studio, tapi tetap simpan di variable studio untuk nanti dijadikan prefix.
        name = re.sub(r'(?i)\bby\s*', '', name)
        name = name.strip()

    # Hapus resolusi dan uncensored dari nama utama supaya gak muncul lagi di title, tapi tetap simpan di variable reso dan uncen untuk nanti dijadikan suffix
    name = re.sub(
        r'(\d+)?(360|480|720|1080|1440|2160)p?\b',
        lambda m: m.group(1) if m.group(1) else '',
        name,
        flags=re.I
    )
    name = re.sub(r'\b(U|UC|UNCEN|UNCENSORED)\b', '', name, flags=re.I)
    
    # Hapus dimension dari nama utama supaya gak muncul lagi di title, tapi tetap simpan di variable dim untuk nanti dijadikan prefix
    if dim:
        name = re.sub(rf'\b{re.escape(dim)}\b', '', name, flags=re.I)

    # Hapus keyword NTR dari nama utama supaya gak muncul lagi di title, tapi tetap simpan di variable has_ntr untuk nanti dijadikan prefix "NTR" kalau memang terdeteksi. Ini akan membantu memastikan kalau ada file dengan tema NTR, bisa langsung dikenali dan diproses dengan benar, tapi tanpa harus menyisakan keyword NTR yang bisa bikin title jadi terlihat kurang rapi atau terlalu panjang.
    name = re.sub(r'(?i)^\s*[\[\(]?(?:' + '|'.join(map(re.escape, NTR_KEYWORDS)) + r')[\]\)]?[-_\s]*', '', name)
    
    # Hapus subtitle dari nama utama supaya gak muncul lagi di title, karena biasanya subtitle ini cuma noise dan gak relevan untuk ditampilkan di title, tapi tetap simpan di variable uncen untuk nanti dijadikan suffix kalau memang terdeteksi. Ini akan membantu memastikan title yang dihasilkan lebih bersih dan rapi, tanpa harus menyisakan kata-kata yang bisa bikin bingung atau terlihat kacau.
    name = re.sub(
        r'(?i)\b(?:'
        r'sub\s*indo|sub\s*indonesia|indo\s*sub|indosub|'
        r'subtitle\s*indo(?:nesia)?|'
        r'sub\s*eng(?:lish)?|eng\s*sub|english\s*sub|'
        r'subtitle\s*eng(?:lish)?|'
        r'softsub|hardsub|fansub|subbed'
        r')\b',
        '',
        name
    )
    
    # Hapus simbol-simbol yang tidak diinginkan dari nama file, seperti tanda kurung, underscore, titik, dan mengganti multiple spasi dengan single space. Juga termasuk handling khusus untuk tanda hubung yang sering muncul di filename, supaya gak jadi noise di title. Fungsi ini akan memastikan nama yang dihasilkan lebih bersih dan rapi sebelum diproses lebih lanjut.
    name = clean_symbols(name)
    name = name.replace("–", "-").replace("—", "-")
    
    # Fix Japanese Suffix (misal Mast_s → Mast's, dan handling untuk gelar kehormatan Jepang)    
    name = fix_japanese_suffix(name)
    
    # ===== Extract Season + Episode / Volume / Part =====
    episode = ""
    season = ""

    # 1. Deteksi Season
    season_match = re.search(r'(?i)\bSeason\s+(\d{1,3})', name)
    if season_match:
        season = f"Season {season_match.group(1)}"
        name = re.sub(r'(?i)\bSeason\s+\d{1,3}', '', name)

    # 2. Deteksi Episode Parts
    episode_parts = []

    patterns = [
        (r'(?i)\bvol(?:ume)?\.?\s*(\d{1,3})\b', "Vol.{0}"),
        (r'(?i)\bepisode\.?\s*(\d{1,3})\b', "{0}"),
        (r'(?i)\beps?\.?\s*(\d{1,3})\b', "{0}"),
        (r'(?i)\bpart\.?\s*(\d{1,3})\b', "Part.{0}"),
        (r'(?<![A-Za-z0-9])(\d{1,2})\s*$', "{0}"),
    ]

    for pattern, fmt in patterns:
        matches = re.findall(pattern, name)
        for num in matches:
            episode_parts.append(fmt.format(num.zfill(2)))

    # Hapus semua yang sudah diekstrak
    for pattern, _ in patterns:
        name = re.sub(pattern, '', name, flags=re.IGNORECASE)

    # Cleanup nama
    name = re.sub(r'[\s_-]+$', '', name).strip()

    # Gabungkan sesuai format yang diinginkan
    if season and episode_parts:
        episode = f" - {season} - " + " ".join(episode_parts)
    elif season:
        episode = f" - {season}"
    elif episode_parts:
        episode = " - " + " ".join(episode_parts)

    # Hapus simbol gantung di akhir
    name = re.sub(r'[-\s]+$', '', name).strip()
    name = re.sub(r'\s-\s-', ' - ', name)

    parts = []  
    
    # NTR Prefix (karena biasanya ini yang paling penting untuk ditonjolkan, jadi dipasang paling depan)
    if has_ntr and not name.startswith("NTR"):
        parts.append("NTR")

    # Code Prefix
    if code:
        parts.append(code)

    # Studio Prefix
    if studio and studio.lower() not in name.lower():
        parts.append(studio)

    # Title + Dimension Prefix
    if name:
        name = smart_title_case(name)
        name = enforce_keywords(name)
        if dim:
            name = f"{dim} {name}"
        parts.append(name)
        
    # Episode Prefix (karena biasanya di akhir, jadi dipasang paling belakang)
    if episode:
        parts.append(episode)

    # Gabungkan semua bagian dengan " - "
    final = " - ".join(parts).strip()

    # Tambahkan resolusi dan uncensored di akhir
    suffix = []
    if uncen:
        suffix.append(uncen)
    if reso:
        suffix.append(reso)

    # Kalau ada suffix, tambahkan dengan spasi
    if suffix:
        final = f"{final} {' '.join(suffix)}"

    # Bersihkan spasi ganda yang mungkin muncul
    final = re.sub(r'\s{2,}', ' ', final).strip()

    # Tambahkan ekstensi kembali
    return final + ext, code

# ==============================
# FOLDER SETUP
# ==============================

real_folder = os.path.join(BASE_DIR, "Real")
cosplay_folder = os.path.join(real_folder, "Cosplay")
dup_folder = os.path.join(BASE_DIR, "_DUPLICATE")
dup_large_folder = os.path.join(dup_folder, "Large")
lainnya_folder = os.path.join(BASE_DIR, "Lainnya")
english_folder = os.path.join(BASE_DIR, "English")
whatsapp_video_folder = os.path.join(lainnya_folder, "WhatsApp Video")

for folder in [real_folder, cosplay_folder, dup_folder, dup_large_folder, lainnya_folder, english_folder, whatsapp_video_folder]:
    os.makedirs(folder, exist_ok=True)
    
LARGE_DUP_SIZE = 150 * 1024 * 1024  # 150 MB
    
# ==============================
# MAIN LOOP
# ==============================

for file in os.listdir(BASE_DIR):
    if not any(file.lower().endswith(ext) for ext in VIDEO_EXT):
        continue

    lower = file.lower()
    old_path = os.path.join(BASE_DIR, file)

    # DETEKSI DOWNLOADER
    is_downloader = any(x in lower for x in [
        "snapsave",
        "fbdownload",
        "fdownloader",
        "savefrom",
        "fbcdn",
        "ssstik",
        "facebook"
    ])
    
    # DETEKSI ENGLISH SUBTITLE (dengan berbagai variasi penulisan yang mungkin muncul di filename, supaya bisa lebih akurat dalam mendeteksi apakah file tersebut punya subtitle bahasa Inggris atau bukan, karena biasanya file-file dengan subtitle bahasa Inggris ini yang paling banyak muncul dengan berbagai macam format penamaan yang agak kacau).
    is_english = any(x in lower for x in [
        "english",
        "engsub",
        "engsubs",
        "eng sub",
        "eng subs",
        "subtitle english",
        "subtitle eng",
        "sub eng",
        "sub english",
        "subbed english",
        "subbed eng",
        "v1x"
    ])

    # DETEKSI NEKOPOI (dengan berbagai variasi penulisan yang mungkin muncul di filename, termasuk yang diselingi simbol atau spasi, supaya bisa lebih akurat dalam mendeteksi apakah file tersebut berasal dari NekoPoi atau bukan, karena biasanya file-file dari NekoPoi ini yang paling banyak muncul dengan berbagai macam format penamaan yang agak kacau).
    clean = re.sub(r'[\s_\-\.]', '', lower)
    is_adult = any(x in clean for x in [
        "nekopoi", 
        "nekpoi"
        ]) or ("alqanime" in clean and re.search(r'\b(u|uc|uncen|uncensored|mr)\b', lower))
    
    has_hashtag = "#" in file
    has_emoji = contains_emoji(file)
    
    # DETEKSI COSPLAY
    is_cosplay = any(
        re.search(
            rf'(?<![a-z0-9]){re.escape(cosplay)}(?![a-z0-9])',
            lower,
            re.IGNORECASE
        )
        for cosplay in cosplay_names
    )
    
    # PRE-CHECK CODE / RESOLUSI DULU
    temp_name = remove_domains(os.path.splitext(file)[0])
    temp_name = clean_symbols(temp_name)
    temp_code = extract_code(temp_name)
    temp_reso = extract_resolution(temp_name)
    temp_config = temp_reso or temp_code

    # RULE 34: deteksi sebelum routing hashtag lain, termasuk Rule 34, Rule34,
    # Rule_34, #rule34, dan #r34; penanda ini tidak disertakan pada nama tujuan.
    rule34_pattern = r'(?i)(?<![a-z0-9])(?:#\s*(?:rule[\s._-]*34|r[\s._-]*34)|rule[\s._-]*34)(?![a-z0-9])'
    if re.search(rule34_pattern, file):
        original_stem, extension = os.path.splitext(file)
        cleaned_stem = re.sub(rule34_pattern, ' ', original_stem)
        cleaned_stem = re.sub(r'\s{2,}', ' ', cleaned_stem)
        cleaned_stem = re.sub(r'(?:\s*[-_]\s*){2,}', ' - ', cleaned_stem)
        cleaned_stem = re.sub(r'^[\s._-]+|[\s._-]+$', '', cleaned_stem).strip()
        if not cleaned_stem:
            cleaned_stem = "untitled"

        rule34_folder = os.path.join(lainnya_folder, "Rule 34")
        os.makedirs(rule34_folder, exist_ok=True)
        cleaned_filename = cleaned_stem + extension
        destination = os.path.join(rule34_folder, cleaned_filename)
        print(f"{C.TAG_RULE34}[RULE 34]{C.RESET} {file} -> Lainnya/Rule 34/{cleaned_filename}")
        write_log(f"[RULE 34] {file} -> Lainnya/Rule 34/{cleaned_filename}")
        rule34_count += 1

        if not DRY_RUN:
            safe_move(old_path, destination)
        continue
    
    # ==============================
    # PRIORITAS HASHTAG KHUSUS
    # Dijalankan sebelum bypass hashtag biasa, downloader, subtitle, dan non-Nekopoi.
    # ==============================
    special_tags = set(re.findall(
        r'(?i)#(hot|cosplay|cosplayer|tiktok|douyin|vtuber|genshinimpact|genshin|zzzero|zzz|wutheringwaves|wuwa|bluearchive|hsr|honkaistarrail|arknightsendfield|endfield|arknights|azurlane|nikke|reverse1999|pgr|punishinggrayraven|girlsfrontline2|gfl2|infinitynikki|duetnightabyss|nte|nevernesstoeverness|browndust2|snowbreak|limbuscompany|pathtonowhere|umamusume|liveaction|meme|funfact|tutorial|mmd|hentai|anime|doujin|manga|manwha|manhwa)(?![a-z0-9_])',
        file
    ))
    special_tags = {tag.lower() for tag in special_tags}

    # Tag-tag game alternatif dipetakan ke satu nama folder game yang konsisten.
    game_tag_folders = {
        "genshinimpact": "Genshin Impact", "genshin": "Genshin Impact",
        "zzzero": "Zenless Zone Zero", "zzz": "Zenless Zone Zero",
        "wutheringwaves": "Wuthering Waves", "wuwa": "Wuthering Waves",
        "bluearchive": "Blue Archive",
        "hsr": "Honkai Star Rail", "honkaistarrail": "Honkai Star Rail",
        "arknightsendfield": "Arknights Endfield", "endfield": "Arknights Endfield",
        "arknights": "Arknights",
        "azurlane": "Azur Lane", "nikke": "Goddess of Victory NIKKE",
        "reverse1999": "Reverse 1999",
        "pgr": "Punishing Gray Raven", "punishinggrayraven": "Punishing Gray Raven",
        "girlsfrontline2": "Girls Frontline 2", "gfl2": "Girls Frontline 2",
        "infinitynikki": "Infinity Nikki", "duetnightabyss": "Duet Night Abyss",
        "nte": "Neverness to Everness", "nevernesstoeverness": "Neverness to Everness",
        "browndust2": "Brown Dust 2", "snowbreak": "Snowbreak",
        "limbuscompany": "Limbus Company", "pathtonowhere": "Path to Nowhere",
        "umamusume": "Umamusume",
    }
    # Prioritaskan nama tag yang lebih spesifik jika beberapa tag game muncul sekaligus.
    selected_game_tag = next((tag for tag in (
        "arknightsendfield", "endfield", "genshinimpact", "genshin", "zzzero", "zzz",
        "wutheringwaves", "wuwa", "bluearchive", "hsr", "honkaistarrail",
        "arknights", "azurlane", "nikke", "reverse1999", "pgr",
        "punishinggrayraven", "girlsfrontline2", "gfl2", "infinitynikki",
        "duetnightabyss", "nte", "nevernesstoeverness", "browndust2",
        "snowbreak", "limbuscompany", "pathtonowhere", "umamusume"
    ) if tag in special_tags), None)

    special_folder = None
    special_color = C.TAG_FUNFACT
    if special_tags:
        # #liveaction diarahkan langsung ke kategori Real/Live Action.
        if "liveaction" in special_tags:
            special_folder = os.path.join(real_folder, "Live Action")
            special_color = C.TAG_LIVEACTION
        # PRIORITAS TERTINGGI: #funfact selalu menjadi folder induk.
        # Jika ada tag kategori lain, tag itu menjadi subfolder di dalam Fun Fact.
        elif "funfact" in special_tags:
            special_folder = os.path.join(lainnya_folder, "Fun Fact")
            special_color = C.TAG_FUNFACT
            if "cosplay" in special_tags or "cosplayer" in special_tags:
                special_folder = os.path.join(special_folder, "Cosplay")
                special_color = C.TAG_COSPLAY
                if "hot" in special_tags:
                    special_folder = os.path.join(special_folder, "Hot")
            elif "tiktok" in special_tags and "hot" in special_tags:
                special_folder = os.path.join(special_folder, "TikTok", "Hot")
                special_color = C.TAG_TIKTOK_HOT
            elif "douyin" in special_tags and "hot" in special_tags:
                special_folder = os.path.join(special_folder, "Douyin", "Hot")
                special_color = C.TAG_DOUYIN_HOT
            elif "vtuber" in special_tags and "hot" in special_tags:
                special_folder = os.path.join(special_folder, "Vtuber", "Hot")
                special_color = C.TAG_VTUBER_HOT
            elif "hot" in special_tags:
                special_folder = os.path.join(special_folder, "Hot")
                special_color = C.TAG_HOT
            elif "tiktok" in special_tags:
                special_folder = os.path.join(special_folder, "TikTok")
                special_color = C.TAG_TIKTOK
            elif "douyin" in special_tags:
                special_folder = os.path.join(special_folder, "Douyin")
                special_color = C.TAG_DOUYIN
            elif "vtuber" in special_tags:
                special_folder = os.path.join(special_folder, "Vtuber")
                special_color = C.TAG_VTUBER
            elif selected_game_tag:
                special_folder = os.path.join(special_folder, "Game", game_tag_folders[selected_game_tag])
                special_color = C.TAG_GAME
            elif "meme" in special_tags:
                special_folder = os.path.join(special_folder, "Meme")
                special_color = C.TAG_MEME
            elif "tutorial" in special_tags:
                special_folder = os.path.join(special_folder, "Tutorial")
                special_color = C.TAG_TUTORIAL
            elif "mmd" in special_tags:
                special_folder = os.path.join(special_folder, "MMD")
                special_color = C.TAG_MMD
            elif "hentai" in special_tags or "anime" in special_tags:
                special_folder = os.path.join(special_folder, "Anime")
                special_color = C.TAG_ANIME
            elif any(tag in special_tags for tag in ("doujin", "manga", "manwha", "manhwa")):
                special_folder = os.path.join(special_folder, "Komik")
                special_color = C.TAG_KOMIK
        # Setelah itu, periksa kombinasi khusus sebelum tag tunggal.
        # 1) #tiktok + #hot -> TikTok/Hot.
        elif "tiktok" in special_tags and "hot" in special_tags:
            special_folder = os.path.join(lainnya_folder, "TikTok", "Hot")
            special_color = C.TAG_TIKTOK_HOT
        # 2) #douyin + #hot -> Douyin/Hot.
        elif "douyin" in special_tags and "hot" in special_tags:
            special_folder = os.path.join(lainnya_folder, "Douyin", "Hot")
            special_color = C.TAG_DOUYIN_HOT
        # 3) #vtuber + #hot -> Vtuber/Hot.
        elif "vtuber" in special_tags and "hot" in special_tags:
            special_folder = os.path.join(lainnya_folder, "Vtuber", "Hot")
            special_color = C.TAG_VTUBER_HOT
        # 4) #cosplay/#cosplayer (+ #hot) -> Cosplay atau Cosplay/Hot.
        elif "cosplay" in special_tags or "cosplayer" in special_tags:
            special_folder = os.path.join(lainnya_folder, "Cosplay")
            special_color = C.TAG_COSPLAY
            if "hot" in special_tags:
                special_folder = os.path.join(special_folder, "Hot")
        # 5) Tag tunggal berikutnya mengikuti urutan ini:
        #    #hot -> Hot, #tiktok -> TikTok, #douyin -> Douyin,
        #    #vtuber -> Vtuber, #genshinimpact/#zzzero/#wuwa -> Game,
        #    #meme -> Meme.
        elif "hot" in special_tags:
            special_folder = os.path.join(lainnya_folder, "Hot")
            special_color = C.TAG_HOT
        elif "tiktok" in special_tags:
            special_folder = os.path.join(lainnya_folder, "TikTok")
            special_color = C.TAG_TIKTOK
        elif "douyin" in special_tags:
            special_folder = os.path.join(lainnya_folder, "Douyin")
            special_color = C.TAG_DOUYIN
        elif "vtuber" in special_tags:
            special_folder = os.path.join(lainnya_folder, "Vtuber")
            special_color = C.TAG_VTUBER
        elif selected_game_tag:
            special_folder = os.path.join(lainnya_folder, "Game", game_tag_folders[selected_game_tag])
            special_color = C.TAG_GAME
        elif "meme" in special_tags:
            special_folder = os.path.join(lainnya_folder, "Meme")
            special_color = C.TAG_MEME
        elif "tutorial" in special_tags:
            special_folder = os.path.join(lainnya_folder, "Tutorial")
            special_color = C.TAG_TUTORIAL
        elif "mmd" in special_tags:
            special_folder = os.path.join(lainnya_folder, "MMD")
            special_color = C.TAG_MMD
        elif "hentai" in special_tags or "anime" in special_tags:
            special_folder = os.path.join(lainnya_folder, "Anime")
            special_color = C.TAG_ANIME
        elif any(tag in special_tags for tag in ("doujin", "manga", "manwha", "manhwa")):
            special_folder = os.path.join(lainnya_folder, "Komik")
            special_color = C.TAG_KOMIK

    if special_folder:
        os.makedirs(special_folder, exist_ok=True)
        destination = os.path.join(special_folder, file)
        relative_folder = os.path.relpath(special_folder, BASE_DIR)
        print(f"{special_color}[HASHTAG KHUSUS]{C.RESET} {file} -> {relative_folder}/")
        write_log(f"[HASHTAG KHUSUS] {file} -> {relative_folder}/")
        special_tag_count += 1

        if not DRY_RUN:
            safe_move(old_path, destination)
        continue

    # File yang diawali "WhatsApp Video" (contoh: WhatsApp Video 2026-05-02 at 20.15.08.mp4)
    # dipisahkan ke folder WhatsApp Video sebelum bypass hashtag umum dan filter lain.
    if re.match(r"(?i)^WhatsApp Video(?:\s|$)", file):
        destination = os.path.join(whatsapp_video_folder, file)
        print(f"{C.FILTER_WHATSAPP}[WHATSAPP VIDEO]{C.RESET} {file} -> Lainnya/WhatsApp Video/")
        write_log(f"[WHATSAPP VIDEO] {file} -> Lainnya/WhatsApp Video/")
        whatsapp_video_count += 1

        if not DRY_RUN:
            safe_move(old_path, destination)
        continue

    # ==============================
    # HARD BYPASS HASHTAG BIASA
    # ==============================
    if has_hashtag:
        destination = os.path.join(lainnya_folder, file)
        print(f"{C.FILTER_HASHTAG}[HASHTAG]{C.RESET} {file} -> Lainnya/")
        write_log(f"[HASHTAG] {file} -> Lainnya/")
        lainnya_count += 1

        if not DRY_RUN:
            safe_move(old_path, destination)
        continue
    
    # ==============================
    # HARD BYPASS EMOJI
    # ==============================
    if has_emoji:
        destination = os.path.join(lainnya_folder, file)
        print(f"{C.FILTER_EMOJI}[EMOJI]{C.RESET} {file} -> Lainnya/")
        write_log(f"[EMOJI] {file} -> Lainnya/")
        lainnya_count += 1

        if not DRY_RUN:
            safe_move(old_path, destination)
        continue

    # ==============================
    # HARD BYPASS DOWNLOADER
    # ==============================
    if is_downloader:
        destination = os.path.join(lainnya_folder, file)
        print(f"{C.FILTER_DOWNLOADER}[DOWNLOADER]{C.RESET} {file} -> Lainnya/")
        write_log(f"[DOWNLOADER] {file} -> Lainnya/")
        lainnya_count += 1

        if not DRY_RUN:
            safe_move(old_path, destination)
        continue
    
    # ==============================
    # HARD BYPASS English Subtitle
    # ==============================
    if is_english:
        destination = os.path.join(english_folder, file)
        print(f"{C.FILTER_ENGLISH}[ENGLISH]{C.RESET} {file} -> English/")
        write_log(f"[ENGLISH] {file} -> English/")
        english_count += 1
        
        if not DRY_RUN:
            safe_move(old_path, destination)
        continue
    
    # ==============================
    # HARD BYPASS COSPLAY
    # ==============================
    if is_cosplay:
        destination = os.path.join(cosplay_folder, file)
        print(f"{C.FILTER_COSPLAY}[COSPLAY]{C.RESET} {file} -> Real/Cosplay/")
        write_log(f"[COSPLAY] {file} -> Real/Cosplay/")
        cosplay_count += 1

        if not DRY_RUN:
            safe_move(old_path, destination)
        continue

    # ==============================
    # HARD BYPASS NON NEKOPOI
    # ==============================
    if not temp_config and not is_adult and not is_cosplay:
        destination = os.path.join(lainnya_folder, file)
        print(f"{C.FILTER_NON_NEKOPOI}[NON-NEKOPOI]{C.RESET} {file} -> Lainnya/")
        write_log(f"[NON-NEKOPOI] {file} -> Lainnya/")
        lainnya_count += 1

        if not DRY_RUN:
            safe_move(old_path, destination)
        continue

    # ==============================
    # NORMAL FLOW
    # ==============================
    new_name, code = build_name(file)
    new_path = os.path.join(BASE_DIR, new_name)

    # Untuk deteksi duplikat, kita cukup cek title tanpa ekstensi dan tanpa spasi di awal/akhir, supaya lebih akurat dalam mendeteksi apakah title tersebut sudah pernah muncul sebelumnya, tanpa khawatir soal perbedaan kapitalisasi, ekstensi, atau spasi yang mungkin muncul di awal/akhir. Ini akan membantu memastikan kalau ada file dengan title yang sama (meskipun dengan ekstensi atau format penulisan yang sedikit berbeda), bisa langsung dikenali sebagai duplikat.
    title_without_ext = os.path.splitext(new_name)[0].strip()
    title_key = title_without_ext
    title_key_lower = title_key.lower()

    # Kalau title kosong setelah di-clean, anggap ini sebagai kasus khusus yang perlu ditangani, karena biasanya ini menunjukkan kalau file tersebut gak punya informasi yang cukup untuk dijadikan title yang valid, dan kita bisa langsung bypass atau tandai dengan cara tertentu supaya gak masuk ke proses selanjutnya yang mungkin malah bikin kacau. Ini akan membantu memastikan kalau ada file yang gak punya title yang valid, bisa langsung dikenali dan ditangani dengan cara yang sesuai, tanpa harus dipaksakan masuk ke proses normal yang mungkin gak cocok untuk kasus-kasus seperti ini.
    name_only = os.path.splitext(new_name)[0].strip()
    if not name_only:
        print(f"{C.FILTER_TITLE_NULL}[TITLE NULL]{C.RESET} {file}")
        write_log(f"[TITLE NULL] {file}")
        title_null_count += 1
        continue

    # Cek duplikat berdasarkan title_key_lower, karena kita mau pastikan kalau ada title yang sama (meskipun dengan ekstensi atau format penulisan yang sedikit berbeda), bisa langsung dikenali sebagai duplikat tanpa khawatir soal perbedaan kapitalisasi atau ekstensi. Ini akan membantu memastikan kalau ada file dengan title yang sama, bisa langsung ditangani sebagai duplikat dengan benar.
    is_duplicate = title_key_lower in seen_titles_lower

    # === RENAME ===
    if new_name != file:
        print(f"{C.FILTER_RENAMED}[RENAMED]{C.RESET} {file} -> {new_name}")
        write_log(f"[RENAMED] {file} -> {new_name}")
        renamed_count += 1
        
        if not DRY_RUN:
            os.rename(old_path, new_path)
    else:
        new_path = old_path
        write_log(f"[MOVE] {file} -> {os.path.basename(new_path)}")
        skip_clean_count += 1

    # === MOVE LOGIC ===
    # Memilih lokasi akhir: duplikat diproses dulu, kemudian file berkode,
    # sementara file yang tidak memenuhi keduanya dibiarkan di folder kerja.
    if is_duplicate:
        # Pada dry run file belum di-rename; pada mode nyata gunakan new_path
        # hanya bila nama berubah dan proses rename sudah memindahkan file ke sana.
        current_path = new_path if (not DRY_RUN and new_name != file) else old_path
        # Ukuran menentukan apakah duplikat masuk folder biasa atau subfolder Large.
        file_size = os.path.getsize(current_path)
        if file_size >= LARGE_DUP_SIZE:
            # Duplikat sebesar atau lebih besar dari ambang batas diarahkan ke Large.
            destination = os.path.join(dup_large_folder, new_name)
            print(f"{C.FILTER_LARGE_DUP}[LARGE DUPLICATE]{C.RESET} {new_name} -> _DUPLICATE/Large/")
            write_log(f"[LARGE DUPLICATE] {new_name} -> _DUPLICATE/Large/")
            # Tambahkan satu ke jumlah duplikat yang ditemukan.
            duplicate_move_count += 1
        else:
            # Duplikat yang lebih kecil dari ambang masuk ke _DUPLICATE biasa.
            destination = os.path.join(dup_folder, new_name)
            print(f"{C.FILTER_DUPLICATE}[DUPLICATE]{C.RESET} {new_name} -> _DUPLICATE/")
            write_log(f"[DUPLICATE] {new_name} -> _DUPLICATE/")
            duplicate_move_count += 1
            
        # DRY_RUN=True hanya menampilkan dan mencatat rencana, tanpa memindahkan file.
        if not DRY_RUN:
            # Pindahkan file dan hindari menimpa file lain yang namanya sama.
            safe_move(new_path, destination)

    elif code:
        # Jika bukan duplikat tetapi kode video berhasil dikenali, masukkan ke Real/.
        destination = os.path.join(real_folder, new_name)
        print(f"{C.FILTER_MOVED}[MOVED]{C.RESET} {new_name} -> Real/")
        write_log(f"[MOVED] {new_name} -> Real/")
        # Perbarui jumlah file yang dikategorikan sebagai Real.
        real_count += 1
        
        # Pindahkan sungguhan hanya jika mode dry run dimatikan.
        if not DRY_RUN:
            safe_move(new_path, destination)

    else:
        # Jika bukan duplikat dan tidak memiliki kode, jangan pindahkan ke folder lain.
        # Tetap hitung agar file yang dibiarkan terlihat pada ringkasan.
        tetap_count += 1

    # Tambahkan judul baru ke registry hanya bila belum pernah tercatat.
    if title_key_lower not in seen_titles_lower:
        # Simpan judul dengan kapitalisasi aslinya untuk ditulis ke judul.txt.
        existing_titles.append(title_key)
        # Simpan juga versi lowercase untuk pencarian duplikat yang case-insensitive.
        seen_titles_lower.add(title_key_lower)
        
write_log("=" * 60)
write_log("END SESSION")
write_log("=" * 60)
write_log(f"RENAMED      : {renamed_count}")
write_log(f"SUDAH RAPI   : {skip_clean_count}")
write_log(f"JUDUL KOSONG : {title_null_count}")
write_log(f"AUTHOR BARU  : {author_count}")
write_log(f"REAL         : {real_count}")
write_log(f"LAINNYA      : {lainnya_count}")
write_log(f"DUPLICATES   : {duplicate_move_count}")
write_log(f"TETAP        : {tetap_count}")
write_log(f"ENGLISH      : {english_count}")
write_log(f"COSPLAY      : {cosplay_count}")
write_log(f"HASHTAG KHUSUS: {special_tag_count}")
write_log(f"WHATSAPP VIDEO: {whatsapp_video_count}")
write_log(f"RULE 34       : {rule34_count}")
write_log("=" * 60)

# ==============================
# SAVE REGISTRY
# ==============================

# Registry judul hanya ditulis pada mode nyata; dry run tidak mengubah judul.txt.
if not DRY_RUN:
    sorted_titles = sorted(existing_titles, key=lambda x: x.lower())

    with open(TITLE_REGISTRY, "w", encoding="utf-8") as f:
        for title in sorted_titles:
            f.write(title + "\n")

# ==============================
# SUMMARY
# ==============================

print("\n=========== RINGKASAN ===========")
print(f"{C.GREEN}✔ Di-rename{C.RESET}    : {renamed_count}")
print(f"{C.YELLOW}⇰ Sudah rapi{C.RESET}   : {skip_clean_count}")
print(f"{C.RED}↻ Judul kosong{C.RESET} : {title_null_count}")
print(f"{C.BLUE}• Author baru{C.RESET}  : {author_count}")
print("=================================")

print("\n===========  OUTPUT  ===========")
print(f"{C.GREEN}✔ Real{C.RESET}         : {real_count}")
print(f"{C.YELLOW}⇰ Lainnya{C.RESET}      : {lainnya_count}")
print(f"{C.RED}⇲ Duplicate{C.RESET}    : {duplicate_move_count}")
print(f"{C.BLUE}• Tetap{C.RESET}        : {tetap_count}")
print(f"{C.GREEN}• English{C.RESET}      : {english_count}")
print(f"{C.MAGENTA}• Cosplay{C.RESET}      : {cosplay_count}")
print(f"{C.MAGENTA}• Hashtag khusus{C.RESET}: {special_tag_count}")
print(f"{C.FILTER_WHATSAPP}• WhatsApp Video{C.RESET}: {whatsapp_video_count}")
print(f"{C.TAG_RULE34}• Rule 34{C.RESET}     : {rule34_count}")
print("=================================")
