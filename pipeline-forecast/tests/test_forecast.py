import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import forecast as fc  # noqa: E402

EXAMPLES = HERE.parent / "examples"


def steady_history(months=6, leads=1000):
    rows = []
    for i in range(months):
        rows.append({"month": f"2026-{i + 1:02d}", "leads": leads, "mqls": 300, "sqls": 120,
                     "opportunities": 60, "pipeline_value": 60 * 10000.0})
    return rows


class ForecastTests(unittest.TestCase):
    def test_steady_funnel_projects_exactly(self):
        plan = {"quarter_label": "Q3", "quarter_months": ["2026-07", "2026-08", "2026-09"],
                "pipeline_target": 1_800_000, "planned_leads": {"2026-07": 1000, "2026-08": 1000, "2026-09": 1000},
                "lookback_months": 6, "currency": "£"}
        r = fc.forecast(steady_history(), plan)
        # 3,000 leads x 30% x 40% x 50% x £10,000 = £1.8m, so exactly on target, all scenarios equal
        for name in ("low", "base", "high"):
            self.assertAlmostEqual(r["scenarios"][name]["total"], 1_800_000)
        self.assertAlmostEqual(r["gap_to_target"], 0)
        self.assertEqual(r["levers"], [])
        self.assertEqual(r["warnings"], [])

    def test_gap_levers_close_the_gap(self):
        plan = {"quarter_label": "Q3", "quarter_months": ["2026-07", "2026-08", "2026-09"],
                "pipeline_target": 2_160_000, "planned_leads": {"2026-07": 1000, "2026-08": 1000, "2026-09": 1000},
                "lookback_months": 6, "currency": "£"}
        r = fc.forecast(steady_history(), plan)
        self.assertAlmostEqual(r["gap_to_target"], 360_000)
        for lever in r["levers"]:
            self.assertAlmostEqual(lever["change"], 0.20)
            self.assertFalse(lever["achievable"])  # nothing in a flat history reaches +20%

    def test_actuals_count_towards_quarter(self):
        hist = steady_history(7)
        hist[6]["month"] = "2026-07"  # first quarter month already happened
        plan = {"quarter_label": "Q3", "quarter_months": ["2026-07", "2026-08", "2026-09"],
                "pipeline_target": 1_800_000, "planned_leads": {"2026-08": 1000, "2026-09": 1000},
                "lookback_months": 6, "currency": "£"}
        r = fc.forecast(hist, plan)
        self.assertEqual(r["months_with_actuals"], ["2026-07"])
        self.assertAlmostEqual(r["pipeline_to_date"], 600_000)
        self.assertAlmostEqual(r["scenarios"]["base"]["total"], 1_800_000)

    def test_falling_rate_is_flagged(self):
        hist = steady_history()
        for row in hist[3:]:
            row["sqls"] = 90  # marketing qualified to sales qualified drops from 40% to 30%
            row["opportunities"] = 45
            row["pipeline_value"] = 450_000.0
        plan = {"quarter_label": "Q3", "quarter_months": ["2026-07"], "pipeline_target": 1,
                "planned_leads": {"2026-07": 1000}}
        r = fc.forecast(hist, fc.load_plan(self._write(plan)))
        self.assertIn("mql_to_sql", [w["metric"] for w in r["warnings"]])

    def test_missing_planned_leads_is_an_error(self):
        plan = {"quarter_label": "Q3", "quarter_months": ["2026-07", "2026-08"], "pipeline_target": 1,
                "planned_leads": {"2026-07": 1000}}
        with self.assertRaises(SystemExit):
            fc.forecast(steady_history(), fc.load_plan(self._write(plan)))

    def _timing_case(self, **extra):
        # one strong month (1,500 leads, same rates) makes +20% leads look realistic on volume alone
        hist = steady_history()
        hist[2].update({"leads": 1500, "mqls": 450, "sqls": 180, "opportunities": 90, "pipeline_value": 900_000.0})
        plan = {"quarter_label": "Q3", "quarter_months": ["2026-07", "2026-08", "2026-09"],
                "pipeline_target": 2_160_000, "planned_leads": {"2026-07": 1000, "2026-08": 1000, "2026-09": 1000},
                "lookback_months": 6, "currency": "£", **extra}
        r = fc.forecast(hist, plan)
        return r, next(lv for lv in r["levers"] if lv["lever"] == "leads")

    def test_lead_lever_without_timing_is_unchanged(self):
        r, lead = self._timing_case()
        self.assertIsNone(lead["timing"])
        self.assertAlmostEqual(lead["needed_per_month"], 1200)
        self.assertTrue(lead["achievable"])  # 1,200 a month is below the best month of 1,500
        self.assertIn("Add `lead_to_opportunity_days`", fc.render_markdown(r))

    def test_lead_lever_timing_needs_a_faster_pace(self):
        # quarter ends 30 September; 61 days earlier is 31 July, so the 600 extra leads must all arrive in July
        r, lead = self._timing_case(lead_to_opportunity_days=61)
        t = lead["timing"]
        self.assertEqual(t["cutoff"], "2026-07-31")
        self.assertEqual(t["usable_days"], 31)
        self.assertAlmostEqual(t["extra_leads"], 600)
        self.assertEqual(t["peak_month"], "2026-07")
        self.assertAlmostEqual(t["peak_monthly_pace"], 1600)
        self.assertFalse(lead["achievable"])  # 1,600 a month is above the best month of 1,500
        report = fc.render_markdown(r)
        self.assertIn("a pace of 1,600 a month until 31 July 2026", report)
        self.assertIn("Beyond recent performance", report)

    def test_lead_lever_timing_can_still_be_realistic(self):
        # 31 days: cut-off 30 August, 61 usable days, so about 10 extra leads a day
        _, lead = self._timing_case(lead_to_opportunity_days=31)
        t = lead["timing"]
        self.assertEqual(t["cutoff"], "2026-08-30")
        self.assertEqual(t["usable_days"], 61)
        self.assertAlmostEqual(t["peak_monthly_pace"], 1000 + 600 / 61 * 31)
        self.assertTrue(lead["achievable"])

    def test_lead_lever_too_late(self):
        r, lead = self._timing_case(lead_to_opportunity_days=45, as_of="2026-08-20")
        # cut-off 16 August is before the as-of date, so no extra lead can convert in time
        self.assertTrue(lead["timing"]["too_late"])
        self.assertFalse(lead["achievable"])
        self.assertIn("Too late for this quarter", fc.render_markdown(r))

    def test_invalid_timing_fields_are_errors(self):
        base = {"quarter_label": "Q3", "quarter_months": ["2026-07"], "pipeline_target": 1,
                "planned_leads": {"2026-07": 1000}}
        for bad in ({"lead_to_opportunity_days": -5}, {"lead_to_opportunity_days": "45"},
                    {"as_of": "20/08/2026"}):
            with self.assertRaises(SystemExit):
                fc.load_plan(self._write({**base, **bad}))

    # ---------- track record (the method replayed on past months) ----------

    def _q4_plan(self, **extra):
        return {"quarter_label": "Q4", "quarter_months": ["2026-10", "2026-11", "2026-12"],
                "pipeline_target": 2_000_000, "planned_leads": {"2026-10": 1000, "2026-11": 1000, "2026-12": 1000},
                "lookback_months": 6, "currency": "£", **extra}

    def _falling_history(self):
        # marketing qualified to sales qualified slides from 40% to 29.3% over 9 months; everything else steady
        rows = []
        for i, sqls in enumerate([120, 116, 112, 108, 104, 100, 96, 92, 88]):
            rows.append({"month": f"2026-{i + 1:02d}", "leads": 1000, "mqls": 300, "sqls": sqls,
                         "opportunities": sqls // 2, "pipeline_value": (sqls // 2) * 10000.0})
        return rows

    def test_track_record_steady_history_matches_exactly(self):
        r = fc.forecast(steady_history(9), self._q4_plan())
        t = r["track_record"]
        self.assertEqual(t["tested"], 6)  # the first 3 months have too little history before them
        self.assertEqual([m["month"] for m in t["months"]][0], "2026-04")
        for m in t["months"]:
            self.assertAlmostEqual(m["error"], 0)
            self.assertEqual(m["direction"], "exact")
            self.assertEqual(m["position"], "inside")
        self.assertIsNone(t["consistent"])
        self.assertIsNone(t["if_bias_continues"])
        report = fc.render_markdown(r)
        self.assertIn("matched actual pipeline in each of the last 6 months", report)
        self.assertIn("no tested month came in below it, so treat it as a floor", report)

    def test_track_record_never_uses_the_month_itself_or_later(self):
        hist = steady_history(9)
        changed = [dict(row) for row in hist]
        # wreck the last month's conversion (but keep its leads): no earlier forecast may move, and its own
        # forecast may not move either, because it is built only from the months before it
        changed[-1].update({"mqls": 100, "sqls": 20, "opportunities": 5, "pipeline_value": 25_000.0})
        before = fc.backtest(hist, 6)["months"]
        after = fc.backtest(changed, 6)["months"]
        for a, b in zip(before, after):
            self.assertAlmostEqual(a["forecast"], b["forecast"])
        self.assertEqual(after[-1]["window"], ["2026-03", "2026-04", "2026-05", "2026-06", "2026-07", "2026-08"])
        self.assertGreater(after[-1]["error"], 10)  # forecast £600,000 against an actual of £25,000

    def test_track_record_flags_a_method_that_runs_high(self):
        hist = self._falling_history()
        r = fc.forecast(hist, self._q4_plan())
        t = r["track_record"]
        self.assertEqual(t["tested"], 6)
        self.assertEqual(t["high"], 6)
        self.assertEqual(t["consistent"], "high")
        forecasts = sum(m["forecast"] for m in t["months"])
        actuals = sum(row["pipeline_value"] for row in hist[3:])
        self.assertAlmostEqual(t["net_bias"], forecasts / actuals - 1)
        self.assertGreater(t["below_low"], 0)
        adj = t["if_bias_continues"]
        base = r["scenarios"]["base"]
        self.assertAlmostEqual(adj["total"], base["remaining_value"] / (1 + t["net_bias"]))
        self.assertLess(adj["total"], base["total"])
        self.assertGreater(adj["gap_to_target"], r["gap_to_target"])
        report = fc.render_markdown(r)
        self.assertIn("**Track record:** this method ran high in each of the last 6 months", report)
        self.assertIn("Do not treat it as a floor", report)
        self.assertIn("treat each stretch above as a minimum", report)

    def test_track_record_needs_enough_months(self):
        plan = {"quarter_label": "Q2", "quarter_months": ["2026-04", "2026-05", "2026-06"],
                "pipeline_target": 1_800_000, "planned_leads": {"2026-04": 1000, "2026-05": 1000, "2026-06": 1000}}
        r = fc.forecast(steady_history(3), fc.load_plan(self._write(plan)))
        self.assertEqual(r["track_record"]["tested"], 0)
        report = fc.render_markdown(r)
        self.assertIn("No month could be tested", report)
        self.assertNotIn("**Track record:**", report)
        self.assertIn("too little history to check", report)

        plan["quarter_months"] = ["2026-05", "2026-06"]
        plan["planned_leads"] = {"2026-05": 1000, "2026-06": 1000}
        r = fc.forecast(steady_history(4), fc.load_plan(self._write(plan)))
        self.assertEqual(r["track_record"]["tested"], 1)
        self.assertFalse(r["track_record"]["enough"])
        self.assertIn("Only 1 month could be tested", fc.render_markdown(r))

    def test_track_record_handles_a_month_with_no_pipeline(self):
        hist = steady_history(9)
        hist[5].update({"opportunities": 0, "pipeline_value": 0.0})
        r = fc.forecast(hist, self._q4_plan())
        zero = next(m for m in r["track_record"]["months"] if m["month"] == "2026-06")
        self.assertIsNone(zero["error"])
        self.assertEqual(zero["direction"], "high")
        self.assertIn("n/a (no actual pipeline)", fc.render_markdown(r))

    def test_example_runs(self):
        r = fc.forecast(fc.load_history(EXAMPLES / "funnel.csv"), fc.load_plan(EXAMPLES / "plan.json"))
        self.assertGreater(r["gap_to_target"], 0)
        report = fc.render_markdown(r)
        self.assertIn("## What it would take to close the gap", report)
        t = r["track_record"]
        self.assertEqual([m["month"] for m in t["months"]], ["2026-07", "2026-08", "2026-09", "2026-10"])
        self.assertEqual(t["consistent"], "high")
        self.assertEqual(t["below_low"], 2)
        self.assertAlmostEqual(t["net_bias"], 0.148, places=3)
        self.assertIn("Do not treat it as a floor", report)

    def _write(self, obj):
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
        json.dump(obj, f)
        f.close()
        return Path(f.name)


if __name__ == "__main__":
    unittest.main()
