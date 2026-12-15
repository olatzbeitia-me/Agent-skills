import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import prioritise as pr  # noqa: E402

CFG = {
    "fit": {
        "industry": {"weight": 50, "values": {"Banking": 1.0, "Insurance": 0.5}, "default": 0.0},
        "employees": {"weight": 50, "bands": [[0, 999, 0.5], [1000, None, 1.0]]},
    },
    "engagement": {"intent_score": {"weight": 100, "max": 100}},
    "thresholds": {"fit": 70, "engagement": 50},
    "pursue_now_capacity": None,
    "open_opportunity_column": "open_opportunity",
}


def acc(name, industry="Banking", employees="5000", intent="80", open_opp="no"):
    return {"account": name, "industry": industry, "employees": employees, "intent_score": intent,
            "open_opportunity": open_opp}


class PrioritiseTests(unittest.TestCase):
    def tier_of(self, result, name):
        return next(a["tier"] for a in result["accounts"] if a["account"] == name)

    def test_four_quadrants(self):
        r = pr.prioritise([acc("A"), acc("B", intent="10"), acc("C", industry="Retail", intent="90"),
                           acc("D", industry="Retail", intent="5")], dict(CFG))
        self.assertEqual(self.tier_of(r, "A"), "Pursue now")
        self.assertEqual(self.tier_of(r, "B"), "Warm up")
        self.assertEqual(self.tier_of(r, "C"), "Check fit")
        self.assertEqual(self.tier_of(r, "D"), "Hold")

    def test_scores(self):
        r = pr.prioritise([acc("A", industry="Insurance", employees="500", intent="150")], dict(CFG))
        a = r["accounts"][0]
        self.assertEqual(a["fit"], 50.0)          # 0.5 x 50 + 0.5 x 50
        self.assertEqual(a["engagement"], 100.0)  # intent capped at max

    def test_open_opportunity_is_kept_out_of_prospecting(self):
        r = pr.prioritise([acc("A", open_opp="Yes")], dict(CFG))
        self.assertEqual(self.tier_of(r, "A"), "In sales cycle")

    def test_capacity_overflow(self):
        cfg = dict(CFG, pursue_now_capacity=2)
        r = pr.prioritise([acc("A", intent="90"), acc("B", intent="80"), acc("C", intent="70")], cfg)
        self.assertEqual(r["counts"]["Pursue now"], 2)
        self.assertEqual(self.tier_of(r, "C"), "Pursue next (over capacity)")

    def test_missing_data_is_reported_not_hidden(self):
        r = pr.prioritise([acc("A", employees="")], dict(CFG))
        self.assertIn("missing employees", r["accounts"][0]["data_issues"])

    def test_example_runs(self):
        ex = HERE.parent / "examples"
        r = pr.prioritise(pr.load_accounts(ex / "accounts.csv"), pr.load_config(ex / "icp.json"))
        self.assertEqual(len(r["accounts"]), 30)
        self.assertLessEqual(r["counts"]["Pursue now"], 4)
        # Velloway Bank reaches Pursue now on intent data and website visits, with 1 engaged contact
        self.assertEqual([a["account"] for a in r["thin_buying_group"]], ["Velloway Bank"])


BG_CFG = dict(CFG, buying_group={"column": "engaged_contacts", "min_engaged": 2})


def acc_bg(name, engaged, **kwargs):
    row = acc(name, **kwargs)
    row["engaged_contacts"] = engaged
    return row


class BuyingGroupTests(unittest.TestCase):
    def note_of(self, result, name):
        return next(a["buying_group"] for a in result["accounts"] if a["account"] == name)

    def test_single_person_engagement_is_flagged(self):
        r = pr.prioritise([acc_bg("A", "1"), acc_bg("B", "3")], dict(BG_CFG))
        self.assertIn("engagement from 1 person", self.note_of(r, "A"))
        self.assertEqual(self.note_of(r, "B"), "")
        self.assertEqual([a["account"] for a in r["thin_buying_group"]], ["A"])

    def test_flag_does_not_change_tiers(self):
        with_check = pr.prioritise([acc_bg("A", "0"), acc_bg("B", "0", intent="10")], dict(BG_CFG))
        without = pr.prioritise([acc_bg("A", "0"), acc_bg("B", "0", intent="10")], dict(CFG))
        self.assertEqual([(a["account"], a["tier"]) for a in with_check["accounts"]],
                         [(a["account"], a["tier"]) for a in without["accounts"]])

    def test_only_pursue_tiers_are_checked(self):
        # B is Warm up and C is Check fit: thin engagement there is expected, not a warning
        r = pr.prioritise([acc_bg("B", "0", intent="10"), acc_bg("C", "0", industry="Retail", intent="90")],
                          dict(BG_CFG))
        self.assertEqual(r["thin_buying_group"], [])

    def test_over_capacity_accounts_are_checked_too(self):
        cfg = dict(BG_CFG, pursue_now_capacity=1)
        r = pr.prioritise([acc_bg("A", "4", intent="90"), acc_bg("B", "1", intent="80")], cfg)
        self.assertEqual(r["accounts"][1]["tier"], "Pursue next (over capacity)")
        self.assertIn("map the buying group", self.note_of(r, "B"))

    def test_unknown_count_is_flagged_not_assumed(self):
        r = pr.prioritise([acc_bg("A", "")], dict(BG_CFG))
        self.assertIn("unknown", self.note_of(r, "A"))

    def test_check_is_off_unless_configured(self):
        r = pr.prioritise([acc_bg("A", "0")], dict(CFG, buying_group=None))
        self.assertEqual(r["thin_buying_group"], [])
        self.assertNotIn("Buying group check", pr.render_markdown(r, "t"))

    def test_report_lists_flagged_accounts(self):
        r = pr.prioritise([acc_bg("A", "1")], dict(BG_CFG))
        report = pr.render_markdown(r, "t")
        self.assertIn("## Buying group check", report)
        self.assertIn("- **A** (Pursue now): engagement from 1 person", report)

    def test_incomplete_rule_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "icp.json"
            path.write_text(json.dumps(dict(CFG, buying_group={"column": "engaged_contacts"})), encoding="utf-8")
            with self.assertRaises(SystemExit):
                pr.load_config(path)


EX_CFG = dict(CFG, exclude=[{"column": "region", "values": ["North America"], "reason": "region not served"}])


def acc_ex(name, region="UK and Ireland", **kwargs):
    row = acc(name, **kwargs)
    row["region"] = region
    return row


class ExclusionTests(unittest.TestCase):
    def row_of(self, result, name):
        return next(a for a in result["accounts"] if a["account"] == name)

    def test_a_high_score_does_not_outweigh_an_exclusion(self):
        # A scores 100 on fit and 80 on engagement, but is in a region the business does not serve
        r = pr.prioritise([acc_ex("A", region="North America"), acc_ex("B")], dict(EX_CFG))
        a = self.row_of(r, "A")
        self.assertEqual((a["fit"], a["tier"], a["would_be"]), (100.0, "Excluded", "Pursue now"))
        self.assertEqual(a["excluded_because"], "region not served (region: North America)")
        self.assertEqual(self.row_of(r, "B")["tier"], "Pursue now")
        self.assertEqual(self.row_of(r, "B")["excluded_because"], "")

    def test_excluded_accounts_take_no_pursue_now_place(self):
        cfg = dict(EX_CFG, pursue_now_capacity=1)
        r = pr.prioritise([acc_ex("A", region="North America", intent="95"), acc_ex("B", intent="60")], cfg)
        self.assertEqual(self.row_of(r, "B")["tier"], "Pursue now")
        self.assertEqual(r["counts"]["Pursue next (over capacity)"], 0)

    def test_values_match_whatever_the_case(self):
        r = pr.prioritise([acc_ex("A", region=" north america ")], dict(EX_CFG))
        self.assertEqual(r["accounts"][0]["tier"], "Excluded")

    def test_numeric_limits(self):
        cfg = dict(CFG, exclude=[{"column": "employees", "below": 50, "above": 100000,
                                  "reason": "outside the sizes we can serve"}])
        r = pr.prioritise([acc("Small", employees="30"), acc("Large", employees="250,000"),
                           acc("Edge", employees="50"), acc("Mid", employees="5000")], cfg)
        self.assertEqual(self.row_of(r, "Small")["excluded_because"],
                         "outside the sizes we can serve (employees: 30, under 50)")
        self.assertIn("over 100000", self.row_of(r, "Large")["excluded_because"])
        self.assertEqual(self.row_of(r, "Edge")["tier"], "Pursue now")  # the limit itself is allowed
        self.assertEqual(self.row_of(r, "Mid")["tier"], "Pursue now")

    def test_blank_value_is_reported_not_treated_as_a_match(self):
        r = pr.prioritise([acc_ex("A", region="")], dict(EX_CFG))
        a = r["accounts"][0]
        self.assertNotEqual(a["tier"], "Excluded")
        self.assertIn("exclusion rule on region not checked (blank)", a["data_issues"])

    def test_open_opportunity_takes_precedence(self):
        r = pr.prioritise([acc_ex("A", region="North America", open_opp="yes")], dict(EX_CFG))
        a = r["accounts"][0]
        self.assertEqual((a["tier"], a["excluded_because"]), ("In sales cycle", ""))

    def test_rule_column_must_exist_in_accounts(self):
        with self.assertRaises(SystemExit):
            pr.prioritise([acc("A")], dict(EX_CFG))  # no region column

    def test_incomplete_rule_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "icp.json"
            path.write_text(json.dumps(dict(CFG, exclude=[{"column": "region", "reason": "x"}])),
                            encoding="utf-8")
            with self.assertRaises(SystemExit):
                pr.load_config(path)

    def test_report_shows_reason_and_would_be_tier(self):
        r = pr.prioritise([acc_ex("A", region="North America", intent="10")], dict(EX_CFG))
        report = pr.render_markdown(r, "t")
        self.assertIn("## Excluded", report)
        self.assertIn("| A | 100 | 10 | Warm up | region not served (region: North America) |", report)
        self.assertIn("Exclusion rules: region not served.", report)

    def test_rules_are_off_unless_configured(self):
        r = pr.prioritise([acc_ex("A", region="North America")], dict(CFG))
        self.assertEqual(r["accounts"][0]["tier"], "Pursue now")
        self.assertNotIn("## Excluded", pr.render_markdown(r, "t"))

    def test_fit_check_counts_past_deals_each_rule_removes(self):
        history = [dict(past("A", "won"), region="North America"), dict(past("B", "lost"), region="North America"),
                   dict(past("C", "won"), region="DACH"), dict(past("D", "open"), region="North America")]
        h = pr.check_fit_history(history, dict(EX_CFG))
        e = h["exclusions"][0]
        self.assertEqual((e["checked"], e["deals"], e["won"]), (True, 2, 1))  # open deals are not counted
        self.assertIn("### Exclusion rules against past deals", "\n".join(pr.render_history(h)))

    def test_fit_check_notes_a_rule_it_cannot_check(self):
        h = pr.check_fit_history([past("A", "won")], dict(EX_CFG))  # history has no region column
        self.assertFalse(h["exclusions"][0]["checked"])
        self.assertIn("not checked: no region column", "\n".join(pr.render_history(h)))

    def test_example_excludes_the_region_not_served(self):
        ex = HERE.parent / "examples"
        cfg = pr.load_config(ex / "icp.json")
        r = pr.prioritise(pr.load_accounts(ex / "accounts.csv"), cfg)
        excluded = {a["account"]: a["would_be"] for a in r["accounts"] if a["tier"] == "Excluded"}
        self.assertEqual(excluded, {"Lanternfield Bank": "Warm up", "Fenmarch Fintech": "Warm up",
                                    "Norvane Re": "Hold"})
        # Mirelight Insurance is also in North America, but has an open opportunity
        self.assertEqual(self.row_of(r, "Mirelight Insurance")["tier"], "In sales cycle")
        h = pr.check_fit_history(pr.load_history(ex / "history.csv", pr.history_rule(cfg)), cfg)
        self.assertEqual((h["exclusions"][0]["deals"], h["exclusions"][0]["won"]), (6, 3))


def past(name, outcome, industry="Banking", employees="5000"):
    return {"account": name, "industry": industry, "employees": employees, "outcome": outcome}


class FitHistoryTests(unittest.TestCase):
    def test_wilson_interval_matches_published_values(self):
        low, high = pr.wilson_interval(5, 10)
        self.assertAlmostEqual(low, 0.2366, places=4)
        self.assertAlmostEqual(high, 0.7634, places=4)
        low, high = pr.wilson_interval(0, 10)
        self.assertEqual(low, 0.0)  # never negative, unlike the simple interval
        self.assertAlmostEqual(high, 0.2775, places=4)

    def test_ranking_check(self):
        self.assertEqual(pr.ranking_check([90, 80], [10, 20]), 1.0)
        self.assertEqual(pr.ranking_check([10, 20], [90, 80]), 0.0)
        self.assertEqual(pr.ranking_check([50, 50], [50, 50]), 0.5)   # ties count half
        self.assertAlmostEqual(pr.ranking_check([90, 30], [50, 10]), 0.75)  # 3 of 4 pairs
        self.assertIsNone(pr.ranking_check([90], []))

    def test_win_rates_split_at_fit_threshold(self):
        # Banking and 5000 employees scores 100 (high fit); Retail and 500 employees scores 25 (low fit)
        history = [past("A", "won"), past("B", "won"), past("C", "lost"),
                   past("D", "lost", industry="Retail", employees="500"),
                   past("E", "won", industry="Retail", employees="500")]
        h = pr.check_fit_history(history, dict(CFG))
        self.assertEqual((h["high_fit"]["deals"], h["high_fit"]["won"]), (3, 2))
        self.assertEqual((h["low_fit"]["deals"], h["low_fit"]["won"]), (2, 1))
        self.assertAlmostEqual(h["wins_scored_high"], 2 / 3)
        self.assertEqual(h["verdict"], "could be chance")

    def test_clear_separation_and_no_separation(self):
        good = [past(f"W{i}", "won") for i in range(40)] + \
               [past(f"L{i}", "lost", industry="Retail", employees="500") for i in range(40)]
        self.assertEqual(pr.check_fit_history(good, dict(CFG))["verdict"], "separates")
        bad = [past(f"W{i}", "lost") for i in range(40)] + \
              [past(f"L{i}", "won", industry="Retail", employees="500") for i in range(40)]
        self.assertEqual(pr.check_fit_history(bad, dict(CFG))["verdict"], "does not separate")

    def test_small_history_is_labelled_a_sense_check(self):
        h = pr.check_fit_history([past("A", "won"), past("B", "lost", industry="Retail")], dict(CFG))
        self.assertFalse(h["enough_history"])
        self.assertIn("**Small history.**", "\n".join(pr.render_history(h)))
        big = [past(f"W{i}", "won") for i in range(40)] + [past(f"L{i}", "lost") for i in range(40)]
        self.assertTrue(pr.check_fit_history(big, dict(CFG))["enough_history"])

    def test_other_outcomes_are_skipped_and_counted(self):
        h = pr.check_fit_history([past("A", "won"), past("B", "open"), past("C", "")], dict(CFG))
        self.assertEqual((h["deals"], h["skipped"]), (1, 2))

    def test_custom_outcome_labels(self):
        cfg = dict(CFG, history={"good": ["Renewed"], "bad": ["Churned"]})
        h = pr.check_fit_history([past("A", "renewed"), past("B", "churned"), past("C", "won")], cfg)
        self.assertEqual((h["won"], h["lost"], h["skipped"]), (1, 1, 1))
        self.assertIn("renewed", "\n".join(pr.render_history(h)))

    def test_each_criterion_value_shows_model_score_and_rate(self):
        history = [past("A", "won", industry="Insurance"), past("B", "lost", industry="Insurance"),
                   past("C", "won", employees="500"), past("D", "won", industry="")]
        h = pr.check_fit_history(history, dict(CFG))
        industry = next(c for c in h["criteria"] if c["criterion"] == "industry")
        rows = {v["value"]: v for v in industry["values"]}
        self.assertEqual((rows["Insurance"]["score"], rows["Insurance"]["deals"], rows["Insurance"]["rate"]),
                         (0.5, 2, 0.5))
        self.assertIn("(missing)", rows)
        size = next(c for c in h["criteria"] if c["criterion"] == "employees")
        self.assertEqual({v["value"] for v in size["values"]}, {"0 to 999", "1,000+"})
        self.assertEqual(h["incomplete"], 1)

    def test_max_criteria_are_left_out_of_the_breakdown(self):
        cfg = dict(CFG, fit={"intent_score": {"weight": 1, "max": 100}})
        history = [{"account": "A", "intent_score": "80", "outcome": "won"}]
        self.assertEqual(pr.check_fit_history(history, cfg)["criteria"], [])

    def test_history_does_not_change_tiers(self):
        accounts = [acc("A"), acc("B", intent="10"), acc("C", industry="Retail", intent="90")]
        before = pr.prioritise(accounts, dict(CFG))
        after = pr.prioritise(accounts, dict(CFG))
        after["history"] = pr.check_fit_history([past("X", "won")], dict(CFG))
        self.assertEqual(before["accounts"], after["accounts"])
        self.assertNotIn("Fit check", pr.render_markdown(before, "t"))
        self.assertIn("## Fit check against past outcomes", pr.render_markdown(after, "t"))

    def test_missing_outcome_column_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "history.csv"
            path.write_text("account,industry\nA,Banking\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                pr.load_history(path, pr.history_rule(CFG))

    def test_example_history_runs(self):
        ex = HERE.parent / "examples"
        cfg = pr.load_config(ex / "icp.json")
        h = pr.check_fit_history(pr.load_history(ex / "history.csv", pr.history_rule(cfg)), cfg)
        self.assertEqual((h["deals"], h["won"], h["lost"], h["skipped"]), (120, 42, 78, 3))
        self.assertTrue(h["enough_history"])
        self.assertEqual(h["verdict"], "could be chance")


if __name__ == "__main__":
    unittest.main()
