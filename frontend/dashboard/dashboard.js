// Status dashboard skeleton. Polls GET /info (docs/api-contract.md v1.0)
// and shows which cloud provider is currently serving traffic.

// ---- Settings ----
// In v1, FastAPI serves this dashboard at "/", so /info is on the same origin.
const params = new URLSearchParams(location.search);
const API_BASE = params.get("api") || "";
const INFO_URL = `${API_BASE}/info`;

// How often to ask /info, in milliseconds.
const POLL_MS = 2000;

const MOCK = params.has("mock");

// ---- Fetching ----
async function getInfo() {
  if (MOCK) {
    const provider = Math.random() < 0.5 ? "aws" : "gcp";
    return {
      status: "ok",
      provider,
      region: provider === "aws" ? "eu-west-2" : "europe-west2",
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

// ---- Display ----
function show(id, text) {
  document.getElementById(id).textContent = text;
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
  show("time", new Date().toLocaleTimeString("en-GB"));
}

check();
setInterval(check, POLL_MS);
