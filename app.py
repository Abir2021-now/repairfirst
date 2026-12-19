import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request


BASE_DIR = Path(__file__).resolve().parent
RULES_PATH = BASE_DIR / "triage_rules.json"
load_dotenv(BASE_DIR / ".env")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024


def load_rules():
    with RULES_PATH.open(encoding="utf-8") as rules_file:
        return json.load(rules_file)


def classify_issue(issue, rules):
    normalized_issue = issue.casefold()
    for rule in rules["categories"]:
        if any(keyword in normalized_issue for keyword in rule["keywords"]):
            return rule
    return rules["default"]


def item_cost(item, rules):
    normalized_item = item.casefold()
    for name, cost in rules["item_costs"].items():
        if name != "other" and name in normalized_item:
            return cost
    return rules["item_costs"]["other"]


def gemini_suggestion(item, issue, category):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None

    prompt = (
        "Give one concise, safe repair triage suggestion (maximum 45 words). "
        "Do not claim certainty or recommend opening hazardous equipment. "
        f"Item: {item}\nIssue: {issue}\nLikely category: {category}"
    )
    try:
        response = requests.post(
            "https://generativelanguage.googleapis.com/v1beta/models/"
            "gemini-2.0-flash:generateContent",
            params={"key": api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=8,
        )
        response.raise_for_status()
        data = response.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        if text:
            return text[:500]
    except (requests.RequestException, KeyError, IndexError, TypeError, ValueError):
        app.logger.warning("Gemini suggestion unavailable; using local triage rules")
    return None


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/triage")
def triage():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="Send a JSON object with item and issue fields."), 400

    item = payload.get("item")
    issue = payload.get("issue")
    if not isinstance(item, str) or not item.strip():
        return jsonify(error="Enter the item you want to repair."), 400
    if not isinstance(issue, str) or not issue.strip():
        return jsonify(error="Describe the problem you are seeing."), 400
    item = item.strip()[:100]
    issue = issue.strip()[:1000]

    rules = load_rules()
    match = classify_issue(issue, rules)
    replacement_cost = item_cost(item, rules)
    suggestion = gemini_suggestion(item, issue, match["category"]) or match["suggestion"]
    repair_estimate = round(replacement_cost * (1 - match["repairability"] / 100))

    return jsonify(
        item=item,
        category=match["category"],
        severity=match["severity"],
        repairability=match["repairability"],
        suggestion=suggestion,
        estimated_repair_cost=repair_estimate,
        estimated_replacement_cost=replacement_cost,
        potential_savings=max(replacement_cost - repair_estimate, 0),
        impact={
            "estimated_waste_avoided_kg": round(replacement_cost / 100, 1),
            "note": "Illustrative estimate based on item value; actual material savings vary."
        },
    )


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
