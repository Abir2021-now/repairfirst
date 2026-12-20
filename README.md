# RepairFirst 🌱

### Before you toss it, check if it's worth fixing.

RepairFirst is a safety-conscious repair-triage web application that helps people make a more informed first decision about a broken everyday product: **Fix, Recycle, Replace, or seek further assessment.**

The project focuses on preventing avoidable waste by encouraging people to consider repair and reuse before discarding an item. When repair is unsuitable, it provides basic disposal and e-waste guidance.

RepairFirst combines deterministic keyword-based safety checks, a local JSON ruleset, and optional Google Gemini guidance. AI is not intended to be the final authority on safety.

> **Important:** RepairFirst is an experimental, first-pass information tool. It does not diagnose faults, certify that an item is safe, or replace qualified repair professionals, manufacturer instructions, emergency services, or local hazardous-waste guidance.

---

## The problem

People often discard products because they do not know:

- Whether the item might be repairable.
- Whether a repair is likely to be simple or require professional help.
- Whether repair or replacement may be more practical.
- How to handle an item that should not go into ordinary household waste.

Discarding a product too early can contribute to unnecessary material consumption and electronic waste. Recycling matters, but extending a product's useful life through appropriate repair and reuse can prevent waste earlier in the product lifecycle.

## The solution

A user enters the name of a broken item and describes its problem. RepairFirst validates the input, checks for selected safety-related phrases, and then uses local repair rules and optional AI guidance to produce a structured result.

The result can include:

- **Recommended action:** Fix, Recycle, Replace, or Needs assessment.
- **Safety status:** A keyword-based indication of whether a supported hazard was detected or whether the description is unclear.
- **Confidence:** High, Medium, or Low. These are qualitative indicators, not calibrated probabilities.
- **Repair difficulty:** Easy, Medium, or Hard.
- **Illustrative estimates:** Repair cost, replacement cost, and estimated material retained, when available.
- **Recommended steps:** Practical next steps based on the selected rule or AI response.
- **Disposal guidance:** A short note about recycling or disposal.
- **Professional assistance:** Whether the result recommends qualified help.

The application also includes an optional browser-local pilot tracker. Users can record what happened after an assessment and export an anonymous summary as a CSV file.

---

## How it works

The backend uses the following decision flow:

```text
                  User Input
             Item name + issue
                      |
                      v
               Input validation
                      |
                      v
          Deterministic safety assessment
                      |
          +-----------+------------+
          |                        |
   Supported hazard       Historical or negated
      detected?             symptom detected?
          |                        |
         Yes                       Yes
          |                        |
          v                        v
   Safety-first result       Needs assessment
   (bypasses Gemini)         (uncertainty result)
          |
          +-------------------------------+
                                          |
                                   No safety result
                                          |
                                          v
                                  Local rule matching
                                          |
                              +-----------+-----------+
                              |                       |
                         No rule match           Rule matched
                              |                       |
                              v                       v
                       Needs assessment       Damaged cable?
                                                      |
                                           +----------+----------+
                                           |                     |
                                          Yes                    No
                                           |                     |
                                           v                     v
                                    Local replacement       Gemini configured?
                                         result                   |
                                                       +-----------+-----------+
                                                       |                       |
                                                      Yes                      No
                                                       |                       |
                                                       v                       |
                                                  Gemini request              |
                                                       |                       |
                                                Schema validation              |
                                                       |                       |
                                            +----------+----------+             |
                                            |                     |             |
                                          Valid             Error/invalid        |
                                            |                     |             |
                                            v                     v             v
                                       AI result             Local rule fallback
                                            \                     |             /
                                             \                    |            /
                                              +-------------------+-----------+
                                                                  |
                                                                  v
                                                          Final scorecard
                                                                  |
                                                                  v
                                                    Optional browser-local outcome
```

### 1. Input validation

The Flask API checks the request content type, JSON body, required fields, input types, and field lengths. The application also limits the maximum request body size.

### 2. Deterministic safety assessment

Before ordinary recommendations or Gemini processing, the backend checks for selected phrases associated with conditions such as:

- Damaged or frayed power cables.
- Exposed electrical conductors and damaged plugs.
- Electrical sparks or arcing.
- Smoke, burning smells, or fire risk.
- Unusual overheating.
- Swollen or leaking batteries.
- Water-damaged electrical equipment.

When a supported hazard is detected, the application returns a safety-focused result without calling Gemini.

The current implementation also treats some historical or negated symptoms as uncertain and returns `Needs assessment`. This is intended to avoid treating an old or absent symptom as proof that an item is safe.

**Known limitation:** the current ordering of historical/negated checks and hazard checks can mishandle descriptions that mention both an old symptom and a separate current hazard. The safety detector is keyword-based and is not a comprehensive hazard-detection system.

### 3. Local rule matching

The application loads structured rules from `triage_rules.json`. These rules cover a small set of product categories, including:

- Phone and laptop charger cables.
- Headphones and earbuds.
- Office chairs and furniture.
- Kitchen blenders.
- Electric kettles.
- Lithium batteries.
- Small heating appliances.

Each rule can provide a recommendation, difficulty, illustrative estimates, steps, and disposal guidance.

If no local rule matches, the backend returns `Needs assessment` rather than inventing a specific repair recommendation.

### 4. Optional Gemini guidance

For recognized cases that are not intercepted by the deterministic safety checks or the damaged-cable special case, the application can call the configured Gemini model.

The backend asks for a structured JSON response and validates important fields, including:

- Allowed verdict and difficulty values.
- Number and length of recommended steps.
- Disposal-note type and length.
- Boolean type for professional assistance.
- Numeric estimate bounds and finite values.
- Null estimates when the verdict is `Needs assessment`.

Gemini is optional. Without an API key, the application uses local rules.

### 5. Fallback behavior

If the Gemini request fails, times out, returns invalid data, or is unavailable, the application falls back to local rules and can include a user-facing fallback notice.

The local rules and safety checks allow the application to demonstrate its core flow without depending on a live AI service.

### 6. Browser-local pilot tracking

After a triage result, a user can optionally report an outcome:

- Repaired the item.
- Attempted a repair but it is not fixed.
- Contacted or visited a repairer.
- Recycled or handed the item to a recycler.
- Replaced or discarded the item.
- Has not acted yet.

The tracker stores check identifiers and outcome values in the current browser's `localStorage`. It does not send these outcome records to a backend endpoint. Users can export a CSV summary or clear the local records.

---

## Key features

### Safety-first decision flow

Selected hazard patterns are checked before ordinary repair recommendations and Gemini processing. A detected supported hazard takes priority over an AI recommendation.

### AI with local fallback

Gemini can provide additional guidance for recognized cases. Local JSON rules provide a fallback when AI is not configured or cannot return a valid result.

### Uncertainty handling

Unknown or unmatched products receive `Needs assessment` rather than a fabricated repair estimate. Historical and negated symptom descriptions can also receive an uncertainty result.

### Repair decision scorecard

The result brings together the recommended action, safety status, confidence, difficulty, available estimates, next steps, and disposal guidance.

### Voluntary pilot outcome tracker

Users can record self-reported outcomes, see basic counts, export a CSV summary, and clear the records stored in their own browser.

### Privacy-conscious local tracking

The pilot tracker does not store item descriptions or personal details. Its records are browser-specific and are not automatically shared across users or devices.

---

## Technology stack

| Area | Technology | Purpose |
|---|---|---|
| Backend language | Python | Application and decision logic |
| Web framework | Flask | HTTP routes and JSON API |
| AI integration | Google Gemini API (`gemini-3.5-flash-lite`) | Optional structured recommendations |
| Local knowledge base | JSON | Product and failure-type rules |
| Frontend structure | HTML5 | Application interface |
| Styling | CSS3 | Responsive visual presentation |
| Client-side behavior | Vanilla JavaScript | API requests, scorecard rendering, and pilot tracking |
| Browser persistence | `localStorage` | Local pilot outcome records |
| Backend tests | Python `unittest` | Automated tests |
| Configuration | `python-dotenv` | Environment-variable loading |

### Why this architecture?

The project uses a small Flask application and a JSON ruleset to keep the prototype understandable and easy to run. Deterministic checks handle selected safety-related patterns before optional AI processing. Gemini adds flexibility for recognized cases, while server-side validation and local fallback reduce dependence on a successful AI response.

This is a prototype architecture, not a claim of production-scale infrastructure.

---

## Project structure

```text
repairfirst/
├── app.py
│   └── Flask routes, input validation, safety assessment,
│       local decision logic, Gemini integration, and fallback
├── triage_rules.json
│   └── Structured local product and failure rules
├── test_app.py
│   └── Backend and decision-engine unit tests
├── templates/
│   └── index.html
│       └── Main application interface
├── static/
│   ├── style.css
│   │   └── Application styling
│   └── app.js
│       └── API interaction, result rendering, and local pilot tracker
├── .env.example
│   └── Example environment configuration
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Getting started

### Requirements

- Python 3.10 or newer.
- pip.
- A modern web browser.
- A Gemini API key is optional.

### 1. Clone the repository

```bash
git clone https://github.com/Abir2021-now/repairfirst.git
cd repairfirst
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env`.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Add your Gemini API key if you want to enable AI guidance:

```env
GEMINI_API_KEY=your_gemini_api_key
FLASK_DEBUG=0
```

The API key is optional. If it is absent, RepairFirst uses local rules for supported cases.

**Security:** Never commit `.env`, expose an API key in frontend code, or publish secrets in the repository.

### 5. Run the application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000/
```

---

## API

### `POST /api/triage`

Accepts an item and issue description and returns a structured triage result.

**Request header:**

```http
Content-Type: application/json
```

**Example request:**

```json
{
  "item": "phone",
  "issue": "The battery dies quickly and will not hold a charge"
}
```

**Input constraints in the current implementation:**

| Field | Requirement |
|---|---|
| `item` | Required string, maximum 100 characters |
| `issue` | Required string, maximum 1,000 characters |
| Request body | Maximum 16 KB |
| Content type | `application/json` |

The API handles malformed JSON, invalid field types, missing or empty fields, oversized requests, and rate-limited requests with error responses.

### Response fields

A successful response can include:

| Field | Description |
|---|---|
| `verdict` | `Fix`, `Recycle`, `Replace`, or `Needs assessment` |
| `difficulty` | `Easy`, `Medium`, or `Hard` |
| `estimated_repair_cost` | Illustrative repair estimate in USD, or `null` |
| `estimated_new_cost` | Illustrative replacement estimate in USD, or `null` |
| `weight_saved_kg` | Illustrative material-retention estimate in kg, or `null` |
| `steps` | Recommended actions |
| `disposal_note` | Disposal or recycling guidance |
| `professional_assistance` | Whether professional assistance is recommended |
| `source` | `gemini_ai`, `offline_rules`, or `offline_rules_default` |
| `confidence` | Qualitative `High`, `Medium`, or `Low` indicator |
| `safety_status` | Safety-check outcome |
| `reason` | Explanation of the recommendation |
| `fallback_notice` | Optional message explaining an AI fallback |

**Safety status values currently returned by the backend:**

- `Hazard detected`
- `Safety status unclear`
- `No serious hazard identified`
- `No serious hazard detected`

The last two values are produced by different local-rule paths. They should not be interpreted as a safety certification. In particular, an unmatched item can still have an unknown real-world hazard.

Unavailable numeric estimates are represented as JSON `null`.

---

## Running tests

Run the test suite from the repository root:

```bash
python -m unittest
```

The tests use Python's built-in `unittest` framework. Gemini calls are mocked in relevant tests, so a live API key is not required for the test suite.

The current tests cover areas including:

- Required fields and invalid input types.
- Malformed JSON and incorrect content types.
- Input and request-size limits.
- Unknown and ambiguous items.
- Local rule matching.
- Selected deterministic safety patterns and safety overrides.
- Historical and negated symptom handling.
- Damaged power-cable replacement behavior.
- Gemini response schema validation.
- Invalid AI response fallback.
- Timeout handling and stable error messages.
- In-memory rate limiting.
- Browser-local pilot tracking boundaries.

Passing unit tests demonstrate the tested code paths only. They do not prove that every real-world hazard phrase is detected or that all frontend behavior has been tested.

---

## Environmental impact and SDG alignment

RepairFirst aligns with **UN Sustainable Development Goal 12: Responsible Consumption and Production**, particularly **Target 12.5**, which calls for substantially reducing waste generation through prevention, reduction, recycling, and reuse.

The project's intended contribution is to encourage people to consider suitable repair and reuse before replacing or discarding products, while directing unsuitable items toward more responsible disposal.

### What the prototype can measure

The browser-local pilot tracker can count:

- Triage checks.
- User-reported repairs.
- User-reported repair attempts.
- Reported repairer contacts.
- User-reported recycling.
- Reported replacements or discards.
- Outcomes that are still pending.

These are **self-reported pilot indicators**, not independently verified environmental outcomes.

### Measurement limitations

- A triage check does not prove that waste was prevented.
- A reported repair is not independently verified.
- A recycled item is not the same as an item whose disposal was prevented.
- Browser-local data is not a shared dataset across participants.
- Estimated material retained is not measured waste diversion.
- Cost and weight figures are illustrative values from rules or AI output, not verified savings.
- Cost estimates are expressed in USD and are not local market quotations.

The project should not claim a measured amount of waste prevented unless that amount is supported by a transparent, verifiable measurement method.

---

## Safety, security, privacy, and limitations

### Safety limitations

RepairFirst is an informational prototype. Its deterministic safety assessment relies on a finite set of keyword patterns. It can miss hazards, misunderstand context, or classify mixed descriptions incorrectly.

A result that says no supported hazard was identified **does not mean the product is safe**. Do not use the application as the sole basis for handling electrical faults, damaged batteries, smoke, fire, chemical leakage, or other dangerous conditions.

Stop using an item that is smoking, sparking, unusually hot, leaking, or has a swollen battery. Avoid DIY handling of hazardous electrical equipment or damaged lithium-ion batteries. Follow manufacturer instructions, qualified professional advice, local emergency guidance, and applicable hazardous-waste rules.

### Engineering limitations

- Local product coverage is limited to the rules in `triage_rules.json`.
- Keyword matching is not a full diagnostic system and can miss context or compound faults.
- Gemini output may be inaccurate even when it passes schema validation.
- Cost and material estimates are illustrative and may not reflect local conditions.
- The in-memory rate limiter is process-local. It is not a shared rate-limiting mechanism for multi-worker or distributed deployments.
- The pilot tracker is browser-specific and does not provide centralized analytics.
- The application does not currently verify repair outcomes or connect users to verified local repair and recycling services.
- The project has not been established as a production-grade or independently safety-certified service.

### Privacy notes

The pilot tracker stores outcome records in the user's browser using `localStorage`. The records contain generated check identifiers and outcome values, not item descriptions or personal details. They are not sent to the Flask backend by the current tracker implementation. Clearing browser storage or using another browser/device can affect the locally stored records.

---

## Future improvements

Potential next steps include:

1. Correctly prioritize current hazards when descriptions also mention historical symptoms.
2. Expand safety regression tests to verify complete API behavior and Gemini bypass for each supported hazard category.
3. Make uncertain safety states more prominent in the user interface.
4. Expand product and failure coverage with reviewed, traceable repair guidance.
5. Add structured follow-up questions for ambiguous cases.
6. Explore verified local repair and recycling directories.
7. Develop privacy-conscious, shared impact measurement with clear consent and verification.
8. Improve localization of cost estimates and disposal guidance.

These are future improvements, not claims about functionality already implemented.

---

## Project philosophy

**Don't throw it away before understanding whether it can be saved.**

RepairFirst is a small step toward making repair, reuse, and responsible disposal easier to consider before a product becomes waste.

**Before you toss it, check if it's worth fixing.**
