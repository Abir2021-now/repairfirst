import unittest
from unittest.mock import patch

from app import app, validate_ai_result, match_local_rule, is_damaged_power_cable


class RepairFirstTestCase(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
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
        self.assertIn("Power off", data["steps"][0])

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
