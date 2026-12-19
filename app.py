import json
import os
from pathlib import Path
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()

app = Flask(__name__)

# Load local fallback rules once at startup
RULES_PATH = Path(__file__).parent / "triage_rules.json"
with open(RULES_PATH, "r", encoding="utf-8") as f:
    TRIAGE_RULES = json.load(f)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = "gemini-2.5-flash"


def match_local_rule(item: str, issue: str) -> dict:
    """Keyword fallback against triage_rules.json when AI is unavailable."""
    combined = f"{item} {issue}".lower()
    best_match = None
    best_score = 0

    for rule in TRIAGE_RULES:
        score = sum(1 for kw in rule["keywords"] if kw in combined)
        if score > best_score:
            best_score = score
            best_match = rule

    if best_match:
        return {
            "verdict": best_match["verdict"],
            "difficulty": best_match["difficulty"],
            "estimated_repair_cost": best_match["estimated_repair_cost"],
            "estimated_new_cost": best_match["estimated_new_cost"],
            "weight_saved_kg": best_match["weight_saved_kg"],
            "steps": best_match["steps"],
            "disposal_note": best_match["disposal_note"],
            "source": "offline_rules",
        }

    # Generic safe fallback if no keywords match
    return {
        "verdict": "Fix",
        "difficulty": "Medium",
        "estimated_repair_cost": 10,
        "estimated_new_cost": 35,
        "weight_saved_kg": 0.5,
        "steps": [
            "Power off and unplug the item before inspecting for loose screws, dust, or debris.",
            "Search for the exact model number + issue on iFixit or YouTube for a quick teardown guide.",
            "Check if a local repair shop can quote a fix before buying a replacement.",
        ],
        "disposal_note": "If unrepairable, separate removable batteries and recycle electronic parts at an e-waste drop-off.",
        "source": "offline_rules_default",
    }


def query_gemini(item: str, issue: str) -> dict:
    """Call Gemini free tier and return a strict JSON scorecard."""
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=GEMINI_API_KEY)

    prompt = f"""
You are RepairFirst, a practical waste-prevention assistant.
A user has a broken item and wants to know whether to Fix, Recycle (e-waste/disposal), or Replace it.

Item: {item}
Issue: {issue}

Respond ONLY with valid JSON matching these exact keys:
- "verdict": one of "Fix", "Recycle", or "Replace"
- "difficulty": one of "Easy", "Medium", or "Hard"
- "estimated_repair_cost": number (USD, e.g. 5)
- "estimated_new_cost": number (USD, e.g. 30)
- "weight_saved_kg": number (estimated kg diverted from landfill if repaired/recycled, e.g. 0.4)
- "steps": array of 3 to 4 concise, actionable, safety-first steps
- "disposal_note": one short sentence on how to safely recycle or dispose of it if unrepairable
"""

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2,
        ),
    )

    data = json.loads(response.text)
    data["source"] = "gemini_ai"
    return data


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/triage", methods=["POST"])
def triage():
    payload = request.get_json(silent=True) or {}
    item = (payload.get("item") or "").strip()
    issue = (payload.get("issue") or "").strip()

    if not item or not issue:
        return jsonify({"error": "Please enter both an item name and the issue."}), 400

    # Try Gemini free tier first; seamlessly fall back to local JSON rules
    if GEMINI_API_KEY:
        try:
            result = query_gemini(item, issue)
            return jsonify(result)
        except Exception as e:
            app.logger.warning(f"Gemini API failed, falling back to local rules: {e}")

    result = match_local_rule(item, issue)
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
