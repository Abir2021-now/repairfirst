const STORAGE_KEY = "repairfirst_pilot_v1";
const PILOT_OUTCOMES = [
  "fixed",
  "attempted",
  "repairer",
  "recycled",
  "replaced",
  "pending",
];

const form = document.getElementById("triage-form");
const itemInput = document.getElementById("item-input");
const issueInput = document.getElementById("issue-input");
const submitBtn = document.getElementById("submit-btn");
const errorMsg = document.getElementById("error-msg");

const resultCard = document.getElementById("result-card");
const verdictBadge = document.getElementById("verdict-badge");
const sourceTag = document.getElementById("source-tag");
const resSafetyStatus = document.getElementById("res-safety-status");
const resConfidence = document.getElementById("res-confidence");
const resReason = document.getElementById("res-reason");
const resDifficulty = document.getElementById("res-difficulty");
const resRepairCost = document.getElementById("res-repair-cost");
const resNewCost = document.getElementById("res-new-cost");
const resWeight = document.getElementById("res-weight");
const resSteps = document.getElementById("res-steps");
const resDisposal = document.getElementById("res-disposal");
const professionalAssistance = document.getElementById("professional-assistance");

const outcomeForm = document.getElementById("outcome-form");
const outcomeSelect = document.getElementById("outcome-select");
const outcomeSavedMsg = document.getElementById("outcome-saved-msg");

const statChecks = document.getElementById("stat-checks");
const statFixed = document.getElementById("stat-fixed");
const statRecycled = document.getElementById("stat-recycled");
const pilotOutcomeSummary = document.getElementById("pilot-outcome-summary");
const exportPilotBtn = document.getElementById("export-pilot-btn");
const clearPilotBtn = document.getElementById("clear-pilot-btn");

let currentCheckId = null;

function showError(msg) {
  errorMsg.textContent = msg;
  errorMsg.classList.remove("hidden");
}

function clearError() {
  errorMsg.textContent = "";
  errorMsg.classList.add("hidden");
}

function emptyPilotData() {
  return { version: 1, checks: [] };
}

function isValidCheck(check) {
  return (
    check !== null &&
    typeof check === "object" &&
    typeof check.id === "string" &&
    (check.outcome === null || PILOT_OUTCOMES.includes(check.outcome))
  );
}

function loadPilotData() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return emptyPilotData();

    const parsed = JSON.parse(raw);
    if (parsed === null) throw new Error("Stored pilot data is empty.");

    const legacyChecks = Array.isArray(parsed) ? parsed : parsed.checks;
    if (!Array.isArray(legacyChecks)) {
      throw new Error("Stored pilot data has an unexpected format.");
    }

    const normalizedChecks = legacyChecks.map((check) => {
      if (typeof check === "string") {
        return { id: check, outcome: null };
      }
      if (!check || typeof check !== "object" || typeof check.id !== "string") {
        throw new Error("Stored pilot data contains an invalid check.");
      }
      return {
        id: check.id,
        outcome: PILOT_OUTCOMES.includes(check.outcome) ? check.outcome : null,
      };
    });
    const normalized = { version: 1, checks: normalizedChecks };
    if (parsed.version !== 1 || JSON.stringify(parsed.checks) !== JSON.stringify(normalizedChecks)) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(normalized));
    }
    return normalized;
  } catch (error) {
    console.error("Could not read local pilot data.", error);
    showError("Local pilot data could not be read. Existing browser data was left untouched.");
    return null;
  }
}

function savePilotData(data) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
    return true;
  } catch (error) {
    console.error("Could not save local pilot data.", error);
    showError("Could not save pilot data in this browser. The triage result is still available.");
    return false;
  }
}

function outcomeCounts(data) {
  const counts = Object.fromEntries(PILOT_OUTCOMES.map((outcome) => [outcome, 0]));
  data.checks.forEach((check) => {
    if (check.outcome !== null) counts[check.outcome] += 1;
  });
  return counts;
}

function renderPilotSummary() {
  const data = loadPilotData();
  if (!data) {
    statChecks.textContent = "—";
    statFixed.textContent = "—";
    statRecycled.textContent = "—";
    pilotOutcomeSummary.textContent = "Pilot summary unavailable.";
    return;
  }

  const counts = outcomeCounts(data);
  const reported = data.checks.filter((check) => check.outcome !== null).length;
  statChecks.textContent = data.checks.length;
  statFixed.textContent = counts.fixed;
  statRecycled.textContent = counts.recycled;
  pilotOutcomeSummary.textContent =
    `${reported} of ${data.checks.length} checks have a reported outcome. ` +
    `Also reported: ${counts.attempted} repair attempts, ${counts.repairer} repairer contacts, ` +
    `${counts.replaced} replacements, ${counts.pending} not acted on yet.`;
}

function createPilotCheck() {
  const data = loadPilotData();
  if (!data) return null;

  const id = `${Date.now()}-${Math.random().toString(36).slice(2)}`;
  data.checks.push({ id, outcome: null });
  if (!savePilotData(data)) return null;
  renderPilotSummary();
  return id;
}

function saveOutcome(checkId, outcome) {
  if (!PILOT_OUTCOMES.includes(outcome)) {
    showError("Choose a valid outcome before saving.");
    return false;
  }

  const data = loadPilotData();
  if (!data) return false;

  const check = data.checks.find((entry) => entry.id === checkId);
  if (!check) {
    showError("This check is no longer available in the local pilot log.");
    return false;
  }

  check.outcome = outcome;
  if (!savePilotData(data)) return false;
  renderPilotSummary();
  return true;
}

function renderScorecard(data, checkId) {
  const verdict = (data.verdict || "Needs assessment").toLowerCase();
  verdictBadge.textContent = data.verdict || "Needs assessment";
  verdictBadge.className = "badge";
  if (verdict === "fix") verdictBadge.classList.add("badge-fix");
  else if (verdict === "recycle") verdictBadge.classList.add("badge-recycle");
  else if (verdict === "replace") verdictBadge.classList.add("badge-replace");
  else verdictBadge.classList.add("badge-assessment");

  sourceTag.textContent =
    data.safety_status === "Hazard detected"
      ? "Safety override"
      : data.source === "gemini_ai" ? "Gemini AI" : "Offline Rules";

  resSafetyStatus.textContent = data.safety_status || "Not specified";
  resConfidence.textContent = data.confidence || "Low";
  resReason.textContent = data.reason || "The available information is limited.";
  resDifficulty.textContent = data.difficulty || "Unavailable";
  resRepairCost.textContent =
    typeof data.estimated_repair_cost === "number"
      ? `$${data.estimated_repair_cost}`
      : "Unavailable";
  resNewCost.textContent =
    typeof data.estimated_new_cost === "number"
      ? `$${data.estimated_new_cost}`
      : "Unavailable";
  resWeight.textContent =
    typeof data.weight_saved_kg === "number"
      ? `${data.weight_saved_kg} kg`
      : "Unavailable";

  if (data.fallback_notice) {
    resReason.textContent = `${data.reason || "The available information is limited."} ${data.fallback_notice}`;
  }

  resSteps.innerHTML = "";
  (data.steps || []).forEach((step) => {
    const li = document.createElement("li");
    li.textContent = step;
    resSteps.appendChild(li);
  });

  resDisposal.textContent = data.disposal_note || "Check local recycling guidance.";
  professionalAssistance.classList.toggle(
    "hidden",
    data.professional_assistance !== true,
  );

  currentCheckId = checkId;
  outcomeSelect.value = "";
  outcomeSavedMsg.classList.add("hidden");
  outcomeForm.classList.toggle("hidden", !checkId);
  resultCard.classList.remove("hidden");
}

async function runTriage(item, issue) {
  clearError();
  submitBtn.disabled = true;
  submitBtn.textContent = "Checking...";
  submitBtn.setAttribute("aria-busy", "true");

  try {
    const response = await fetch("/api/triage", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ item, issue }),
    });

    let data;
    try {
      data = await response.json();
    } catch {
      showError("The server returned an unreadable response. Please try again.");
      return;
    }
    if (!response.ok) {
      showError(data.error || "Something went wrong. Please try again.");
      return;
    }
    if (!data || typeof data !== "object" || typeof data.verdict !== "string") {
      showError("The server returned an incomplete triage result. Please try again.");
      return;
    }

    const checkId = createPilotCheck();
    renderScorecard(data, checkId);
  } catch (error) {
    if (error instanceof TypeError) {
      showError("Network error. Check that the app is running and try again.");
      return;
    }
    showError("Network error. Make sure app.py is running.");
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Check Fix vs. Toss";
    submitBtn.removeAttribute("aria-busy");
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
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

outcomeForm.addEventListener("submit", (event) => {
  event.preventDefault();
  if (!currentCheckId || !saveOutcome(currentCheckId, outcomeSelect.value)) return;
  outcomeSavedMsg.classList.remove("hidden");
});

exportPilotBtn.addEventListener("click", () => {
  const data = loadPilotData();
  if (!data) return;
  if (data.checks.length === 0) {
    showError("There are no pilot checks to export yet.");
    return;
  }

  const counts = outcomeCounts(data);
  const rows = [
    ["metric", "count"],
    ["triage_checks", data.checks.length],
    ["checks_with_reported_outcome", data.checks.filter((check) => check.outcome !== null).length],
    ["reported_fixed", counts.fixed],
    ["reported_repair_attempted", counts.attempted],
    ["reported_repairer_contacted", counts.repairer],
    ["reported_recycled", counts.recycled],
    ["reported_replaced_or_discarded", counts.replaced],
    ["not_acted_on_yet", counts.pending],
  ];
  const csv = rows
    .map((row) =>
      row
        .map((value) => `"${String(value).replaceAll('"', '""')}"`)
        .join(","),
    )
    .join("\r\n");
  const url = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = "repairfirst-pilot-summary.csv";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});

clearPilotBtn.addEventListener("click", () => {
  if (!window.confirm("Clear all pilot checks saved in this browser?")) return;
  try {
    localStorage.removeItem(STORAGE_KEY);
    currentCheckId = null;
    outcomeForm.classList.add("hidden");
    renderPilotSummary();
    clearError();
  } catch (error) {
    console.error("Could not clear local pilot data.", error);
    showError("Could not clear local pilot data from this browser.");
  }
});

renderPilotSummary();
