const STORAGE_KEY = "repairfirst_impact_v1";

const form = document.getElementById("triage-form");
const itemInput = document.getElementById("item-input");
const issueInput = document.getElementById("issue-input");
const submitBtn = document.getElementById("submit-btn");
const errorMsg = document.getElementById("error-msg");

const resultCard = document.getElementById("result-card");
const verdictBadge = document.getElementById("verdict-badge");
const sourceTag = document.getElementById("source-tag");
const resDifficulty = document.getElementById("res-difficulty");
const resRepairCost = document.getElementById("res-repair-cost");
const resNewCost = document.getElementById("res-new-cost");
const resSteps = document.getElementById("res-steps");
const resDisposal = document.getElementById("res-disposal");
const resWeight = document.getElementById("res-weight");
const professionalAssistance = document.getElementById("professional-assistance");

const logImpactBtn = document.getElementById("log-impact-btn");
const loggedMsg = document.getElementById("logged-msg");

const statItems = document.getElementById("stat-items");
const statMoney = document.getElementById("stat-money");
const statWeight = document.getElementById("stat-weight");

let currentResult = null;

function loadImpact() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return { items: 0, money: 0, weight: 0 };

    const stats = JSON.parse(raw);
    const items = Number.isFinite(stats.items) && stats.items >= 0 ? stats.items : 0;
    const money = Number.isFinite(stats.money) && stats.money >= 0 ? stats.money : 0;
    const weight = Number.isFinite(stats.weight) && stats.weight >= 0 ? stats.weight : 0;
    return { items, money, weight };
  } catch {
    return { items: 0, money: 0, weight: 0 };
  }
}

function saveImpact(stats) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(stats));
  fetch("/api/impact", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(stats),
  }).catch(() => {});
}

async function syncImpactWithServer() {
  try {
    const response = await fetch("/api/impact");
    if (!response.ok) return;
    const serverStats = await response.json();
    const items = Number.isFinite(serverStats.items) && serverStats.items >= 0
      ? serverStats.items
      : 0;
    const money = Number.isFinite(serverStats.money) && serverStats.money >= 0
      ? serverStats.money
      : 0;
    const weight = Number.isFinite(serverStats.weight) && serverStats.weight >= 0
      ? serverStats.weight
      : 0;
    const stats = { items, money, weight };
    localStorage.setItem(STORAGE_KEY, JSON.stringify(stats));
    renderImpact();
  } catch {
    // The local browser tracker remains usable if the server is unavailable.
  }
}

function renderImpact() {
  const stats = loadImpact();
  statItems.textContent = stats.items;
  statMoney.textContent = `$${Math.round(stats.money)}`;
  statWeight.textContent = `${stats.weight.toFixed(1)} kg`;
}

function showError(msg) {
  errorMsg.textContent = msg;
  errorMsg.classList.remove("hidden");
}

function clearError() {
  errorMsg.textContent = "";
  errorMsg.classList.add("hidden");
}

function renderScorecard(data) {
  currentResult = data;

  const verdict = (data.verdict || "Fix").toLowerCase();
  verdictBadge.textContent = data.verdict || "Fix";
  verdictBadge.className = "badge";
  if (verdict === "fix") verdictBadge.classList.add("badge-fix");
  else if (verdict === "recycle") verdictBadge.classList.add("badge-recycle");
  else verdictBadge.classList.add("badge-replace");

  sourceTag.textContent =
    data.source === "gemini_ai" ? "Gemini AI" : "Offline Rules";

  resDifficulty.textContent = data.difficulty || "Medium";
  resRepairCost.textContent = `$${data.estimated_repair_cost ?? 0}`;
  resNewCost.textContent = `$${data.estimated_new_cost ?? 0}`;
  resWeight.textContent = Number(data.weight_saved_kg ?? 0.5).toFixed(1);

  resSteps.innerHTML = "";
  (data.steps || []).forEach((step) => {
    const li = document.createElement("li");
    li.textContent = step;
    resSteps.appendChild(li);
  });

  resDisposal.textContent = data.disposal_note || "Drop off at a local recycling point.";
  professionalAssistance.classList.toggle(
    "hidden",
    data.professional_assistance !== true,
  );

  logImpactBtn.disabled = false;
  loggedMsg.classList.add("hidden");
  resultCard.classList.remove("hidden");
}

async function runTriage(item, issue) {
  clearError();
  submitBtn.disabled = true;
  submitBtn.textContent = "Checking...";

  try {
    const response = await fetch("/api/triage", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ item, issue }),
    });

    const data = await response.json();
    if (!response.ok) {
      showError(data.error || "Something went wrong. Please try again.");
      return;
    }

    renderScorecard(data);
  } catch {
    showError("Network error. Make sure app.py is running.");
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Check Fix vs. Toss";
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  const item = itemInput.value.trim();
  const issue = issueInput.value.trim();
  if (!item || !issue) {
    showError("Please enter both an item name and the issue.");
    return;
  }
  runTriage(item, issue);
});

document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    const item = chip.dataset.item;
    const issue = chip.dataset.issue;
    itemInput.value = item;
    issueInput.value = issue;
    runTriage(item, issue);
  });
});

logImpactBtn.addEventListener("click", () => {
  if (!currentResult) return;

  const stats = loadImpact();
  const repairCost = Number(currentResult.estimated_repair_cost || 0);
  const newCost = Number(currentResult.estimated_new_cost || 0);
  const savings = Math.max(0, newCost - repairCost);
  const weight = Number(currentResult.weight_saved_kg || 0);

  stats.items += 1;
  stats.money += savings;
  stats.weight += weight;

  saveImpact(stats);
  renderImpact();
  syncImpactWithServer();

  logImpactBtn.disabled = true;
  loggedMsg.classList.remove("hidden");
});

renderImpact();
