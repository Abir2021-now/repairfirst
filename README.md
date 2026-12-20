# RepairFirst 🌱

### Prevent waste before it happens.

RepairFirst is a safety-first repair triage web application that helps
people decide what to do with broken everyday products before throwing
them away.

Instead of treating recycling as the first solution after an item
becomes waste, RepairFirst focuses on **upstream waste prevention**:
identifying opportunities to extend product lifespans through repair,
recommending professional assistance when necessary, and guiding users
toward responsible recycling when repair is unsuitable.

It combines deterministic safety checks, structured local repair rules,
and optional Gemini AI guidance to provide practical recommendations
without making AI the final authority on safety.

------------------------------------------------------------------------

## The Problem

Many everyday products are discarded simply because people do not know
whether they are repairable, how much a repair might cost, or where to
dispose of them responsibly.

This contributes to unnecessary material waste and electronic waste
(e-waste).

Existing recycling solutions primarily address waste after disposal.
RepairFirst takes an earlier approach: helping people make more informed
decisions before a usable product becomes waste.

## The Solution

RepairFirst evaluates a broken item and provides a first-pass
recommendation based on its condition and available information.

Users receive:

-   **Recommended action:** Fix, Recycle, Replace, or Needs assessment.
-   **Safety assessment:** Identifies potentially hazardous conditions.
-   **Confidence level:** High, Medium, or Low, indicating the
    reliability of the available information.
-   **Repair difficulty:** An illustrative Easy, Medium, or Hard
    classification.
-   **Cost comparison:** Illustrative repair and replacement estimates
    when available.
-   **Recommended steps:** Practical, safety-conscious guidance.
-   **Disposal guidance:** Advice for responsible recycling or disposal.
-   **Professional assistance:** An indication of when qualified help is
    recommended.

The application also includes a browser-local pilot tracker that records
triage checks and voluntary, self-reported outcomes without storing item
descriptions or personal details.

------------------------------------------------------------------------

## How It Works

RepairFirst follows a safety-first decision pipeline.

``` text
              User Input
          Broken Item + Issue
                  |
                  v
          Input Validation
                  |
                  v
        Deterministic Safety
             Assessment
                  |
          +-------+-------+
          |               |
       Hazard          No Hazard
       Detected            |
          |                v
          |          Local Rule Matching
          |                |
          |         +------+------+
          |         |             |
          |       Matched       Unmatched
          |         |             |
          |         v             v
          |      Gemini AI    Needs Assessment
          |         |
          |         v
          |    Schema Validation
          |         |
          |    +----+----+
          |    |         |
          |   Valid    Invalid/
          |    |       Unavailable
          |    |         |
          |    |         v
          |    |     Local Rules
          |    |         |
          +----+---------+
                  |
                  v
           Final Scorecard
                  |
                  v
         User Reports Outcome
                  |
                  v
          Browser-Local Pilot Log
```

### Decision Engine

The backend evaluates requests in the following order:

**1. Deterministic safety assessment**

Before ordinary repair recommendations or AI processing, the application
checks for potentially dangerous conditions, including:

-   Damaged or frayed power cables.
-   Exposed electrical conductors.
-   Electrical sparks and arcing.
-   Smoke and burning smells.
-   Unusual overheating.
-   Swollen or leaking batteries.
-   Water-damaged electrical equipment.

**2. Safety override**

When a serious hazard is detected, the deterministic safety assessment
takes priority over AI and ordinary repair rules.

The application provides appropriate stop-use, professional-assistance,
and hazardous-waste guidance.

**3. Local rule matching**

For recognized products and failure types, RepairFirst evaluates
structured rules stored in `triage_rules.json`.

The rules include product categories, failure types, matching keywords,
recommendations, illustrative estimates, and disposal guidance.

**4. Optional Gemini AI guidance**

For recognized cases that are not intercepted by safety rules,
RepairFirst can request additional recommendations from Gemini.

Gemini responses are validated on the backend before being returned to
the user.

**5. Safe fallback**

If Gemini is unavailable, authentication fails, a quota is reached, a
request times out, or the response is invalid, the application falls
back to local rules.

Unknown or insufficiently understood items receive `Needs assessment`
instead of an unsupported repair recommendation.

------------------------------------------------------------------------

## Key Features

### 1. Safety-First Recommendations

Safety checks are independent of the AI provider.

Hazardous conditions cannot be overridden by an AI-generated repair
recommendation.

### 2. AI + Offline Rules

RepairFirst combines optional Gemini guidance with a local keyword-based
decision engine.

This allows recognized cases to receive fallback recommendations when
the external AI service is unavailable.

The application does not require a Gemini API key to run.

### 3. Confidence and Uncertainty Handling

Recommendations include qualitative confidence levels:

-   **High:** Strongly identifiable information and a matching decision.
-   **Medium:** Some relevant evidence, but uncertainty remains.
-   **Low:** Insufficient or unmatched information.

These levels are indicators of information quality, not calibrated
probabilities.

### 4. Fix vs. Toss Scorecard

Each assessment presents the recommended action, safety status,
confidence, difficulty, available cost estimates, troubleshooting steps,
and disposal guidance.

Unavailable estimates are represented as unavailable rather than
fabricated.

### 5. Anonymous Browser-Local Pilot Tracking

Users can voluntarily report what happened after receiving a
recommendation:

-   Repaired the item.
-   Attempted a repair.
-   Contacted or visited a repairer.
-   Recycled the item.
-   Replaced or discarded the item.
-   Have not acted yet.

The dashboard displays aggregate counts and allows anonymous CSV export.

### 6. Privacy-Conscious Design

Pilot outcome data is stored in the current browser's `localStorage`.

-   Item descriptions are not stored in the pilot log.
-   Personal details are not collected by the pilot tracker.
-   Outcome records are not transmitted to the backend.
-   Users can export aggregate results.
-   Users can clear locally stored pilot data.

Data is browser-specific and is not automatically shared between
participants or devices.

------------------------------------------------------------------------

## Technology Stack

  -----------------------------------------------------------------------
  Component               Technology              Purpose
  ----------------------- ----------------------- -----------------------
  Backend                 Python                  Application logic and
                                                  decision processing

  Web framework           Flask                   HTTP routes and API

  AI integration          Google Gemini API       Optional repair
                                                  guidance

  Offline decision engine Python + JSON           Local rule-based
                                                  recommendations

  Frontend                HTML5                   Application structure

  Styling                 CSS3                    Responsive interface

  Client-side logic       Vanilla JavaScript      Form handling and pilot
                                                  tracking

  Local persistence       Browser localStorage    Pilot outcome records

  Testing                 Python unittest         Backend and
                                                  decision-engine tests

  Configuration           python-dotenv           Environment-variable
                                                  management
  -----------------------------------------------------------------------

### AI Model

The current Gemini integration uses:

`gemini-3.5-flash-lite`

Gemini is optional. The application can operate using local rules
without an API key.

------------------------------------------------------------------------

## Project Structure

``` text
repairfirst/
│
├── app.py
│   └── Flask application, API endpoints,
│       safety assessment, decision engine,
│       AI integration and validation
│
├── triage_rules.json
│   └── Structured local product rules,
│       failure categories, recommendations
│       and illustrative estimates
│
├── test_app.py
│   └── Automated backend and decision-engine tests
│
├── templates/
│   └── index.html
│       └── Main application interface
│
├── static/
│   ├── style.css
│   │   └── Responsive application styling
│   │
│   └── app.js
│       └── Frontend logic, API communication,
│           scorecard rendering and pilot tracking
│
├── .env.example
│   └── Example environment configuration
│
├── .gitignore
│   └── Files excluded from version control
│
├── requirements.txt
│   └── Python dependencies
│
└── README.md
```

------------------------------------------------------------------------

## Installation and Setup

### Requirements

-   Python 3.10 or newer.
-   pip.
-   A modern web browser.
-   Gemini API key (optional).

### 1. Clone the repository

``` bash
git clone https://github.com/Abir2021-now/repairfirst.git
cd repairfirst
```

### 2. Create a virtual environment

**Windows (PowerShell):**

``` powershell
py -m venv .venv
.venv\\Scripts\\Activate.ps1
```

**macOS / Linux:**

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

``` bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env`.

Windows PowerShell:

``` powershell
Copy-Item .env.example .env
```

Configure your `.env` file:

``` env
GEMINI_API_KEY=your_gemini_api_key

FLASK_DEBUG=0
```

The Gemini API key is optional. Leave it empty to use local rules only.

**Security:** Never commit your `.env` file or expose your API key in
frontend code or public repositories.

### 5. Run the application

``` bash
python app.py
```

Open the application at:

http://127.0.0.1:5000/

------------------------------------------------------------------------

## API Documentation

### POST `/api/triage`

Evaluates a broken item and returns a structured recommendation.

**Request headers:**

``` http
Content-Type: application/json
```

**Request body:**

``` json
{
  "item": "phone",
  "issue": "The battery dies quickly and will not hold a charge"
}
```

**Input validation:**

  Field          Requirement
  -------------- -------------------------------------------
  item           Required string, maximum 100 characters
  issue          Required string, maximum 1,000 characters
  Content-Type   application/json
  Request body   Maximum 16 KB

Malformed JSON, invalid input types, missing fields, oversized requests,
and excessive request rates are handled with appropriate HTTP error
responses.

### Response Structure

A successful response contains a scorecard with the following fields:

  Field                       Description
  --------------------------- --------------------------------------------------
  `verdict`                   Fix, Recycle, Replace, or Needs assessment
  `difficulty`                Easy, Medium, or Hard
  `estimated_repair_cost`     Illustrative repair estimate in USD
  `estimated_new_cost`        Illustrative replacement estimate in USD
  `weight_saved_kg`           Rough estimated material-retention value
  `steps`                     Recommended actions
  `disposal_note`             Responsible disposal guidance
  `professional_assistance`   Whether professional help is recommended
  `source`                    Gemini or local rule source
  `confidence`                High, Medium, or Low
  `safety_status`             Safety assessment result
  `reason`                    Explanation of the recommendation
  `fallback_notice`           Optional explanation when Gemini fallback occurs

Unavailable numeric estimates are represented as `null`.

**Possible source values:**

-   `gemini_ai`
-   `offline_rules`
-   `offline_rules_default`

**Possible safety status values:**

-   `Hazard detected`
-   `No serious hazard identified`

------------------------------------------------------------------------

## Running Tests

RepairFirst includes automated tests using Python's built-in `unittest`
framework.

Run the test suite from the project root:

``` bash
python -m unittest
```

The tests cover:

-   Input validation and malformed requests.
-   Request size restrictions.
-   Unknown and ambiguous items.
-   Deterministic safety detection.
-   Safety overrides.
-   Damaged cable handling.
-   Local rule matching.
-   Gemini response validation.
-   Invalid AI responses and fallback behavior.
-   API timeout handling.
-   Rate limiting.
-   Browser-local pilot tracking boundaries.

External Gemini requests are mocked in the tests, so a real API key is
not required to run the test suite.

------------------------------------------------------------------------

## Environmental Impact and Measurement

RepairFirst aims to reduce unnecessary waste by encouraging appropriate
repair and responsible recycling decisions before disposal.

Its pilot tracker distinguishes between assessments and user-reported
outcomes.

### Pilot metrics

  -----------------------------------------------------------------------
  Metric                              Meaning
  ----------------------------------- -----------------------------------
  Triage checks                       Total completed assessments

  Reported fixed                      Items users report repairing

  Repair attempts                     Users who attempted repair but did
                                      not fix the item

  Repairer contacts                   Users who contacted or visited a
                                      repairer

  Reported recycled                   Items users report handing to a
                                      recycler

  Replacements                        Items users report replacing or
                                      discarding

  Pending outcomes                    Checks with no action reported yet
  -----------------------------------------------------------------------

### Measuring progress

Potential indicators include:

**Reported repair rate**

Reported fixed items divided by checks with reported outcomes.

**Reported recycling rate**

Reported recycled items divided by checks with reported outcomes.

**Reported repair/recycling share**

Reported fixed plus reported recycled items divided by checks with
reported outcomes.

These indicators should always be reported alongside their sample size
and denominator.

### Measurement limitations

-   Outcomes are voluntary and self-reported.
-   Results are not independently verified.
-   Browser-local records do not represent a shared population dataset.
-   A completed triage check does not mean waste was prevented.
-   Recycling is different from preventing waste.
-   Estimated material weight is not measured waste diversion.
-   Cost estimates are illustrative USD values, not verified savings or
    local market quotations.

RepairFirst does not claim independently verified environmental impact
by default.

------------------------------------------------------------------------

## Security, Safety and Privacy

RepairFirst is designed as an informational first-pass triage tool.

Important safeguards include:

-   Deterministic safety checks before AI processing.
-   Server-side validation of AI responses.
-   Request size and input-length limits.
-   Rate limiting.
-   AI request timeout handling.
-   Controlled user-facing error messages.
-   Environment-based API key management.
-   Safe DOM rendering of generated text.
-   Browser-local pilot data handling.

### Important safety warning

RepairFirst does not replace:

-   Qualified repair professionals.
-   Manufacturer repair instructions.
-   Electrical safety standards.
-   Certified battery and e-waste handling services.
-   Local hazardous-waste regulations.

Stop using an item that is smoking, sparking, unusually hot, leaking, or
has a swollen battery.

Do not attempt DIY repairs on hazardous electrical equipment or damaged
lithium-ion batteries.

Follow appropriate local emergency and hazardous-waste guidance.

------------------------------------------------------------------------

## Limitations and Future Development

RepairFirst is currently a lightweight first-pass triage application.

Known limitations include:

-   Local matching relies on a limited keyword-based ruleset.
-   Ambiguous and compound failures may require further assessment.
-   Gemini-generated recommendations and estimates may be inaccurate
    despite schema validation.
-   Cost and material estimates are illustrative.
-   The application does not currently verify repair outcomes.
-   Pilot records are local to each browser.
-   The current in-memory rate limiter is process-local and is not
    suitable as a shared rate-limiting solution for multi-worker
    production deployments.
-   Local repair and recycling service discovery is not currently
    implemented.

Potential future improvements:

1.  Expand the product and failure-category knowledge base.
2.  Improve diagnosis through structured follow-up questions.
3.  Introduce verified local repair and recycling service directories.
4.  Develop more defensible environmental impact measurement.
5.  Add broader language support.
6.  Integrate reliable product-specific repair documentation.
7.  Introduce shared pilot analytics with appropriate privacy
    safeguards.

Future improvements will prioritize recommendation reliability, safety,
and measurable environmental outcomes.

------------------------------------------------------------------------

## Project Philosophy

**Don't throw it away before understanding whether it can be saved.**

RepairFirst aims to make responsible repair and disposal decisions
easier, safer, and more accessible.

Before you toss it, check if it's worth fixing.
