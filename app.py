from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from supabase import create_client, Client
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from functools import wraps
import os
import uuid

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

# Supabase client
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# ─── Decorators ───────────────────────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan login terlebih dahulu.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan login terlebih dahulu.", "warning")
            return redirect(url_for("login"))
        if not session.get("is_admin"):
            flash("Akses ditolak. Hanya admin yang bisa masuk.", "danger")
            return redirect(url_for("index"))
        return f(*args, **kwargs)
    return decorated

# ─── Helper ───────────────────────────────────────────────────────────────────

def format_rupiah(amount):
    return f"Rp {int(amount):,}".replace(",", ".")

app.jinja_env.filters["rupiah"] = format_rupiah
app.jinja_env.filters["format_number"] = lambda x: f"{int(x):,}".replace(",", ".")

# ─── Public Routes ────────────────────────────────────────────────────────────

@app.route("/")
def index():
    products = supabase.table("products").select("*").eq("is_available", True).order("price").execute()
    return render_template("index.html", products=products.data)

@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if not all([username, email, password, confirm]):
            flash("Semua field harus diisi!", "danger")
            return render_template("register.html")
        if password != confirm:
            flash("Password tidak cocok!", "danger")
            return render_template("register.html")
        if len(password) < 6:
            flash("Password minimal 6 karakter!", "danger")
            return render_template("register.html")

        # Cek duplikat
        existing = supabase.table("users").select("id").or_(
            f"email.eq.{email},username.eq.{username}"
        ).execute()
        if existing.data:
            flash("Email atau username sudah digunakan!", "danger")
            return render_template("register.html")

        hashed = generate_password_hash(password)
        result = supabase.table("users").insert({
            "email": email,
            "username": username,
            "password_hash": hashed,
            "balance": 0,
            "is_admin": False
        }).execute()

        if result.data:
            flash("Registrasi berhasil! Silakan login.", "success")
            return redirect(url_for("login"))
        flash("Terjadi kesalahan. Coba lagi.", "danger")

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("index"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = supabase.table("users").select("*").eq("email", email).execute()
        if user.data and check_password_hash(user.data[0]["password_hash"], password):
            u = user.data[0]
            session["user_id"] = u["id"]
            session["username"] = u["username"]
            session["is_admin"] = u["is_admin"]
            flash(f"Selamat datang, {u['username']}! 🎮", "success")
            return redirect(url_for("admin_dashboard") if u["is_admin"] else url_for("index"))
        flash("Email atau password salah!", "danger")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Berhasil logout.", "info")
    return redirect(url_for("index"))

# ─── Product / Order ──────────────────────────────────────────────────────────

@app.route("/product/<product_id>")
def product_detail(product_id):
    product = supabase.table("products").select("*").eq("id", product_id).execute()
    if not product.data:
        flash("Produk tidak ditemukan.", "danger")
        return redirect(url_for("index"))
    return render_template("product_detail.html", product=product.data[0])

@app.route("/order/<product_id>", methods=["GET", "POST"])
@login_required
def create_order(product_id):
    product = supabase.table("products").select("*").eq("id", product_id).eq("is_available", True).execute()
    if not product.data:
        flash("Produk tidak tersedia.", "danger")
        return redirect(url_for("index"))
    
    p = product.data[0]
    if request.method == "POST":
        roblox_username = request.form.get("roblox_username", "").strip()
        quantity = int(request.form.get("quantity", 1))
        notes = request.form.get("notes", "").strip()

        if not roblox_username:
            flash("Username Roblox harus diisi!", "danger")
            return render_template("order.html", product=p)
        if quantity < 1 or quantity > 10:
            flash("Kuantitas harus antara 1-10!", "danger")
            return render_template("order.html", product=p)

        total = p["price"] * quantity
        robux_total = p["robux_amount"] * quantity

        order = supabase.table("orders").insert({
            "user_id": session["user_id"],
            "product_id": p["id"],
            "roblox_username": roblox_username,
            "quantity": quantity,
            "total_price": total,
            "robux_amount": robux_total,
            "status": "pending",
            "notes": notes
        }).execute()

        if order.data:
            flash("Order berhasil dibuat! Silakan lakukan pembayaran.", "success")
            return redirect(url_for("order_detail", order_id=order.data[0]["id"]))
        flash("Gagal membuat order. Coba lagi.", "danger")

    return render_template("order.html", product=p)

@app.route("/orders")
@login_required
def my_orders():
    orders = supabase.table("orders").select(
        "*, products(name, robux_amount, image_url)"
    ).eq("user_id", session["user_id"]).order("created_at", desc=True).execute()
    return render_template("my_orders.html", orders=orders.data)

@app.route("/order/<order_id>/detail")
@login_required
def order_detail(order_id):
    order = supabase.table("orders").select(
        "*, products(name, robux_amount, price, image_url)"
    ).eq("id", order_id).execute()
    if not order.data:
        flash("Order tidak ditemukan.", "danger")
        return redirect(url_for("my_orders"))
    o = order.data[0]
    # Hanya pemilik atau admin
    if o["user_id"] != session["user_id"] and not session.get("is_admin"):
        flash("Akses ditolak.", "danger")
        return redirect(url_for("my_orders"))
    return render_template("order_detail.html", order=o)

# ─── Admin Routes ──────────────────────────────────────────────────────────────

@app.route("/admin")
@admin_required
def admin_dashboard():
    total_orders = supabase.table("orders").select("id", count="exact").execute()
    pending_orders = supabase.table("orders").select("id", count="exact").eq("status", "pending").execute()
    total_users = supabase.table("users").select("id", count="exact").eq("is_admin", False).execute()
    products = supabase.table("products").select("id", count="exact").execute()
    recent_orders = supabase.table("orders").select(
        "*, users(username), products(name)"
    ).order("created_at", desc=True).limit(10).execute()

    stats = {
        "total_orders": total_orders.count or 0,
        "pending_orders": pending_orders.count or 0,
        "total_users": total_users.count or 0,
        "total_products": products.count or 0,
    }
    return render_template("admin/dashboard.html", stats=stats, recent_orders=recent_orders.data)

# ── Admin Products ──
@app.route("/admin/products")
@admin_required
def admin_products():
    products = supabase.table("products").select("*").order("created_at", desc=True).execute()
    return render_template("admin/products.html", products=products.data)

@app.route("/admin/products/create", methods=["GET", "POST"])
@admin_required
def admin_create_product():
    if request.method == "POST":
        data = {
            "name": request.form.get("name", "").strip(),
            "robux_amount": int(request.form.get("robux_amount", 0)),
            "price": float(request.form.get("price", 0)),
            "description": request.form.get("description", "").strip(),
            "image_url": request.form.get("image_url", "").strip(),
            "is_available": request.form.get("is_available") == "on",
            "stock": int(request.form.get("stock", 999)),
        }
        if not data["name"] or data["robux_amount"] <= 0 or data["price"] <= 0:
            flash("Nama, jumlah Robux, dan harga harus diisi dengan benar!", "danger")
            return render_template("admin/product_form.html", product=None, action="Tambah")
        supabase.table("products").insert(data).execute()
        flash("Produk berhasil ditambahkan!", "success")
        return redirect(url_for("admin_products"))
    return render_template("admin/product_form.html", product=None, action="Tambah")

@app.route("/admin/products/<product_id>/edit", methods=["GET", "POST"])
@admin_required
def admin_edit_product(product_id):
    product = supabase.table("products").select("*").eq("id", product_id).execute()
    if not product.data:
        flash("Produk tidak ditemukan.", "danger")
        return redirect(url_for("admin_products"))
    p = product.data[0]
    if request.method == "POST":
        data = {
            "name": request.form.get("name", "").strip(),
            "robux_amount": int(request.form.get("robux_amount", 0)),
            "price": float(request.form.get("price", 0)),
            "description": request.form.get("description", "").strip(),
            "image_url": request.form.get("image_url", "").strip(),
            "is_available": request.form.get("is_available") == "on",
            "stock": int(request.form.get("stock", 999)),
        }
        supabase.table("products").update(data).eq("id", product_id).execute()
        flash("Produk berhasil diperbarui!", "success")
        return redirect(url_for("admin_products"))
    return render_template("admin/product_form.html", product=p, action="Edit")

@app.route("/admin/products/<product_id>/delete", methods=["POST"])
@admin_required
def admin_delete_product(product_id):
    supabase.table("products").delete().eq("id", product_id).execute()
    flash("Produk berhasil dihapus!", "success")
    return redirect(url_for("admin_products"))

# ── Admin Orders ──
@app.route("/admin/orders")
@admin_required
def admin_orders():
    status_filter = request.args.get("status", "all")
    query = supabase.table("orders").select("*, users(username, email), products(name)")
    if status_filter != "all":
        query = query.eq("status", status_filter)
    orders = query.order("created_at", desc=True).execute()
    return render_template("admin/orders.html", orders=orders.data, current_filter=status_filter)

@app.route("/admin/orders/<order_id>/status", methods=["POST"])
@admin_required
def admin_update_order_status(order_id):
    new_status = request.form.get("status")
    valid = ["pending", "processing", "completed", "cancelled"]
    if new_status not in valid:
        flash("Status tidak valid.", "danger")
        return redirect(url_for("admin_orders"))
    supabase.table("orders").update({"status": new_status}).eq("id", order_id).execute()
    flash(f"Status order diperbarui menjadi '{new_status}'.", "success")
    return redirect(url_for("admin_orders"))

# ── Admin Users ──
@app.route("/admin/users")
@admin_required
def admin_users():
    users = supabase.table("users").select("id, username, email, balance, is_admin, created_at").order("created_at", desc=True).execute()
    return render_template("admin/users.html", users=users.data)

@app.route("/admin/users/<user_id>/delete", methods=["POST"])
@admin_required
def admin_delete_user(user_id):
    if user_id == session["user_id"]:
        flash("Tidak bisa menghapus akun sendiri!", "danger")
        return redirect(url_for("admin_users"))
    supabase.table("users").delete().eq("id", user_id).execute()
    flash("User berhasil dihapus.", "success")
    return redirect(url_for("admin_users"))

if __name__ == "__main__":
    app.run(debug=True)
