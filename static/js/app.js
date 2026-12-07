function formatINR(amount) {
  return "₹" + Number(amount || 0).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function showToast(message, isError = false) {
  const container = document.getElementById("toast-container");
  if (!container) return;
  const toast = document.createElement("div");
  toast.className = "toast" + (isError ? " error" : "");
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 3200);
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text == null ? "" : String(text);
  return div.innerHTML;
}

async function apiFetch(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  let data = {};
  try {
    data = await res.json();
  } catch (_) {}
  if (!res.ok) {
    throw new Error(data.detail || "Request failed. Please try again.");
  }
  return data;
}

async function logoutUser() {
  try {
    await apiFetch("/api/auth/logout", { method: "POST" });
    window.location.href = "/";
  } catch (err) {
    showToast(err.message, true);
  }
}

async function handleAuthSubmit(event, mode) {
  event.preventDefault();
  const errBox = document.getElementById("auth-error");
  errBox.style.display = "none";

  try {
    if (mode === "login") {
      await apiFetch("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({
          email: document.getElementById("login-email").value,
          password: document.getElementById("login-password").value,
        }),
      });
    } else {
      await apiFetch("/api/auth/register", {
        method: "POST",
        body: JSON.stringify({
          name: document.getElementById("reg-name").value,
          email: document.getElementById("reg-email").value,
          password: document.getElementById("reg-password").value,
        }),
      });
    }
    const target = typeof NEXT_URL !== "undefined" && NEXT_URL ? NEXT_URL : "/";
    window.location.href = target;
  } catch (err) {
    errBox.textContent = err.message;
    errBox.style.display = "block";
  }
}

function selectCategory(cat, btn) {
  const select = document.getElementById("filter-category");
  if (select) select.value = cat;
  document.querySelectorAll(".cat-pill").forEach((el) => el.classList.remove("active"));
  if (btn) btn.classList.add("active");
  applyFilters();
}

function resetFilters() {
  document.getElementById("filter-make").value = "All";
  document.getElementById("filter-model").value = "All";
  document.getElementById("filter-category").value = "All";
  document.getElementById("filter-search").value = "";
  document.getElementById("filter-instock").checked = false;
  document.getElementById("filter-sort").value = "featured";
  document.querySelectorAll(".cat-pill").forEach((el, idx) => {
    el.classList.toggle("active", idx === 0);
  });
  applyFilters();
}

async function applyFilters() {
  const grid = document.getElementById("product-grid");
  if (!grid) return;

  const params = new URLSearchParams({
    q: document.getElementById("filter-search")?.value || "",
    category: document.getElementById("filter-category")?.value || "All",
    make: document.getElementById("filter-make")?.value || "All",
    model: document.getElementById("filter-model")?.value || "All",
    in_stock: document.getElementById("filter-instock")?.checked ? "true" : "false",
    sort: document.getElementById("filter-sort")?.value || "featured",
  });

  try {
    const data = await apiFetch("/api/products?" + params.toString());
    const countEl = document.getElementById("catalog-count");
    if (countEl) {
      countEl.textContent = `${data.total} component${data.total === 1 ? "" : "s"} matched`;
    }

    if (!data.items.length) {
      grid.innerHTML = `
        <div class="card" style="grid-column:1 / -1;text-align:center;padding:42px 20px;">
          <h3 style="margin:0 0 8px;">No matching automotive parts found</h3>
          <p style="margin:0 0 16px;color:var(--muted);">Try clearing a vehicle filter or searching by a broader category.</p>
          <button type="button" class="btn btn-outline" onclick="resetFilters()">Reset All Filters</button>
        </div>`;
      return;
    }

    grid.innerHTML = data.items
      .map((p) => {
        const stockBadge =
          p.stock > 5
            ? `<span class="badge badge-stock-ok">In Stock</span>`
            : p.stock > 0
            ? `<span class="badge badge-stock-low">${p.stock} Left</span>`
            : `<span class="badge badge-stock-out">Out of Stock</span>`;
        const newBadge = p.is_new_arrival ? `<span class="badge badge-new">New</span>` : "";
        const oldPrice =
          p.compare_at_price && p.compare_at_price > p.price
            ? `<span class="price-old">${formatINR(p.compare_at_price)}</span>`
            : "";
        const ratingText =
          p.review_count > 0
            ? `${p.avg_rating.toFixed(1)} (${p.review_count})`
            : "OEM Verified";

        return `
          <article class="product-card">
            <a href="/products/${p.id}" class="product-thumb">
              <div class="badge-row">${newBadge}${stockBadge}</div>
              <img src="${escapeHtml(p.image_url)}" alt="${escapeHtml(p.name)}">
            </a>
            <div class="product-body">
              <div class="product-meta">
                <span>${escapeHtml(p.brand)}</span>
                <span>${escapeHtml(p.sku)}</span>
              </div>
              <a href="/products/${p.id}" class="product-title">${escapeHtml(p.name)}</a>
              <span class="fitment-tag">${escapeHtml(p.car_make)} ${escapeHtml(p.car_model)} (${escapeHtml(p.year_range)})</span>
              <div class="rating-row">
                <span class="stars">&#9733;&#9733;&#9733;&#9733;&#9733;</span>
                <span>${escapeHtml(ratingText)}</span>
              </div>
              <div class="product-footer">
                <div class="price-block">
                  <span class="price-now">${formatINR(p.price)}</span>
                  ${oldPrice}
                </div>
                <button type="button" class="btn btn-primary btn-sm" ${p.stock <= 0 ? "disabled" : ""} onclick="addToCart(${p.id}, 1)">
                  ${p.stock > 0 ? "Add to Cart" : "Sold Out"}
                </button>
              </div>
            </div>
          </article>`;
      })
      .join("");
  } catch (err) {
    showToast(err.message, true);
  }
}

function updateNavCartCount(count) {
  const badge = document.getElementById("nav-cart-count");
  if (badge) badge.textContent = count;
}

async function addToCart(productId, quantity = 1) {
  if (window.IS_AUTHENTICATED === false) {
    window.location.href = "/auth?next=" + encodeURIComponent(window.location.pathname);
    return;
  }
  try {
    const cart = await apiFetch("/api/cart", {
      method: "POST",
      body: JSON.stringify({ product_id: productId, quantity: quantity }),
    });
    updateNavCartCount(cart.item_count);
    showToast("Added to your shopping cart.");
  } catch (err) {
    if (err.message.toLowerCase().includes("sign in")) {
      window.location.href = "/auth?next=" + encodeURIComponent(window.location.pathname);
      return;
    }
    showToast(err.message, true);
  }
}

function renderCartPage(cart) {
  updateNavCartCount(cart.item_count);
  const emptyEl = document.getElementById("cart-empty");
  const filledEl = document.getElementById("cart-filled");
  if (!emptyEl || !filledEl) return;

  if (!cart.items.length) {
    emptyEl.style.display = "block";
    filledEl.style.display = "none";
    return;
  }

  emptyEl.style.display = "none";
  filledEl.style.display = "grid";

  const tbody = document.getElementById("cart-tbody");
  tbody.innerHTML = cart.items
    .map(
      (item) => `
      <tr data-item-id="${item.id}">
        <td>
          <div style="display:flex;align-items:center;gap:12px;">
            <img src="${escapeHtml(item.image_url)}" alt="${escapeHtml(item.name)}" style="width:60px;height:46px;object-fit:cover;background:#f1f5f9;border-radius:6px;">
            <div>
              <a href="/products/${item.product_id}" style="font-weight:700;display:block;">${escapeHtml(item.name)}</a>
              <span style="font-size:12px;color:var(--muted);">${escapeHtml(item.brand)} &middot; ${escapeHtml(item.sku)} &middot; ${escapeHtml(item.car_fitment)}</span>
            </div>
          </div>
        </td>
        <td>${formatINR(item.price)}</td>
        <td>
          <div class="qty-control">
            <button type="button" onclick="updateCartQty(${item.id}, ${item.quantity - 1})">-</button>
            <span>${item.quantity}</span>
            <button type="button" onclick="updateCartQty(${item.id}, ${item.quantity + 1})">+</button>
          </div>
        </td>
        <td><strong>${formatINR(item.line_total)}</strong></td>
        <td>
          <button type="button" class="btn btn-outline btn-sm" onclick="removeCartItem(${item.id})">Remove</button>
        </td>
      </tr>`
    )
    .join("");

  document.getElementById("sum-count").textContent = cart.item_count;
  document.getElementById("sum-subtotal").textContent = formatINR(cart.subtotal);
  document.getElementById("sum-shipping").textContent = cart.shipping_cost === 0 ? "FREE" : formatINR(cart.shipping_cost);
  document.getElementById("sum-tax").textContent = formatINR(cart.tax_amount);
  document.getElementById("sum-total").textContent = formatINR(cart.total);
}

async function updateCartQty(itemId, newQty) {
  try {
    const cart = await apiFetch(`/api/cart/${itemId}`, {
      method: "PATCH",
      body: JSON.stringify({ quantity: Math.max(0, newQty) }),
    });
    renderCartPage(cart);
  } catch (err) {
    showToast(err.message, true);
  }
}

async function removeCartItem(itemId) {
  try {
    const cart = await apiFetch(`/api/cart/${itemId}`, { method: "DELETE" });
    renderCartPage(cart);
    showToast("Item removed from cart.");
  } catch (err) {
    showToast(err.message, true);
  }
}

async function submitCheckout(event) {
  event.preventDefault();
  const errBox = document.getElementById("checkout-error");
  const btn = document.getElementById("place-order-btn");
  errBox.style.display = "none";

  const method = document.getElementById("chk-method").value;
  const rawCard = (document.getElementById("card-number")?.value || "").replace(/\s+/g, "");
  if (method === "CARD" && rawCard.length < 12) {
    errBox.textContent = "Please enter a valid card number.";
    errBox.style.display = "block";
    return;
  }

  const sameBilling = document.getElementById("chk-same-billing").checked;
  const shippingAddr = document.getElementById("chk-shipping").value;
  const billingAddr = sameBilling ? shippingAddr : document.getElementById("chk-billing").value;

  btn.disabled = true;
  btn.textContent = "Verifying Payment...";

  try {
    const order = await apiFetch("/api/orders/checkout", {
      method: "POST",
      body: JSON.stringify({
        customer_name: document.getElementById("chk-name").value,
        customer_email: document.getElementById("chk-email").value,
        phone: document.getElementById("chk-phone").value,
        shipping_address: shippingAddr,
        billing_address: billingAddr,
        payment_method: method,
        card_last4: method === "CARD" ? rawCard.slice(-4) : null,
      }),
    });
    window.location.href = `/order-success/${order.order_number}`;
  } catch (err) {
    errBox.textContent = err.message;
    errBox.style.display = "block";
    btn.disabled = false;
    btn.textContent = "Complete Payment & Place Order";
  }
}

async function submitReview(event, productId) {
  event.preventDefault();
  try {
    await apiFetch(`/api/products/${productId}/reviews`, {
      method: "POST",
      body: JSON.stringify({
        rating: parseInt(document.getElementById("rev-rating").value, 10),
        title: document.getElementById("rev-title").value,
        comment: document.getElementById("rev-comment").value,
      }),
    });
    showToast("Review submitted. Reloading...");
    setTimeout(() => window.location.reload(), 650);
  } catch (err) {
    showToast(err.message, true);
  }
}
