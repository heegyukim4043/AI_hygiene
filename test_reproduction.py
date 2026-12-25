"""S23 denominator, selection, computation and rendering-input tests."""
from importlib.util import find_spec
import unittest

from analysis.tables import load
from analysis.snapshot import build
from figures.inputs import prepare
from stats import experiment, summary
from run import main


class TestPaths(unittest.TestCase):
    def setUp(self):
        self.tables = load()
        self.snapshot = build(self.tables)
        self.values = self.snapshot[2]

    def test_no_restricted_inputs_in_repository(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            main(["--private", str(experiment.DATA / "sample.zip")])

    def test_no_overwriting_sources(self):
        with self.assertRaisesRegex(ValueError, "build"):
            main(["--out", str(experiment.DATA)])

    def test_role_and_passage_denominators(self):
        roles, recovery = summary.descriptive(self.tables, self.values)
        self.assertEqual([(r["D_direct"], r["D_total"]) for r in roles], [(15, 26), (0, 3), (0, 20)])
        self.assertEqual((roles[2]["direct_accessible"], roles[2]["direct_held"]), (0, 3))
        self.assertEqual([r["total"] for r in recovery[:4]], [20, 25, 28, 42])
        self.assertEqual([r["flagged"] for r in recovery[:4]], [4, 9, 12, 13])
        self.assertEqual({r["signals_denominator"] for r in recovery}, {27})

    def test_unpooled_estimates(self):
        groups = summary.source_estimates(self.values)
        for rows, measure in zip(groups, ("OR", "PR", "OR")):
            self.assertEqual({row["measure"] for row in rows}, {measure})
            for row in rows:
                self.assertLessEqual(row["lower"], row["estimate"])
                self.assertLessEqual(row["estimate"], row["upper"])
                self.assertEqual(row["contains_one"], row["lower"] <= 1 <= row["upper"])

    def test_damaged_measurement_margin(self):
        self.tables["overlap"][0]["total"] += 1
        with self.assertRaises(ValueError):
            build(self.tables)

    def test_bad_group_inputs(self):
        rows = experiment.read_table("speed_groups")
        for damaged in (rows + rows[:1], rows[1:], [{**rows[0], "sd": "nan"}] + rows[1:]):
            with self.assertRaises(ValueError):
                experiment.calculate(damaged)


@unittest.skipUnless(find_spec("scipy"), "Install requirements.txt for distribution functions")
class TestExperiment(unittest.TestCase):
    def test_welch(self):
        intervals, _ = experiment.run()
        self.assertEqual(len(intervals), 4)
        self.assertEqual([row["contains_zero"] for row in intervals], [True, True, True, False])
        self.assertAlmostEqual(intervals[1]["difference"], 1.85)
        self.assertAlmostEqual(intervals[3]["difference"], 3.783333, places=5)
        self.assertEqual([row["n_automatic"] for row in intervals], [10, 10, 6, 6])

    def test_omnibus_is_not_the_pairwise_contrast(self):
        _, checks = experiment.run()
        self.assertEqual([r["n_total"] for r in checks], [31, 31, 27, 27])
        self.assertEqual([r["rounding_match"] for r in checks], [None, None, True, False])
        self.assertEqual((checks[3]["rounded_F"], checks[3]["reported_F"]), (4.96, 4.97))

    def test_plot_input_lineage(self):
        data = load()
        snapshot = build(data)
        stats = summary.run(data, snapshot[2])
        inputs = prepare(data, snapshot, stats)["values"]
        self.assertEqual(inputs["EXPERIMENT"], stats["S5_welch"])
        self.assertEqual(inputs["BY_EXPOSURE"], [["Perceived", 16, 25], ["Implemented", None, 2]])
        self.assertEqual(inputs["MISSED"]["recovered"], 9)


if __name__ == "__main__":
    unittest.main()
