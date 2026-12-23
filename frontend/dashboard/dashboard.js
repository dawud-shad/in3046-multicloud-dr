// Status dashboard and demo order form.
// Polls GET /info for the active provider and GET /orders for the order list,
// and places orders with POST /orders (docs/api-contract.md v1.2).

// ---- Settings ----
// In v1, FastAPI serves this dashboard at "/", so the API is on the same origin.
const params = new URLSearchParams(location.search);
const API_BASE = params.get("api") || "";
const INFO_URL = `${API_BASE}/info`;
const ORDERS_URL = `${API_BASE}/orders`;

// How often to ask /info and /orders, in milliseconds.
const POLL_MS = 2000;
const ORDERS_POLL_MS = 3000;

const MOCK = params.has("mock");

// Mock-mode state: fake orders kept in memory, all served by MOCK_PROVIDER.

const mockOrders = [];
let mockNextId = 1;

// Mock mode: pick one provider per page load, or force one with ?mock=aws / ?mock=gcp
const MOCK_CHOICE = params.get("mock");
const MOCK_PROVIDER = (MOCK_CHOICE === "aws" || MOCK_CHOICE === "gcp")
  ? MOCK_CHOICE
  : (Math.random() < 0.5 ? "aws" : "gcp");

// ---- Helpers ----
function show(id, text) {
  document.getElementById(id).textContent = text;
}

function timeNow() {
  return new Date().toLocaleTimeString("en-GB");
}

// ---- Status (GET /info) ----
async function getInfo() {
  if (MOCK) {
    return {
      status: "ok",
      provider: MOCK_PROVIDER,
      region: MOCK_PROVIDER === "aws" ? "eu-west-2" : "europe-west2",
      db: "connected",
      version: "mock",
      uptime_seconds: 0,
      timestamp: new Date().toISOString(),
    };
  }
  const res = await fetch(INFO_URL, { cache: "no-store" });
  if (!res.ok) {
    throw new Error(`HTTP ${res.status}`);
  }
  return res.json();
}

async function check() {
  const providerEl = document.getElementById("provider");
  const started = performance.now();
  try {
    const info = await getInfo();
    const latencyMs = Math.round(performance.now() - started);

    providerEl.textContent = info.provider;
    providerEl.className = info.provider; // "aws" or "gcp" per the contract
    show("region", info.region);
    show("db", info.db);
    show("version", info.version);
    show("latency", `${latencyMs} ms`);
  } catch (err) {
    providerEl.textContent = "unreachable";
    providerEl.className = "down";
    show("latency", "–");
    console.warn("Could not reach /info:", err);
  }
  show("time", timeNow());
}

// ---- Orders: fetching (GET /orders) ----
async function getOrders() {
  if (MOCK) {
    return [...mockOrders].reverse(); // newest first, like the real API
  }
  const res = await fetch(ORDERS_URL, { cache: "no-store" });
  if (!res.ok) {
    throw new Error(`HTTP ${res.status}`);
  }
  return res.json();
}

// ---- Orders: placing (POST /orders) ----
// Returns { status, order }. order is only set when status is 201.
async function createOrder(item, quantity) {
  if (MOCK) {
    // Same rules as the contract: item 1-100 characters, quantity a whole number above 0.
    const validItem = item.length > 0 && item.length <= 100;
    const validQuantity = Number.isInteger(quantity) && quantity > 0;
    if (!validItem || !validQuantity) {
      return { status: 422, order: null };
    }
    const order = {
      id: mockNextId++,
      item,
      quantity,
      provider: MOCK_PROVIDER,
      created_at: new Date().toISOString(),
    };
    mockOrders.push(order);
    return { status: 201, order };
  }

  const res = await fetch(ORDERS_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ item, quantity }),
  });
  const order = res.status === 201 ? await res.json() : null;
  return { status: res.status, order };
}

// ---- Orders: display ----
function addCell(row, text, className) {
  const cell = document.createElement("td");
  cell.textContent = text; // textContent, never innerHTML: item is user input
  if (className) {
    cell.className = className;
  }
  row.appendChild(cell);
}

function renderOrders(orders) {
  const body = document.getElementById("orders-body");
  body.replaceChildren(); // clear the old rows

  if (orders.length === 0) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.colSpan = 5;
    cell.textContent = "No orders yet";
    row.appendChild(cell);
    body.appendChild(row);
    return;
  }

  for (const order of orders) {
    const row = document.createElement("tr");
    addCell(row, order.id);
    addCell(row, order.item);
    addCell(row, order.quantity);
    addCell(row, order.provider, order.provider); // colour-coded aws / gcp
    addCell(row, new Date(order.created_at).toLocaleTimeString("en-GB"));
    body.appendChild(row);
  }
}

async function refreshOrders() {
  try {
    renderOrders(await getOrders());
    show("orders-time", timeNow());
  } catch (err) {
    // Keep showing the last list we had, so orders don't vanish during failover.
    show("orders-time", `unavailable (last attempt ${timeNow()})`);
    console.warn("Could not reach /orders:", err);
  }
}

// ---- Orders: form ----
function setMessage(text, kind) {
  const el = document.getElementById("order-message");
  el.textContent = text;
  el.className = kind ? `message ${kind}` : "message";
}

const form = document.getElementById("order-form");
const button = document.getElementById("place-order");

form.addEventListener("submit", async (event) => {
  event.preventDefault(); // stop the browser reloading the page

  const item = document.getElementById("item").value.trim();
  const quantity = Number(document.getElementById("quantity").value);

  button.disabled = true;
  setMessage("Placing order…");

  try {
    const { status, order } = await createOrder(item, quantity);
    if (status === 201) {
      setMessage(`Order #${order.id} placed, served by ${order.provider}.`, "ok");
      form.reset();
      await refreshOrders();
    } else if (status === 422) {
      setMessage("Check the item (1–100 characters) and quantity (a whole number above 0).", "error");
    } else {
      setMessage(`Couldn't place the order (HTTP ${status}). Try again.`, "error");
    }
  } catch (err) {
    setMessage("Couldn't reach the server. Try again.", "error");
    console.warn("Could not place order:", err);
  } finally {
    button.disabled = false;
  }
});

// ---- Start ----
check();
setInterval(check, POLL_MS);

refreshOrders();
setInterval(refreshOrders, ORDERS_POLL_MS);
