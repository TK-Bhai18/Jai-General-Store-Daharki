from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
import sqlite3, os
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")
DB = os.path.join(os.path.dirname(__file__), "store.db")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

PRODUCTS = [
    ("Sunsilk Shampoo", "Personal Care", 650, "Sunsilk shampoo for everyday hair care.", "https://images.unsplash.com/photo-1608248543803-ba4f8c70ae0b?w=700"),
    ("Dove Beauty Bar", "Personal Care", 280, "Gentle cleansing beauty bar.", "https://images.unsplash.com/photo-1600857544200-b2f9a7d4b4a5?w=700"),
    ("Face Wash", "Personal Care", 520, "Daily face wash for a fresh clean feel.", "https://images.unsplash.com/photo-1556229010-6c3f2c9ca5f8?w=700"),
    ("Nivea Cream", "Beauty & Cosmetics", 450, "Moisturising cream for daily use.", "https://images.unsplash.com/photo-1601049541289-9b1b7bbbfe19?w=700"),
    ("Ladies Perfume", "Beauty & Cosmetics", 1200, "Fresh everyday fragrance.", "https://images.unsplash.com/photo-1594035910387-fea47794261f?w=700"),
    ("Talcum Powder", "Beauty & Cosmetics", 390, "Refreshing body powder.", "https://images.unsplash.com/photo-1608248543803-ba4f8c70ae0b?w=700"),
    ("Surf Excel Detergent", "Home Cleaning", 750, "Laundry detergent for everyday washing.", "https://images.unsplash.com/photo-1585421514738-01798e348b17?w=700"),
    ("Toothpaste", "Oral Care", 220, "Daily oral care toothpaste.", "https://images.unsplash.com/photo-1609840114035-3c981b782dfe?w=700"),
    ("Toothbrush", "Oral Care", 150, "Soft bristle toothbrush.", "https://images.unsplash.com/photo-1609840114035-3c981b782dfe?w=700"),
    ("Razor", "Personal Care", 180, "Comfortable everyday shaving razor.", "https://images.unsplash.com/photo-1621607512214-68297480165e?w=700"),
    ("Pens & Pencils Pack", "Stationery", 250, "Useful stationery pack for school and office.", "https://images.unsplash.com/photo-1455390582262-044cdead277a?w=700"),
    ("Colour Pencils", "Stationery", 420, "Colour pencil set for creative work.", "https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=700"),
    ("National Ketchup", "Grocery & Foods", 300, "Tomato ketchup for snacks and meals.", "https://images.unsplash.com/photo-1604908176997-125f25cc6f3d?w=700"),
    ("National Masala", "Grocery & Foods", 160, "Spice mix for delicious home cooking.", "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?w=700"),
    ("Jam-e-Shirin", "Drinks", 520, "Traditional refreshing syrup.", "https://images.unsplash.com/photo-1544145945-f90425340c7e?w=700"),
    ("Rooh Afza", "Drinks", 480, "Classic refreshing syrup concentrate.", "https://images.unsplash.com/photo-1544145945-f90425340c7e?w=700"),
]

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, category TEXT NOT NULL,
            price REAL NOT NULL, description TEXT, image TEXT, stock INTEGER DEFAULT 20)""")
        con.execute("""CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT, customer TEXT NOT NULL, phone TEXT NOT NULL,
            address TEXT NOT NULL, total REAL NOT NULL, items TEXT NOT NULL,
            status TEXT DEFAULT 'Pending', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        count = con.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0:
            for p in PRODUCTS:
                con.execute("INSERT INTO products(name,category,price,description,image) VALUES(?,?,?,?,?)", p)

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    search = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    sql, params = "SELECT * FROM products WHERE 1=1", []
    if search:
        sql += " AND (name LIKE ? OR category LIKE ?)"
        params += [f"%{search}%", f"%{search}%"]
    if category:
        sql += " AND category=?"
        params.append(category)
    sql += " ORDER BY id DESC"
    with db() as con:
        products = con.execute(sql, params).fetchall()
        categories = [r["category"] for r in con.execute("SELECT DISTINCT category FROM products ORDER BY category")]
    return render_template("index.html", products=products, categories=categories, selected=category, q=search)

@app.route("/cart")
def cart():
    cart_items = session.get("cart", {})
    rows, total = [], 0
    with db() as con:
        for pid, qty in cart_items.items():
            product = con.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
            if product:
                subtotal = product["price"] * int(qty)
                total += subtotal
                rows.append({"product": product, "qty": int(qty), "subtotal": subtotal})
    return render_template("cart.html", rows=rows, total=total)

@app.post("/cart/add/<int:pid>")
def add_to_cart(pid):
    with db() as con:
        product = con.execute("SELECT id FROM products WHERE id=?", (pid,)).fetchone()
    if not product:
        abort(404)
    cart_items = session.get("cart", {})
    cart_items[str(pid)] = int(cart_items.get(str(pid), 0)) + 1
    session["cart"] = cart_items
    flash("Product added to your cart.")
    return redirect(request.referrer or url_for("home"))

@app.post("/cart/update")
def update_cart():
    cart_items = session.get("cart", {})
    for pid in list(cart_items):
        try:
            qty = int(request.form.get(f"qty_{pid}", 0))
        except ValueError:
            qty = 0
        if qty <= 0:
            cart_items.pop(pid, None)
        else:
            cart_items[pid] = min(qty, 99)
    session["cart"] = cart_items
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart_items = session.get("cart", {})
    if not cart_items:
        flash("Your cart is empty.")
        return redirect(url_for("home"))
    rows, total = [], 0
    with db() as con:
        for pid, qty in cart_items.items():
            p = con.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
            if p:
                subtotal = p["price"] * int(qty)
                total += subtotal
                rows.append((p, int(qty), subtotal))
    if request.method == "POST":
        customer = request.form.get("customer", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        if not all([customer, phone, address]):
            flash("Please complete all delivery details.")
        else:
            summary = "; ".join(f"{p['name']} x{qty}" for p, qty, _ in rows)
            with db() as con:
                con.execute("INSERT INTO orders(customer,phone,address,total,items) VALUES(?,?,?,?,?)",
                            (customer, phone, address, total, summary))
            session["cart"] = {}
            return render_template("success.html", customer=customer)
    return render_template("checkout.html", rows=rows, total=total)

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if request.form.get("username") == ADMIN_USERNAME and request.form.get("password") == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("admin"))
        flash("Incorrect username or password.")
    return render_template("login.html")

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("home"))

@app.route("/admin")
@admin_required
def admin():
    with db() as con:
        products = con.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
        orders = con.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    return render_template("admin.html", products=products, orders=orders)

@app.post("/admin/product/add")
@admin_required
def add_product():
    fields = [request.form.get(k, "").strip() for k in ("name", "category", "price", "description", "image")]
    try:
        price = float(fields[2])
        if price < 0: raise ValueError()
    except ValueError:
        flash("Enter a valid product price.")
        return redirect(url_for("admin"))
    if not fields[0] or not fields[1]:
        flash("Product name and category are required.")
        return redirect(url_for("admin"))
    with db() as con:
        con.execute("INSERT INTO products(name,category,price,description,image) VALUES(?,?,?,?,?)",
                    (fields[0], fields[1], price, fields[3], fields[4]))
    flash("Product added.")
    return redirect(url_for("admin"))

@app.post("/admin/product/delete/<int:pid>")
@admin_required
def delete_product(pid):
    with db() as con:
        con.execute("DELETE FROM products WHERE id=?", (pid,))
    flash("Product deleted.")
    return redirect(url_for("admin"))

@app.post("/admin/order/status/<int:oid>")
@admin_required
def update_order(oid):
    status = request.form.get("status", "Pending")
    if status not in ("Pending", "Confirmed", "Delivered", "Cancelled"):
        status = "Pending"
    with db() as con:
        con.execute("UPDATE orders SET status=? WHERE id=?", (status, oid))
    return redirect(url_for("admin"))

@app.context_processor
def inject_cart_count():
    return {"cart_count": sum(int(v) for v in session.get("cart", {}).values())}

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
