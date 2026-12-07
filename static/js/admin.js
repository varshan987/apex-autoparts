async function loadAdminMetrics() {
  try {
    const m = await apiFetch("/api/admin/metrics");
    document.getElementById("kpi-revenue").textContent = "₹" + Number(m.total_revenue || 0).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    document.getElementById("kpi-orders").textContent = m.total_orders;
    document.getElementById("kpi-products").textContent = m.total_products;
    document.getElementById("kpi-lowstock").textContent = m.low_stock_count;
  } catch (err) {
    showToast(err.message, true);
  }
}

function switchAdminPanel(panel) {
  const isProd = panel === "products";
  document.getElementById("panel-products").style.display = isProd ? "block" : "none";
  document.getElementById("panel-orders").style.display = isProd ? "none" : "block";
  document.getElementById("admin-tab-products").className = isProd ? "btn btn-dark" : "btn btn-outline";
  document.getElementById("admin-tab-orders").className = isProd ? "btn btn-outline" : "btn btn-dark";
}

function openProductModal() {
  document.getElementById("modal-title").textContent = "Add New Auto Part";
  document.getElementById("prod-id").value = "";
  document.getElementById("prod-sku").disabled = false;
  document.getElementById("product-form").reset();
  document.getElementById("product-modal").classList.add("open");
}

function closeProductModal() {
  document.getElementById("product-modal").classList.remove("open");
}

function editProductFromRow(btn) {
  const row = btn.closest("tr");
  const p = JSON.parse(row.getAttribute("data-product"));
  document.getElementById("modal-title").textContent = `Edit ${p.sku}`;
  document.getElementById("prod-id").value = p.id;
  document.getElementById("prod-sku").value = p.sku;
  document.getElementById("prod-sku").disabled = true;
  document.getElementById("prod-brand").value = p.brand;
  document.getElementById("prod-name").value = p.name;
  document.getElementById("prod-category").value = p.category;
  document.getElementById("prod-image").value = p.image_url;
  document.getElementById("prod-make").value = p.car_make;
  document.getElementById("prod-model").value = p.car_model;
  document.getElementById("prod-price").value = p.price;
  document.getElementById("prod-stock").value = p.stock;
  document.getElementById("prod-desc").value = p.short_desc;
  document.getElementById("product-modal").classList.add("open");
}

async function saveProduct(event) {
  event.preventDefault();
  const id = document.getElementById("prod-id").value;
  const payload = {
    sku: document.getElementById("prod-sku").value,
    brand: document.getElementById("prod-brand").value,
    name: document.getElementById("prod-name").value,
    category: document.getElementById("prod-category").value,
    image_url: document.getElementById("prod-image").value,
    car_make: document.getElementById("prod-make").value,
    car_model: document.getElementById("prod-model").value,
    price: parseFloat(document.getElementById("prod-price").value),
    stock: parseInt(document.getElementById("prod-stock").value, 10),
    short_desc: document.getElementById("prod-desc").value,
  };

  try {
    if (id) {
      delete payload.sku;
      await apiFetch(`/api/admin/products/${id}`, {
        method: "PATCH",
        body: JSON.stringify(payload),
      });
      showToast("Part updated.");
    } else {
      payload.specs = { "Fitment Grade": "OEM Replacement", "Warranty": "24 Months" };
      await apiFetch("/api/admin/products", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      showToast("New part added to catalog.");
    }
    closeProductModal();
    setTimeout(() => window.location.reload(), 500);
  } catch (err) {
    showToast(err.message, true);
  }
}

async function deleteProduct(productId) {
  if (!confirm("Delete this automotive part from the catalog?")) return;
  try {
    await apiFetch(`/api/admin/products/${productId}`, { method: "DELETE" });
    showToast("Part deleted.");
    setTimeout(() => window.location.reload(), 450);
  } catch (err) {
    showToast(err.message, true);
  }
}

async function updateOrderStatus(orderId, status) {
  try {
    await apiFetch(`/api/admin/orders/${orderId}/status`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
    const badge = document.getElementById(`order-badge-${orderId}`);
    if (badge) {
      badge.textContent = status;
      badge.className = `status-pill status-${status}`;
    }
    showToast(`Order status updated to ${status}.`);
    loadAdminMetrics();
  } catch (err) {
    showToast(err.message, true);
  }
}

document.addEventListener("DOMContentLoaded", loadAdminMetrics);
