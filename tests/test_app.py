import os
import tempfile
import unittest

# Configure isolated temporary SQLite database before importing app modules
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp_db.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db.name}"

from fastapi.testclient import TestClient  # noqa: E402
from app.database import engine  # noqa: E402
from app.main import app  # noqa: E402


class TestApexAutoParts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client_ctx = TestClient(app)
        cls.client = cls.client_ctx.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client_ctx.__exit__(None, None, None)
        engine.dispose()
        if os.path.exists(_tmp_db.name):
            os.remove(_tmp_db.name)

    def test_storefront_and_filtering(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("APEX", res.text)

        res_api = self.client.get("/api/products?make=Honda&category=Brakes")
        self.assertEqual(res_api.status_code, 200)
        data = res_api.json()
        self.assertGreaterEqual(data["total"], 1)

    def test_customer_cart_checkout_and_order_history(self):
        # Register a fresh customer
        reg = self.client.post(
            "/api/auth/register",
            json={
                "name": "Test Driver",
                "email": "driver@example.com",
                "password": "Password123",
            },
        )
        self.assertEqual(reg.status_code, 201)

        # Fetch first product and add to cart
        products = self.client.get("/api/products").json()["items"]
        part = products[0]
        initial_stock = part["stock"]

        add_res = self.client.post("/api/cart", json={"product_id": part["id"], "quantity": 2})
        self.assertEqual(add_res.status_code, 200)
        self.assertEqual(add_res.json()["item_count"], 2)

        # Checkout
        chk = self.client.post(
            "/api/orders/checkout",
            json={
                "customer_name": "Test Driver",
                "customer_email": "driver@example.com",
                "phone": "9876543210",
                "shipping_address": "100 Speedway Blvd, Austin, TX 78701",
                "payment_method": "CARD",
                "card_last4": "4092",
            },
        )
        self.assertEqual(chk.status_code, 201)
        order = chk.json()
        self.assertEqual(order["status"], "PAID")
        self.assertTrue(order["order_number"].startswith("ORD-"))

        # Stock decremented and cart cleared
        updated_part = self.client.get(f"/api/products/{part['id']}").json()
        self.assertEqual(updated_part["stock"], initial_stock - 2)
        cart_after = self.client.get("/api/cart").json()
        self.assertEqual(cart_after["item_count"], 0)

        # Order appears in history
        orders_res = self.client.get("/api/orders").json()
        self.assertEqual(len(orders_res["items"]), 1)

        # Submit a product review
        rev_res = self.client.post(
            f"/api/products/{part['id']}/reviews",
            json={"rating": 5, "title": "Exact OEM fit", "comment": "Installed cleanly with no noise."},
        )
        self.assertEqual(rev_res.status_code, 201)

        # Page routes render cleanly for logged-in customer
        for path in [f"/products/{part['id']}", "/cart", "/orders", f"/order-success/{order['order_number']}"]:
            page_res = self.client.get(path)
            self.assertEqual(page_res.status_code, 200, f"Failed page {path}")

        # Customer cannot access admin routes
        denied = self.client.get("/api/admin/metrics")
        self.assertEqual(denied.status_code, 403)

    def test_admin_crud_and_order_status(self):
        login = self.client.post(
            "/api/auth/login",
            json={"email": "admin@apexautoparts.com", "password": "Admin@123"},
        )
        self.assertEqual(login.status_code, 200)

        admin_page = self.client.get("/admin")
        self.assertEqual(admin_page.status_code, 200)
        self.assertIn("Admin Operations Console", admin_page.text)

        metrics = self.client.get("/api/admin/metrics")
        self.assertEqual(metrics.status_code, 200)
        self.assertGreater(metrics.json()["total_products"], 10)

        created = self.client.post(
            "/api/admin/products",
            json={
                "sku": "WIP-UN-8801",
                "name": "Bosch ICON Silicone Wiper Blade Pair",
                "brand": "Bosch",
                "category": "Lights",
                "car_make": "Honda",
                "car_model": "Civic",
                "year_range": "2018-2025",
                "price": 2499.0,
                "stock": 15,
                "short_desc": "All-weather beam wiper blades for streak-free visibility.",
                "specs": {"Size": "26 in + 18 in"},
                "image_url": "/static/images/parts/fog-lamp.jpg",
            },
        )
        self.assertEqual(created.status_code, 201)
        pid = created.json()["id"]

        patched = self.client.patch(f"/api/admin/products/{pid}", json={"stock": 22})
        self.assertEqual(patched.status_code, 200)
        self.assertEqual(patched.json()["stock"], 22)

        deleted = self.client.delete(f"/api/admin/products/{pid}")
        self.assertEqual(deleted.status_code, 200)


if __name__ == "__main__":
    unittest.main()
