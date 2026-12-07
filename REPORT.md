# Full Stack Internship Project Report

**Project Title:** Apex AutoParts — E-Commerce Platform for Automotive Parts  
**Organization:** UCT (Full Stack Internship Program)  
**Domain:** E-Commerce & Automotive Aftermarket Retail  

---

## 1. About the Company (UCT)

**UCT** runs industry-aligned internship programs focused on full-stack web engineering, practical software architecture, and production-ready product development. Projects under UCT are designed around real business scenarios and current market demand, emphasizing end-to-end implementation—from relational database design and RESTful backend APIs to responsive user interfaces, security, testing, and clear technical documentation.

---

## 2. Background of the Project

Purchasing automotive replacement parts online differs significantly from standard retail shopping. A brake pad, rotor, spark plug, or battery cannot simply be chosen by name or price—it must match a customer's specific vehicle make, model, and production year. Generic e-commerce templates often lack vehicle fitment filtering, technical specification tables, alternate component suggestions, and real-time inventory validation.

**Apex AutoParts** was built to address this gap as a dedicated full-stack automotive parts storefront backed by an operational admin console.

---

## 3. Problem Statement Relevance

Drivers, independent mechanics, and fleet owners routinely face three challenges when sourcing replacement parts online:
1. **Fitment Uncertainty:** Without structured Make/Model/Year filtering and OEM SKU lookup, buyers risk ordering incompatible parts and dealing with costly returns.
2. **Fragmented Checkout & Stock Desync:** Multi-step carts that fail to persist across sessions or fail to validate warehouse stock during checkout lead to abandoned carts and oversold inventory.
3. **Operational Overhead:** Store operators need a centralized console to monitor revenue, spot low-stock components early, update catalog specifications, and move paid orders through fulfillment stages reliably.

Building a system that solves both the **customer purchasing workflow** and the **admin inventory/fulfillment workflow** directly reflects real-world full-stack engineering requirements.

---

## 4. System Design

### 4.1 Architecture Overview
The application follows a layered monolithic full-stack architecture powered by **FastAPI**:
- **Presentation Layer:** Server-rendered **Jinja2** templates styled with a custom responsive CSS design system (`static/css/styles.css`) and modular client-side JavaScript (`static/js/app.js`, `static/js/admin.js`) for asynchronous filtering, cart updates, and admin operations.
- **API & Business Logic Layer:** Modular FastAPI routers (`auth_api`, `products_api`, `cart_api`, `orders_api`, `admin_api`) using **Pydantic v2** schemas for strict input validation and **Role-Based Access Control (RBAC)** dependencies (`require_user`, `require_admin`).
- **Persistence Layer:** **SQLAlchemy 2.0 ORM** over **SQLite** (`apex_autoparts.db`), structured to migrate cleanly to PostgreSQL via `DATABASE_URL`.

### 4.2 Database Schema (Entity-Relationship Model)
The relational database consists of six core tables:
1. **`users`**: Stores `id`, `name`, `email` (unique), `password_hash` (bcrypt), `role` (`CUSTOMER` | `ADMIN`), and `created_at`.
2. **`products`**: Stores `id`, `sku` (unique), `name`, `brand`, `category`, `car_make`, `car_model`, `year_range`, `price`, `compare_at_price`, `stock`, `short_desc`, `specs_json`, `image_url`, `is_featured`, and `is_new_arrival`.
3. **`cart_items`**: Persists `user_id`, `product_id`, and `quantity` with a unique constraint on `(user_id, product_id)`.
4. **`orders`**: Stores `order_number`, `tracking_number`, `user_id`, contact/shipping/billing details, `payment_method`, `payment_ref`, pricing breakdown (`subtotal`, `shipping_cost`, `tax_amount`, `total_amount`), and `status`.
5. **`order_items`**: Immutable line-item snapshots (`product_name`, `product_sku`, `quantity`, `unit_price`) preserving historical prices even if catalog pricing changes later.
6. **`reviews`**: Stores customer product ratings (`1–5`), headline, comment, and author reference.

### 4.3 Security & Data Integrity
- **Password Security:** Passwords are salted and hashed using **bcrypt**; plaintext passwords are never persisted or returned.
- **Session Management:** Authentication issues **HTTP-only signed session cookies** via `itsdangerous.URLSafeTimedSerializer` with a 7-day expiration window.
- **XSS Prevention:** All dynamic DOM rendering in `app.js` escapes user- and catalog-derived strings before insertion.
- **Atomic Checkout:** Stock verification, inventory decrement, order creation, and cart clearing execute within a single database transaction.

---

## 5. Implementation Details

### 5.1 Storefront & Fitment Search (`products_api.py`, `index.html`)
The catalog API (`GET /api/products`) supports combined filtering across `q` (matching name, SKU, brand, category, make, model, and description), `category`, `make`, `model`, `in_stock`, and `sort` (`featured`, `newest`, `price_asc`, `price_desc`). Universal items (such as 12V AGM batteries, spin-on oil filters, and OBD-II scanners) remain visible across vehicle-specific filters.

### 5.2 Product Detail, Specifications & Reviews (`product_detail.html`)
Each product page parses `specs_json` into a structured specification table, displays real-time stock status (`In Stock`, `Low Stock`, `Out of Stock`), surfaces up to four related parts in the same category, and enables authenticated customers to submit ratings and reviews (`POST /api/products/{id}/reviews`).

### 5.3 Persistent Cart & Checkout (`cart_api.py`, `orders_api.py`)
- Adding or updating items in `/api/cart` validates requested quantities against live `Product.stock`.
- Pricing logic automatically applies free shipping on orders of `₹2,500.00` or more (otherwise `₹199.00`) and computes GST (`18%`).
- Submitting `/api/orders/checkout` verifies cart non-emptiness and stock availability, generates unique identifiers (`ORD-YYYY-XXXXXX` and `TRK-APX-XXXXX`), creates immutable `OrderItem` records, decrements stock, clears the user's cart, and redirects to a printable confirmation receipt (`/order-success/{order_number}`).

### 5.4 Admin Operations Console (`admin_api.py`, `admin.html`)
Restricted via `require_admin`, the `/admin` console provides:
- **Live Metrics (`GET /api/admin/metrics`):** Total revenue (excluding cancelled orders), total orders, active SKU count, and low-stock alert count (`stock <= 5`).
- **Inventory CRUD:** Modal-based creation, editing, restocking, and deletion of parts.
- **Order Fulfillment:** Inline status transitions (`PAID → PROCESSING → SHIPPED → DELIVERED → CANCELLED`).

---

## 6. Result

The completed application delivers a working full-stack automotive parts storefront and management platform:
- **16 seeded automotive parts** across 8 categories (*Brakes, Batteries, Tires, Engine, Lights, Suspension, Filters, Tools & Electronics*) with real local product photography.
- **End-to-end automated verification** (`tests/test_app.py`) validating storefront filtering, customer registration, persistent cart operations, checkout stock deduction, order history, review creation, RBAC rejection of non-admin users (`403 Forbidden`), and admin product CRUD.
- **Clean responsive UI** verified across storefront, product inspection, cart, checkout, printable receipts, order history, and admin workflows.

---

## 7. Learnings

1. **Domain-Driven Data Modeling:** Modeling immutable `OrderItem` snapshots separately from mutable `Product` records prevents historical order totals and SKUs from breaking when catalog prices or products are updated later.
2. **Transactional Stock Integrity:** Checking and decrementing inventory inside the checkout transaction—rather than only on the client—prevents race-condition overselling and guarantees consistent order states.
3. **Role-Based Access Separation:** Enforcing authorization cleanly through reusable FastAPI dependencies (`require_user`, `require_admin`) keeps route handlers concise and prevents privilege escalation on admin APIs.
4. **Automated Integration Testing:** Using FastAPI's `TestClient` against an isolated temporary SQLite database caught Windows file-handle disposal edge cases early and ensured every core user journey worked reliably after each change.
