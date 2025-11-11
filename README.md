# 🤖 Instagram DM Automation Bot - KreativLabs.id

Bot otomatis untuk mengirim Direct Message Instagram ke akun UMKM di Indonesia untuk menawarkan jasa digital dari KreativLabs.id.

## ✨ Fitur

- ✅ Kirim DM otomatis ke banyak akun sekaligus
- ✅ Delay random untuk menghindari deteksi spam
- ✅ Logging otomatis (tracking akun yang sudah dikirim)
- ✅ Session management (tidak perlu login berulang)
- ✅ Rate limit protection
- ✅ Support multiple format file target (txt, csv, xlsx)
- ✅ Resume capability (bisa dilanjutkan kapan saja)

## 📋 Requirements

- Python 3.8 atau lebih baru
- Akun Instagram (disarankan bukan akun utama)
- Koneksi internet stabil

## 🚀 Cara Instalasi

### 1. Clone atau Download Repository

```bash
cd d:/clone/sendchat-automation
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Setup Environment Variables

Buat file `.env` dari template:

```bash
copy .env.example .env
```

Edit file `.env` dan isi dengan kredensial Instagram kamu:

```env
INSTAGRAM_USERNAME=username_kamu
INSTAGRAM_PASSWORD=password_kamu

# Settings (opsional, bisa pakai default)
DELAY_MIN=30
DELAY_MAX=60
MAX_MESSAGES_PER_DAY=50
```

### 4. Setup Target Accounts

Edit file `target_accounts.txt` dan tambahkan username Instagram UMKM yang ingin kamu kirimi pesan (satu username per baris):

```
umkm_jakarta
toko_kue_bandung
fashion_lokal_id
warung_kopi_solo
```

**Tips mencari akun UMKM:**
- Cari hashtag: #umkmindonesia #umkmlokal #umkmjakarta dll
- Cari lokasi: Jakarta, Bandung, Surabaya, dll
- Cari kategori: kuliner, fashion, kerajinan, dll

## 📖 Cara Penggunaan

### Jalankan Bot

```bash
python instagram_dm_bot.py
```

Bot akan:
1. Login ke Instagram
2. Load daftar target dari `target_accounts.txt`
3. Kirim DM satu per satu dengan delay random
4. Simpan log di `dm_log.json`

### Format File Target

**Format TXT** (`target_accounts.txt`):
```
username1
username2
username3
```

**Format CSV** (`target_accounts.csv`):
```csv
username
username1
username2
username3
```

**Format Excel** (`target_accounts.xlsx`):
| username |
|----------|
| username1 |
| username2 |
| username3 |

## ⚙️ Konfigurasi

Edit file `.env` untuk mengatur:

| Variable | Default | Deskripsi |
|----------|---------|-----------|
| `INSTAGRAM_USERNAME` | - | Username Instagram kamu |
| `INSTAGRAM_PASSWORD` | - | Password Instagram kamu |
| `DELAY_MIN` | 30 | Delay minimum antar pesan (detik) |
| `DELAY_MAX` | 60 | Delay maksimum antar pesan (detik) |
| `MAX_MESSAGES_PER_DAY` | 50 | Maksimal pesan per hari |

## 📝 Pesan Template

Pesan yang akan dikirim:

```
Halo kak! 👋
Perkenalkan, aku dari KreativLabs.id, tim kecil yang bantu UMKM & brand lokal biar makin rapi dan keren secara digital
Kita biasa bantu bikin website, desain identitas brand, sampai aplikasi kasir buat jualan.
Kalau ada rencana digitalin bisnisnya, boleh banget ngobrol bareng dulu, gratis kok😄

kalo mau liat liat cek di website nya di: kreativlabs.my.id

Siapa tau bisa cocok, Terimakasih Kak
```

Untuk mengubah pesan, edit variabel `message_template` di file `instagram_dm_bot.py`.

## 📊 Logging

Bot akan membuat file `dm_log.json` yang berisi:
- Daftar akun yang berhasil dikirim
- Daftar akun yang gagal (dengan alasan)
- Timestamp setiap pengiriman

Contoh `dm_log.json`:
```json
{
  "sent": [
    {
      "username": "umkm_jakarta",
      "timestamp": "2024-01-15 10:30:45",
      "status": "success"
    }
  ],
  "failed": [
    {
      "username": "akun_tidak_ada",
      "timestamp": "2024-01-15 10:31:50",
      "reason": "User not found"
    }
  ],
  "last_run": "2024-01-15 10:35:00"
}
```

## ⚠️ Peringatan & Best Practices

### 🔒 Keamanan
- **JANGAN** commit file `.env` ke Git (sudah ada di `.gitignore`)
- **JANGAN** share kredensial Instagram kamu
- Gunakan akun Instagram terpisah, bukan akun utama

### 🚫 Rate Limiting
Instagram punya batasan untuk mencegah spam:
- **Jangan** kirim terlalu banyak pesan dalam waktu singkat
- **Gunakan** delay yang cukup (minimal 30 detik)
- **Batasi** maksimal 50-100 pesan per hari untuk akun baru
- **Jika** kena rate limit, tunggu beberapa jam sebelum coba lagi

### 📱 Challenge/Verification
Jika Instagram minta verifikasi:
1. Login manual di aplikasi/browser Instagram
2. Selesaikan challenge (kode SMS, email, dll)
3. Jalankan bot lagi

### ✅ Tips Agar Tidak Kena Ban
1. **Gunakan akun yang sudah aged** (minimal 1-2 bulan)
2. **Aktifitas normal** - like, comment, view stories sebelum mulai DM
3. **Delay yang natural** - 30-120 detik antar pesan
4. **Jangan berlebihan** - maksimal 50 DM per hari untuk akun baru
5. **Personalisasi** - variasi pesan jika memungkinkan
6. **Waktu pengiriman** - kirim di jam normal (09:00 - 21:00)

## 🐛 Troubleshooting

### Error: "LoginRequired"
- Session expired, bot akan otomatis login ulang
- Jika tetap error, hapus file `session_*.json` dan coba lagi

### Error: "ChallengeRequired"
- Instagram minta verifikasi
- Login manual di aplikasi/browser dan selesaikan challenge
- Jalankan bot lagi

### Error: "PleaseWaitFewMinutes"
- Kena rate limit
- Tunggu 1-2 jam sebelum coba lagi
- Kurangi `MAX_MESSAGES_PER_DAY` atau perbesar `DELAY_MAX`

### Error: "UserNotFound"
- Username tidak ditemukan atau typo
- Cek kembali username di file target

## 📂 Struktur Project

```
sendchat-automation/
├── instagram_dm_bot.py      # Script utama
├── requirements.txt          # Dependencies Python
├── .env                      # Konfigurasi (jangan di-commit!)
├── .env.example              # Template konfigurasi
├── target_accounts.txt       # Daftar target akun
├── dm_log.json              # Log pengiriman (auto-generated)
├── session_*.json           # Session Instagram (auto-generated)
├── .gitignore               # File yang diabaikan Git
└── README.md                # Dokumentasi ini
```

## 🔄 Resume Pengiriman

Bot otomatis melacak akun yang sudah dikirim di `dm_log.json`. Jika bot dihentikan (Ctrl+C atau error), kamu bisa jalankan lagi dan bot akan:
- Skip akun yang sudah berhasil dikirim
- Lanjut ke akun berikutnya
- Tidak akan kirim duplikat

## 📈 Monitoring Progress

Saat bot berjalan, kamu akan melihat output seperti:

```
============================================================
🤖 Instagram DM Bot - KreativLabs.id
============================================================
🔐 Logging in sebagai your_username...
✅ Login berhasil!
📋 Loaded 100 akun target

📊 Status:
   Total target: 100
   Sudah dikirim: 25
   Sisa: 75
   Max per hari: 50

🚀 Akan mengirim ke 50 akun...
============================================================

[1/50] 📤 Mengirim DM ke @umkm_jakarta...
✅ Berhasil kirim ke @umkm_jakarta
⏳ Menunggu 45 detik sebelum pesan berikutnya...

[2/50] 📤 Mengirim DM ke @toko_kue_bandung...
✅ Berhasil kirim ke @toko_kue_bandung
⏳ Menunggu 52 detik sebelum pesan berikutnya...
```

## 🤝 Support

Jika ada pertanyaan atau masalah:
- Website: [kreativlabs.my.id](https://kreativlabs.my.id)
- Email: contact@kreativlabs.id

## ⚖️ Disclaimer

Bot ini dibuat untuk tujuan edukasi dan marketing yang legitimate. Pengguna bertanggung jawab penuh atas penggunaan bot ini. Pastikan untuk:
- Mematuhi Terms of Service Instagram
- Tidak melakukan spam
- Menghormati privasi pengguna lain
- Menggunakan dengan bijak dan bertanggung jawab

**GUNAKAN DENGAN RISIKO SENDIRI!**

## 📄 License

MIT License - Silakan digunakan dan dimodifikasi sesuai kebutuhan.

---

**Made with ❤️ by KreativLabs.id**
