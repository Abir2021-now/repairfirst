import unittest
from unittest.mock import patch
import app as app_module

from app import (
    app,
    validate_ai_result,
    match_local_rule,
    is_damaged_power_cable,
    assess_safety,
    gemini_error_message,
)


class RepairFirstTestCase(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        app_module._rate_limit_calls.clear()
        self.client = app.test_client()

    def test_missing_fields_return_400(self):
        response = self.client.post("/api/triage", json={})
        self.assertEqual(response.status_code, 400)
        self.assertIn("Please enter", response.get_json()["error"])

    def test_non_string_fields_return_400(self):
        response = self.client.post(
            "/api/triage",
            json={"item": 123, "issue": True},
        )
        self.assertEqual(response.status_code, 400)

    def test_array_payload_returns_400(self):
        response = self.client.post("/api/triage", json=[] )
        self.assertEqual(response.status_code, 400)

    def test_oversized_issue_returns_400(self):
        response = self.client.post(
            "/api/triage",
            json={"item": "clock", "issue": "x" * 1001},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("1000 characters", response.get_json()["error"])

    def test_unknown_item_uses_safe_offline_fallback(self):
        with patch("app.GEMINI_API_KEY", ""):
            response = self.client.post(
                "/api/triage",
                json={"item": "grandfather clock", "issue": "pendulum is stuck"},
            )

        data = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["source"], "offline_rules_default")
        self.assertEqual(data["verdict"], "Needs assessment")
        self.assertIsNone(data["estimated_repair_cost"])
        self.assertIsNone(data["estimated_new_cost"])
        self.assertIsNone(data["weight_saved_kg"])
        self.assertEqual(data["confidence"], "Low")

    def test_ambiguous_description_needs_assessment(self):
        result = match_local_rule("mystery appliance", "it stopped working")
        self.assertEqual(result["verdict"], "Needs assessment")
        self.assertEqual(result["confidence"], "Low")
        self.assertFalse(result["professional_assistance"])

    def test_unknown_item_does_not_call_gemini(self):
        with patch("app.GEMINI_API_KEY", "configured"):
            with patch("app.query_gemini") as gemini:
                response = self.client.post(
                    "/api/triage",
                    json={"item": "mystery appliance", "issue": "it stopped working"},
                )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["verdict"], "Needs assessment")
        self.assertFalse(gemini.called)

    def test_kettle_limescale_is_fix_not_generic_recycle(self):
        with patch("app.GEMINI_API_KEY", ""):
            response = self.client.post(
                "/api/triage",
                json={"item": "electric kettle", "issue": "heavy limescale and mineral buildup"},
            )
        data = response.get_json()
        self.assertEqual(data["verdict"], "Fix")
        self.assertEqual(data["confidence"], "High")
        self.assertFalse(data["professional_assistance"])

    def test_deterministic_hazards_override_ai(self):
        hazards = (
            ("charger", "frayed cable"),
            ("phone", "battery is swollen"),
            ("toaster", "there is a burning smell"),
            ("kettle", "it is smoking"),
            ("laptop", "sparks are coming from the plug"),
            ("laptop", "it is overheating badly"),
            ("phone", "fell in water and now sparks"),
        )
        for item, issue in hazards:
            with self.subTest(item=item, issue=issue):
                self.assertIsNotNone(assess_safety(item, issue))
                with patch("app.GEMINI_API_KEY", "configured"):
                    with patch("app.query_gemini") as gemini:
                        response = self.client.post(
                            "/api/triage",
                            json={"item": item, "issue": issue},
                        )
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.get_json()["professional_assistance"])
                self.assertFalse(gemini.called)

    def test_burning_and_fire_descriptions_are_hazards(self):
        for item, issue in (
            ("toaster", "I smell something burning"),
            ("hair dryer", "burning odor"),
            ("kettle", "smells like something is burning"),
            ("lamp", "there is an explicit fire risk"),
        ):
            with self.subTest(item=item, issue=issue):
                self.assertIsNotNone(assess_safety(item, issue))
                with patch("app.GEMINI_API_KEY", "configured"):
                    with patch("app.query_gemini") as gemini:
                        response = self.client.post(
                            "/api/triage",
                            json={"item": item, "issue": issue},
                        )
                self.assertEqual(response.status_code, 200)
                self.assertFalse(gemini.called)
                self.assertEqual(response.get_json()["safety_status"], "Hazard detected")

    def test_exposed_and_damaged_wiring_is_a_hazard(self):
        for item, issue in (
            ("lamp", "lamp wire is exposed"),
            ("appliance", "exposed wiring"),
            ("charger", "power plug has exposed wires"),
            ("charger", "wire insulation is peeling"),
            ("cable", "wire insulation is damaged"),
        ):
            with self.subTest(item=item, issue=issue):
                self.assertIsNotNone(assess_safety(item, issue))

    def test_loose_or_damaged_plugs_are_hazards(self):
        for item, issue in (
            ("phone charger", "charging plug is loose"),
            ("power cable", "the plug body is damaged"),
            ("extension lead", "loose electrical connection"),
        ):
            with self.subTest(item=item, issue=issue):
                self.assertIsNotNone(assess_safety(item, issue))

    def test_historical_and_negated_descriptions_are_uncertain(self):
        for item, issue in (
            ("phone", "battery was swollen last year"),
            ("kettle", "not smoking now"),
            ("cable", "the cable sparked previously"),
        ):
            with self.subTest(item=item, issue=issue):
                with patch("app.GEMINI_API_KEY", "configured"):
                    with patch("app.query_gemini") as gemini:
                        response = self.client.post(
                            "/api/triage",
                            json={"item": item, "issue": issue},
                        )
                data = response.get_json()
                self.assertEqual(response.status_code, 200)
                self.assertEqual(data["verdict"], "Needs assessment")
                self.assertEqual(data["confidence"], "Low")
                self.assertEqual(data["safety_status"], "Safety status unclear")
                self.assertTrue(data["professional_assistance"])
                self.assertFalse(gemini.called)

    def test_battery_and_overheating_descriptions_are_hazards(self):
        for item, issue in (
            ("phone", "battery is puffed"),
            ("laptop", "battery is damaged"),
            ("charger", "the charger is dangerously hot"),
            ("kettle", "excessive heat while heating"),
        ):
            with self.subTest(item=item, issue=issue):
                self.assertIsNotNone(assess_safety(item, issue))

    def test_ordinary_hot_description_is_not_everywhere_hazard(self):
        self.assertIsNone(assess_safety("coffee mug", "the mug is hot"))

    def test_wrong_content_type_returns_415(self):
        response = self.client.post(
            "/api/triage",
            data='{"item":"phone","issue":"broken"}',
            content_type="text/plain",
        )
        self.assertEqual(response.status_code, 415)

    def test_malformed_json_returns_400(self):
        response = self.client.post(
            "/api/triage",
            data='{"item":',
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("Malformed JSON", response.get_json()["error"])

    def test_oversized_request_returns_413(self):
        response = self.client.post(
            "/api/triage",
            data='{"item":"' + ("x" * 17000) + '","issue":"broken"}',
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 413)

    def test_api_timeout_falls_back_safely(self):
        app_module._rate_limit_calls.clear()
        with patch("app.GEMINI_API_KEY", "configured"):
            with patch("app.query_gemini", side_effect=TimeoutError("timeout")):
                response = self.client.post(
                    "/api/triage",
                    json={"item": "office chair", "issue": "one caster is cracked"},
                )
        self.assertEqual(response.status_code, 200)
        self.assertIn(response.get_json()["source"], ("offline_rules", "offline_rules_default"))

    def test_rate_limit_behavior(self):
        app_module._rate_limit_calls.clear()
        with patch("app.GEMINI_API_KEY", ""):
            for _ in range(app_module.RATE_LIMIT_MAX_REQUESTS):
                response = self.client.post(
                    "/api/triage",
                    json={"item": "office chair", "issue": "caster is cracked"},
                )
                self.assertEqual(response.status_code, 200)
            limited = self.client.post(
                "/api/triage",
                json={"item": "office chair", "issue": "caster is cracked"},
            )
        self.assertEqual(limited.status_code, 429)
        self.assertEqual(limited.headers["Retry-After"], str(app_module.RATE_LIMIT_WINDOW_SECONDS))

    def test_gemini_errors_return_stable_messages(self):
        timeout = TimeoutError("request timed out")
        quota = RuntimeError("quota exceeded, rate limit reached")
        auth = RuntimeError("invalid API key")
        self.assertIn("timed out", gemini_error_message(timeout))
        self.assertIn("rate limit", gemini_error_message(quota))
        self.assertIn("authentication", gemini_error_message(auth))

    def test_ai_result_schema_is_enforced(self):
        valid = {
            "verdict": "Fix",
            "difficulty": "Medium",
            "estimated_repair_cost": 10,
            "estimated_new_cost": 40,
            "weight_saved_kg": 1.2,
            "steps": ["one", "two", "three"],
            "disposal_note": "Recycle safely.",
            "professional_assistance": False,
        }
        self.assertEqual(validate_ai_result(valid)["verdict"], "Fix")

        assessment = dict(valid)
        assessment["verdict"] = "Needs assessment"
        assessment["estimated_repair_cost"] = None
        assessment["estimated_new_cost"] = None
        assessment["weight_saved_kg"] = None
        self.assertEqual(validate_ai_result(assessment)["verdict"], "Needs assessment")

        invalid_assessment = dict(assessment)
        invalid_assessment["estimated_repair_cost"] = 10
        with self.assertRaises(ValueError):
            validate_ai_result(invalid_assessment)

        invalid = dict(valid)
        invalid["verdict"] = "ThrowAway"
        with self.assertRaises(ValueError):
            validate_ai_result(invalid)

        invalid = dict(valid)
        invalid["estimated_repair_cost"] = -1
        with self.assertRaises(ValueError):
            validate_ai_result(invalid)

        invalid = dict(valid)
        invalid["professional_assistance"] = "yes"
        with self.assertRaises(ValueError):
            validate_ai_result(invalid)

        invalid = dict(valid)
        invalid["weight_saved_kg"] = float("nan")
        with self.assertRaises(ValueError):
            validate_ai_result(invalid)

        invalid = dict(valid)
        invalid["estimated_new_cost"] = 100001
        with self.assertRaises(ValueError):
            validate_ai_result(invalid)

        invalid = dict(valid)
        invalid["steps"] = ["x" * 501, "two", "three"]
        with self.assertRaises(ValueError):
            validate_ai_result(invalid)

        invalid = dict(valid)
        del invalid["disposal_note"]
        with self.assertRaises(ValueError):
            validate_ai_result(invalid)

    def test_malformed_ai_result_falls_back_in_api(self):
        with patch("app.GEMINI_API_KEY", "configured"):
            with patch("app.query_gemini", side_effect=ValueError("invalid Gemini JSON")):
                response = self.client.post(
                    "/api/triage",
                    json={"item": "charger", "issue": "cable is frayed"},
                )

        data = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["source"], "offline_rules")
        self.assertIn("professional_assistance", data)

    def test_compound_issue_scores_matching_rule(self):
        result = match_local_rule(
            "phone charger",
            "battery is swelling and charger cable is frayed",
        )
        self.assertIn(result["source"], ("offline_rules", "offline_rules_default"))
        self.assertTrue(result["professional_assistance"])

    def test_damaged_power_cable_is_replaced_not_patched(self):
        self.assertTrue(is_damaged_power_cable("USB-C charger", "frayed near the plug"))
        self.assertFalse(is_damaged_power_cable("Bluetooth headphones", "left side is quiet"))

        with patch("app.GEMINI_API_KEY", "configured"):
            with patch("app.query_gemini") as gemini:
                response = self.client.post(
                    "/api/triage",
                    json={
                        "item": "USB-C charger cable",
                        "issue": "Insulation is frayed near the plug",
                    },
                )

        data = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["verdict"], "Replace")
        self.assertEqual(data["weight_saved_kg"], 0)
        self.assertEqual(data["source"], "offline_rules")
        self.assertFalse(gemini.called)
        advice = " ".join(data["steps"]).lower()
        self.assertIn("stop using", advice)
        self.assertIn("do not patch", advice)
        self.assertNotIn("wrap frayed insulation", advice)

    def test_pilot_outcomes_are_not_stored_on_the_server(self):
        response = self.client.get("/api/impact")
        self.assertEqual(response.status_code, 404)
        response = self.client.post(
            "/api/impact",
            json={"items": 1, "money": 10, "weight": 1},
        )
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
