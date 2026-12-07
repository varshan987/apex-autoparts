# Apex AutoParts — Automotive Parts E-Commerce Platform

A full-stack e-commerce web application built for selling OEM and aftermarket automotive replacement parts with vehicle fitment filtering, persistent shopping carts, checkout processing, order tracking, and an administrative operations console.

---

## Key Features

- **Vehicle Fitment Search & Filtering:** Filter components by Car Make, Car Model, Part Category, SKU/keyword search, stock availability, and sort order.
- **Technical Product Pages:** Displays part specifications, OEM SKU, vehicle compatibility range, real-time inventory availability, related/alternate components, and verified customer reviews.
- **Persistent Shopping Cart:** Authenticated user carts are stored in SQLite via SQLAlchemy and persist across browser sessions with live stock validation.
- **Checkout & Order Confirmation:** Collects shipping and billing details, supports Card, UPI, and Net Banking payment selection, validates stock atomically at checkout, generates unique order (`ORD-...`) and tracking (`TRK-APX-...`) IDs, and provides a printable receipt.
- **Customer Order History:** Dedicated portal to view past orders, itemized costs, payment references, and fulfillment status (`PAID → PROCESSING → SHIPPED → DELIVERED`).
- **Admin Operations Console (`/admin`):** Role-protected dashboard with live revenue/order/low-stock KPIs, product CRUD management, and order fulfillment status controls.

---

## Tech Stack

- **Backend:** Python 3.11, FastAPI, Uvicorn
- **Database & ORM:** SQLite, SQLAlchemy 2.0, Pydantic v2
- **Authentication:** `bcrypt` password hashing, `itsdangerous` signed HTTP-only session cookies, Role-Based Access Control (`CUSTOMER`, `ADMIN`)
- **Frontend:** Jinja2 server-rendered templates, custom responsive CSS, modular Vanilla JavaScript

---

## Project Structure

```text
apex-autoparts/
├── app/
│   ├── main.py              # FastAPI entrypoint, static mount, startup DB seed
│   ├── config.py            # Environment configuration
│   ├── database.py          # SQLAlchemy engine & session lifecycle
│   ├── models.py            # User, Product, CartItem, Order, OrderItem, Review
│   ├── schemas.py           # Pydantic request validation schemas
│   ├── auth.py              # Password hashing, session cookies, RBAC dependencies
│   ├── seed.py              # Initial catalog (16 SKUs) and demo accounts
│   └── routers/
│       ├── pages.py         # HTML page routes
│       ├── auth_api.py      # Register, login, logout, session endpoints
│       ├── products_api.py  # Catalog search, fitment filters, reviews
│       ├── cart_api.py      # Persistent cart CRUD
│       ├── orders_api.py    # Atomic checkout & customer order history
│       └── admin_api.py     # Admin KPIs, inventory CRUD, order status updates
├── static/
│   ├── css/styles.css
│   ├── js/app.js
│   ├── js/admin.js
│   └── images/parts/        # Local automotive component photographs
├── templates/               # Jinja2 HTML views
├── tests/
│   └── test_app.py          # End-to-end integration test suite
├── requirements.txt
├── .env.example
└── REPORT.md                # Full Stack Internship Project Report
```

---

## Local Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment (optional):**
   ```bash
   cp .env.example .env
   ```

3. **Run the application:**
   ```bash
   python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```
   Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser. The database initializes and seeds automatically on first startup.

4. **Demo Credentials:**
   - **Customer:** `customer@apexautoparts.com` / `Customer@123`
   - **Admin:** `admin@apexautoparts.com` / `Admin@123`

---

## Running Tests

Run the automated integration test suite covering storefront filtering, authentication, persistent cart, checkout stock deduction, reviews, role protection, and admin CRUD:

```bash
python -m unittest discover -s tests -v
```
