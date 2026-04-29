# 🎮 RobuxStore — Web Jual Beli Robux

Web toko Robux berbasis **Flask + Supabase** dengan fitur CRUD lengkap.

---

## 📁 Struktur Proyek

```
robux-store/
├── app.py                  # Flask app utama
├── requirements.txt        # Dependensi Python
├── schema.sql              # Schema database Supabase
├── .env.example            # Template environment variables
├── templates/
│   ├── base.html           # Layout utama
│   ├── index.html          # Halaman home
│   ├── login.html          # Login
│   ├── register.html       # Register
│   ├── order.html          # Form beli Robux
│   ├── my_orders.html      # Daftar pesanan user
│   ├── order_detail.html   # Detail order
│   ├── product_detail.html # Detail produk
│   └── admin/
│       ├── dashboard.html  # Dashboard admin
│       ├── products.html   # Daftar produk (admin)
│       ├── product_form.html # Form tambah/edit produk
│       ├── orders.html     # Daftar order (admin)
│       └── users.html      # Daftar users (admin)
```

---

## 🚀 Cara Setup

### 1. Buat Project Supabase
1. Daftar di [supabase.com](https://supabase.com)
2. Buat project baru
3. Buka **SQL Editor** dan jalankan isi file `schema.sql`
4. Salin **Project URL** dan **anon key** dari Settings → API

### 2. Setup Environment
```bash
cp .env.example .env
# Edit .env dan isi dengan data Supabase kamu
```

Isi `.env`:
```
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGci...
SECRET_KEY=ganti-dengan-random-string-panjang
```

### 3. Install Dependensi
```bash
pip install -r requirements.txt
```

### 4. Jalankan Aplikasi
```bash
python app.py
```

Buka browser: `http://localhost:5000`

---

## 👤 Akun Admin

Setelah menjalankan schema SQL, buat akun admin manual melalui halaman `/register`, lalu update kolom `is_admin` di tabel `users` menjadi `true` via Supabase Dashboard.

---

## ✨ Fitur

### User
- ✅ Register & Login
- ✅ Lihat semua paket Robux
- ✅ Beli Robux (buat order)
- ✅ Lihat riwayat pesanan
- ✅ Detail order

### Admin
- ✅ Dashboard dengan statistik
- ✅ CRUD Produk Robux
- ✅ Kelola semua order + update status
- ✅ Kelola users

---

## 🛠️ Tech Stack

| Teknologi | Kegunaan |
|-----------|---------|
| Flask | Web framework Python |
| Supabase | Database PostgreSQL cloud |
| Jinja2 | Template engine |
| Werkzeug | Hashing password |
| python-dotenv | Manajemen env variables |

---

## 📝 Status Order

| Status | Arti |
|--------|------|
| `pending` | Menunggu pembayaran |
| `processing` | Sedang diproses |
| `completed` | Robux sudah dikirim |
| `cancelled` | Dibatalkan |
