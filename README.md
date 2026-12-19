# RepairFirst — Fix vs. Toss Triage

> **Arbiter Hacks V1 — Theme Track: *Rethinking Waste***  
> Before you toss a broken item, check if it's safe and affordable to fix—or how to recycle it properly.

---

## The Problem

Every day, people throw away easily repairable items—frayed USB-C cables, wobbly office chairs, jammed blenders, and small appliances—simply because they don't know whether fixing them is safe, cheap, or worth the effort. Most waste apps only focus on **downstream sorting** (which bin to use *after* something becomes trash).

**RepairFirst** intervenes **upstream** with an instant Fix-vs-Toss scorecard that helps prevent avoidable household and electronic waste before it hits the landfill.

---

## Key Features

* **Instant Fix-vs-Toss Scorecard:** Enter any broken item and issue (or click one of 3 one-click example chips) to get a verdict (`Fix`, `Recycle`, or `Replace`), repair difficulty (`Easy` / `Medium` / `Hard`), and a quick cost comparison (estimated repair vs. buying new).
* **Safety-First Steps & E-Waste Guidance:** Returns 3–4 concise troubleshooting/repair steps plus clear disposal instructions if an item is hazardous or unrepairable (e.g., swollen batteries or dead heating elements).
* **AI + Offline Fallback Resilience:** Powered by the **Gemini API free tier** (`gemini-2.5-flash`) with structured JSON output, automatically falling back to a local keyword rules engine (`triage_rules.json`) if the API key is missing, rate-limited, or offline.
* **Transparent Source Badge:** Every result is clearly labeled `Gemini AI` or `Offline Rules` so users always know where the guidance came from.
* **Built-In Impact Tracker:** A `localStorage`-backed summary bar tracks **Items Saved**, **Est. Dollars Saved**, and **Waste Diverted (kg)** in real time.

---

## Architecture

```text
repairfirst/
├── app.py                 # Flask server + /api/triage route (Gemini + JSON fallback)
├── triage_rules.json      # Local fallback rules, costs, weights & disposal notes
├── requirements.txt       # Python dependencies
├── .env                   # Local API key (gitignored)
├── .gitignore             # Excludes .env, __pycache__, venv/
├── templates/
│   └── index.html         # Single-page UI (impact bar, chips, form, scorecard)
└── static/
    ├── style.css          # Clean, responsive styling
    └── app.js             # API calls, scorecard rendering & localStorage tracker
```

**How `/api/triage` works:**

1. Receives `{ "item": "...", "issue": "..." }` via `POST`.
2. If `GEMINI_API_KEY` is configured, calls `gemini-2.5-flash` requesting strict JSON output matching the scorecard schema.
3. If the API call fails, rate-limits, or no key is provided, matches keywords against `triage_rules.json` and returns a safe offline fallback with `"source": "offline_rules"`.

---

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/Abir2021-now/repairfirst.git
cd repairfirst
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure your API key *(optional — offline rules work without it)*

Create a `.env` file in the project root:

```text
GEMINI_API_KEY=your_free_tier_gemini_api_key
```

### 4. Run the app

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

---

## Impact Metrics

RepairFirst is designed around three concrete, measurable outcomes:

1. **Diversion Rate:** Percentage of triaged items where users commit to **Fix** or **Recycle** instead of landfill.
2. **Estimated Waste Diverted (kg):** Cumulative weight of household items and e-waste kept out of landfills per 100 checks.
3. **Consumer Savings ($):** Estimated replacement cost avoided by choosing low-cost repairs over buying new.

---

## What's Next

* **Photo Upload Triage:** Allow users to snap a photo of a frayed cable or broken appliance part for visual diagnostics.
* **Local E-Waste Drop-Off Map:** Integrate nearby repair cafés and certified e-waste collection points.
* **Expanded Rules Database:** Community-contributed repair guides and localized recycling rules.
