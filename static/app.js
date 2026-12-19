const form = document.querySelector("#triage-form");
const result = document.querySelector("#result");
const errorMessage = document.querySelector("#form-error");
const submitButton = document.querySelector("#submit-button");
const currency = new Intl.NumberFormat(undefined, {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorMessage.hidden = true;
  submitButton.disabled = true;
  submitButton.querySelector("span").textContent = "Checking...";

  try {
    const response = await fetch("/api/triage", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        item: form.elements.item.value,
        issue: form.elements.issue.value,
      }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Unable to get repair guidance.");

    document.querySelector("#result-title").textContent = `${data.category} check for your ${data.item}`;
    document.querySelector("#severity").textContent = `${data.severity} priority`;
    document.querySelector("#suggestion").textContent = data.suggestion;
    document.querySelector("#repairability").textContent = data.repairability;
    document.querySelector("#repair-cost").textContent = currency.format(data.estimated_repair_cost);
    document.querySelector("#replacement-cost").textContent = currency.format(data.estimated_replacement_cost);
    document.querySelector("#savings").textContent = `Potential savings: ${currency.format(data.potential_savings)}`;
    document.querySelector("#impact-note").textContent =
      `Repair could avoid an estimated ${data.impact.estimated_waste_avoided_kg} kg of waste. ${data.impact.note}`;
    result.hidden = false;
    result.scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (error) {
    errorMessage.textContent = error.message || "Something went wrong. Please try again.";
    errorMessage.hidden = false;
  } finally {
    submitButton.disabled = false;
    submitButton.querySelector("span").textContent = "Get repair guidance";
  }
});
