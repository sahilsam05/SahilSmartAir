import unittest

from app.air_quality import assess_air_quality


def reading(**overrides):
    values = {
        "temperature": 21.0,
        "humidity": 45.0,
        "pressure": 1013.0,
        "gas_resistance": 120000.0,
        "tvoc": 0.2,
        "formaldehyde": 20,
        "co2": 500,
        "co2_type": 2,
    }
    values.update(overrides)
    return values


class AirQualityAssessmentTests(unittest.TestCase):
    def test_normal_sensor_values_produce_a_transparent_estimate(self):
        result = assess_air_quality(reading())

        self.assertEqual(result["score"], 100)
        self.assertEqual(result["status"], "Excellent")
        self.assertEqual(result["measurements"]["co2"]["measurement_type"], "estimated")
        self.assertIn("not an official", result["score_explanation"])

    def test_recommendations_name_the_measurement_that_triggered_them(self):
        result = assess_air_quality(
            reading(humidity=65, tvoc=0.4, formaldehyde=90, co2=1200)
        )

        self.assertEqual(
            {item["measurement"] for item in result["recommendations"]},
            {"humidity", "tvoc", "formaldehyde", "co2"},
        )
        self.assertEqual(result["measurements"]["formaldehyde"]["status"], "elevated")
        self.assertTrue(any("10-second reading" in item["message"] for item in result["warnings"]))

    def test_a_concerning_measurement_cannot_be_hidden_by_other_normal_values(self):
        result = assess_air_quality(reading(formaldehyde=120))

        self.assertEqual(result["measurements"]["formaldehyde"]["status"], "concerning")
        self.assertEqual(result["status"], "Moderate")
        self.assertLessEqual(result["score"], 74)

    def test_missing_and_unverified_sensor_values_are_not_scored_as_good(self):
        result = assess_air_quality(
            reading(tvoc=None, formaldehyde=None, co2_type=None)
        )

        self.assertTrue(result["coverage"]["limited"])
        self.assertEqual(result["measurements"]["tvoc"]["status"], "unavailable")
        self.assertEqual(result["measurements"]["co2"]["status"], "unverified")
        self.assertNotIn("co2", {item["measurement"] for item in result["recommendations"]})

        no_readings = assess_air_quality(reading(
            temperature=None,
            humidity=None,
            pressure=None,
            gas_resistance=None,
            tvoc=None,
            formaldehyde=None,
            co2=None,
            co2_type=None,
        ))
        self.assertIsNone(no_readings["score"])
        self.assertEqual(no_readings["status"], "Unavailable")

    def test_actual_co2_is_not_classified_using_eco2_bands(self):
        result = assess_air_quality(reading(co2=1800, co2_type=1))

        self.assertEqual(result["measurements"]["co2"]["status"], "not_assessed")
        self.assertNotIn("co2", {item["measurement"] for item in result["recommendations"]})

    def test_pressure_and_gas_resistance_do_not_drive_the_score(self):
        normal = assess_air_quality(reading())
        changed_context = assess_air_quality(
            reading(pressure=800, gas_resistance=1)
        )

        self.assertEqual(normal["score"], changed_context["score"])
        self.assertEqual(
            changed_context["measurements"]["gas_resistance"]["status"],
            "informational",
        )

    def test_historical_trends_require_two_sufficient_windows(self):
        insufficient = assess_air_quality(reading(), [reading()] * 9)
        self.assertFalse(insufficient["historical"]["available"])

        history = [
            reading(tvoc=0.4 if index < 5 else 0.2)
            for index in range(10)
        ]
        result = assess_air_quality(reading(), history)
        tvoc_trend = next(
            item for item in result["historical"]["trends"]
            if item["measurement"] == "tvoc"
        )
        self.assertTrue(result["historical"]["available"])
        self.assertEqual(tvoc_trend["direction"], "worsening")
        self.assertIn("tvoc", {
            item["measurement"] for item in result["historical"]["recurring_issues"]
        })


if __name__ == "__main__":
    unittest.main()
