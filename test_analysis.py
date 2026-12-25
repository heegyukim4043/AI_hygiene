import unittest

from replay import choose, eligible
from run import analyse, load


class TestSnapshot(unittest.TestCase):
    def test_selection_losses(self):
        result = analyse(load())
        self.assertEqual(result["direct_assignments"], [135, 40, 37])
        self.assertEqual(result["loss_outside_focus"], 95)
        self.assertEqual(result["loss_inside_focus"], 3)

    def test_measurement_overlap(self):
        result = analyse(load())
        self.assertEqual(result["added_health_only"], 9)
        self.assertEqual(result["added_safety"], 0)
        self.assertEqual(result["scale_evidence"], dict(
            group="specific", total=16, original=2, extra=7, widest=9, no_row=4, no_term=3))

    def test_duplicate_margin_fails(self):
        data = load()
        data["overlap"][0]["no_term"] += 1
        with self.assertRaises(ValueError):
            analyse(data)

    def test_assignment_hold_precedes_bypass(self):
        self.assertFalse(choose({"technology": "D", "held": "1"}, 0))
        self.assertTrue(choose({"technology": "D", "held": "0"}, 0))

    def test_title_match_and_outcome_rule(self):
        row = dict(title_hit="1", field_hit="0", safety_domain_and_word="0",
                   health_domain="1", emotional_exhaustion="0")
        self.assertFalse(eligible(row, "title_or_field", 0))
        self.assertTrue(eligible(row, "title_or_field", 1))
        self.assertFalse(eligible(row, "field_only", 3))


if __name__ == "__main__":
    unittest.main()
