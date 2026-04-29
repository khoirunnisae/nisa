-- =============================================
-- ROBUX STORE - Supabase Database Schema
-- Jalankan di Supabase SQL Editor
-- =============================================

-- Tabel users (profil tambahan, Supabase Auth sudah punya auth.users)
CREATE TABLE IF NOT EXISTS public.users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email TEXT UNIQUE NOT NULL,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    balance DECIMAL(12, 2) DEFAULT 0.00,
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Tabel produk Robux
CREATE TABLE IF NOT EXISTS public.products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    robux_amount INTEGER NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    description TEXT,
    image_url TEXT,
    is_available BOOLEAN DEFAULT TRUE,
    stock INTEGER DEFAULT 999,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Tabel transaksi / orders
CREATE TABLE IF NOT EXISTS public.orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES public.users(id) ON DELETE CASCADE,
    product_id UUID REFERENCES public.products(id) ON DELETE SET NULL,
    roblox_username TEXT NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    total_price DECIMAL(10, 2) NOT NULL,
    robux_amount INTEGER NOT NULL,
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'completed', 'cancelled')),
    payment_proof TEXT,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Insert produk default
INSERT INTO public.products (name, robux_amount, price, description, stock) VALUES
('Starter Pack', 400, 45000, 'Cocok untuk pemula yang baru mulai bermain Roblox!', 999),
('Value Pack', 800, 85000, 'Nilai terbaik untuk pengalaman gaming yang lebih seru!', 999),
('Pro Pack', 1700, 170000, 'Untuk gamer serius yang butuh banyak Robux!', 999),
('Elite Pack', 4500, 420000, 'Paket eksklusif untuk para pro player Roblox!', 999),
('Ultimate Pack', 10000, 900000, 'Robux terbanyak dengan harga paling hemat!', 999);

-- Insert admin default (password: admin123 - ganti setelah deploy!)
INSERT INTO public.users (email, username, password_hash, is_admin) VALUES
('admin@robuxstore.com', 'admin', 'pbkdf2:sha256:600000$change_this_hash', TRUE);
