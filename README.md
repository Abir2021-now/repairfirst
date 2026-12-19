# RepairFirst

RepairFirst is a Flask app for first-pass repair triage. It uses local keyword rules and illustrative cost estimates, with optional Gemini-generated guidance. Triage responses include recommended steps, disposal guidance, and whether professional assistance is recommended. The app also tracks estimated impact in the browser and the user's Flask session.

RepairFirst is informational only. It is not a substitute for a qualified repair professional, manufacturer instructions, or local hazardous-waste guidance.

## Run locally

1. Create and activate a virtual environment.
2. Install dependencies:

   ```powershell
   py -m pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env`. Set `GEMINI_API_KEY` to enable Gemini suggestions; without it, triage uses local rules. Set a random, private `FLASK_SECRET_KEY` for session signing. Do not commit `.env` or expose these values.
4. Start the development server:

   ```powershell
   py app.py
   ```

5. Open <http://127.0.0.1:5000>.

The app uses the `gemini-3.5-flash-lite` model. If Gemini is unavailable or returns an invalid response, the app logs the failure and falls back to local rules. The built-in Flask server and debug mode are for local development only; use a production WSGI server and a strong secret key for deployment.

## API

### `POST /api/triage`

Accepts a JSON object with string fields `item` and `issue`. The item is limited to 100 characters and the issue to 1,000 characters.

```json
{
  "item": "phone",
  "issue": "The battery dies quickly and will not hold a charge"
}
```

Returns a JSON scorecard containing:

- `verdict`: `Fix`, `Recycle`, or `Replace`
- `difficulty`: `Easy`, `Medium`, or `Hard`
- `estimated_repair_cost` and `estimated_new_cost` in illustrative USD
- `weight_saved_kg`, a rough estimated waste-diversion value
- `steps` and `disposal_note`
- `professional_assistance`: whether professional or hazardous-waste handling is recommended
- `source`: `gemini_ai`, `offline_rules`, or `offline_rules_default`

Missing, incorrectly typed, blank, or overlong fields return `400` with an `error` message.

### `GET /api/impact` and `POST /api/impact`

Impact data (`items`, `money`, and `weight`) is stored in the user's signed Flask session. `GET` returns the current session values, defaulting to zero. `POST` accepts non-negative numeric values for all three fields and returns `400` for invalid data. Session data is per browser session, not a shared or verified account record.

## Architecture

- `app.py` serves the interface and API, validates request fields and Gemini results, and falls back to local rules if Gemini fails.
- `triage_rules.json` contains local keyword rules, guidance, cost estimates, and waste estimates.
- `templates/index.html` and `static/` implement the responsive form, scorecard, and browser-side impact display.
- `test_app.py` contains backend tests. Run them with:

  ```powershell
  py -m unittest
  ```

## Limitations and safety

- Local triage is keyword-based and can misclassify ambiguous or compound issues. Its default guidance is generic; do not treat it as a definitive safety assessment.
- Gemini output is schema-validated, but estimates and advice are still generated and may be inaccurate.
- Impact values are estimates and can be changed by the user; session storage is not an authoritative impact ledger.
- Cost figures are broad illustrative estimates in USD, not quotes. Waste avoided is a rough proxy, not a measured material footprint.
- Stop using items that are smoking, hot, leaking, sparking, or have a swollen battery. Avoid DIY work on hazardous or specialized equipment and contact qualified professionals or local hazardous-waste services.
