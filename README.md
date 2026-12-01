# Jai General Store

A beginner-friendly full-stack general store demo built with Python Flask, SQLite, HTML, CSS and JavaScript.

## Run in VS Code (Windows)

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Open Terminal → New Terminal.
4. Run:

   ```bash
   py -m venv venv
   venv\\Scripts\\activate
   pip install -r requirements.txt
   python app.py
   ```

5. Open http://127.0.0.1:5000 in your browser.

The SQLite database (`store.db`) is created automatically and demo products are inserted on first run.

## Admin dashboard

Open http://127.0.0.1:5000/admin/login

Demo login:
- Username: `admin`
- Password: `admin123`

Change the demo credentials before putting the website online. You can set environment variables `ADMIN_USERNAME`, `ADMIN_PASSWORD`, `SECRET_KEY`.

## Included

- Product catalogue with search and category filters
- Add-to-cart, update quantities and checkout
- Cash-on-delivery demo order flow
- SQLite storage for products and orders
- Admin product creation/deletion and order status management

## Before going live

This is a starter/demo project. Replace demo product images and sample product details with your own verified inventory, prices and licensed product photos. Add HTTPS, secure admin credentials, CSRF protection, input validation, backups, delivery charges and a real payment gateway before accepting real online orders. The app currently uses session cart storage and does not process online payments.
