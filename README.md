# RepairFirst

RepairFirst is a small Flask app for a first-pass repair triage. It pairs local keyword rules and illustrative cost estimates with an optional Gemini-generated suggestion, then displays a repairability score and potential impact.

## Run locally

1. Create and activate a virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env`. Add a `GEMINI_API_KEY` only if you want optional Gemini suggestions; without it, triage uses the local rules.
4. Start the server with `python app.py` and open <http://127.0.0.1:5000>.

The `.env` file is ignored by Git. Never commit API keys. For local development, set `FLASK_DEBUG=1` to enable Flask debug mode.

## API

`POST /api/triage` accepts a JSON body:

```json
{
  "item": "phone",
  "issue": "The battery dies quickly and will not hold a charge"
}
```

The response includes the likely issue category, a suggestion, repairability score, estimated repair and replacement costs, and potential savings. Invalid or missing fields return an explanatory `400` response.

## Architecture

- `app.py` serves the single-page interface and validates requests to `/api/triage`.
- `triage_rules.json` contains local issue categories, repairability scores, guidance, and reference replacement costs.
- `gemini_suggestion` uses the Gemini API only when `GEMINI_API_KEY` is configured. If the service is unavailable, the local suggestion is used.
- `templates/index.html` and `static/` implement the responsive form and result card.

## Impact note

Cost figures are broad illustrative estimates in USD, not quotes. The displayed potential savings are the estimated replacement cost minus a rule-based repair estimate. Waste avoided is a rough proxy calculated from replacement cost; it is not a measured material footprint. A qualified repair professional should assess the item, and users should follow manufacturer safety guidance.
