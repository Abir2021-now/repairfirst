# RepairFirst

RepairFirst focuses on **upstream waste prevention**: helping people assess whether everyday broken items can be safely repaired before they are discarded or become e-waste. This complements downstream recycling and sorting approaches by intervening before disposal.It is a Flask app for first-pass repair triage. It uses local keyword rules and illustrative cost estimates, with optional Gemini-generated guidance. Triage responses include recommended steps, disposal guidance, and whether professional assistance is recommended. A browser-local pilot log counts successful triage checks and voluntary self-reported outcomes; it does not collect item descriptions or personal details.

RepairFirst is informational only. It is not a substitute for a qualified repair professional, manufacturer instructions, or local hazardous-waste guidance.

## Run locally

1. Create and activate a virtual environment.
2. Install dependencies:

   ```powershell
   py -m pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env`. Set `GEMINI_API_KEY` to enable Gemini suggestions; leave it blank to use local rules. Keep `.env` private and never commit API keys.
4. Start the development server:

   ```powershell
   py app.py
   ```

5. Open <http://127.0.0.1:5000>.

The app uses the `gemini-3.5-flash-lite` model. If Gemini is unavailable or returns an invalid response, the app logs the failure and falls back to local rules. Debug mode is off by default; set `FLASK_DEBUG=1` only for local development. Use a production WSGI server for deployment.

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
- `weight_saved_kg`, a rough model/rule estimate that is not verified impact
- `steps` and `disposal_note`
- `professional_assistance`: whether professional or hazardous-waste handling is recommended
- `source`: `gemini_ai`, `offline_rules`, or `offline_rules_default`

Missing, incorrectly typed, blank, or overlong fields return `400` with an `error` message.

Pilot outcomes are saved only in the current browser's `localStorage`. The user can export an anonymous aggregate CSV or clear local pilot data. Item names and issue descriptions are not stored in the pilot log, and outcomes are not sent to the server. Browser-local data is not shared across participants or devices; for a small in-person pilot, use the same browser/device or aggregate results manually.

## Architecture

- `app.py` serves the interface and triage API, validates request fields and Gemini results, and falls back to local rules if Gemini fails.
- `triage_rules.json` contains local keyword rules, guidance, cost estimates, and waste estimates.
- `templates/index.html` and `static/` implement the responsive form, scorecard, and local pilot outcome log.
- `test_app.py` contains backend tests. Run them with:

  ```powershell
  py -m unittest
  ```

## Limitations and safety

- Local triage is keyword-based and can misclassify ambiguous or compound issues. Its default guidance is generic; do not treat it as a definitive safety assessment.
- Gemini output is schema-validated, but estimates and advice are still generated and may be inaccurate.
- Pilot outcomes are self-reported, stored locally, and not independently verified. They are not a representative or authoritative impact ledger.
- Cost figures are broad illustrative estimates in USD, not local quotes. Do not claim estimated kilograms as measured waste diversion.
- Stop using items that are smoking, hot, leaking, sparking, or have a swollen battery. Avoid DIY work on hazardous or specialized equipment and contact qualified professionals or local hazardous-waste services.


