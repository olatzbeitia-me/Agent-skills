#!/usr/bin/env python3
"""Account prioritisation for account-based marketing: score target accounts on fit and engagement, then tier them.

Fit asks "should we want this account?" (industry, size, region, technology and similar firmographics).
Engagement asks "is this account showing interest now?" (intent data, website visits, engaged contacts,
event attendance). Putting the two scores side by side gives four tiers with different plays:

  Pursue now    high fit, high engagement   sales and marketing together, this month
  Warm up       high fit, low engagement    marketing builds awareness before sales calls
  Check fit     low fit, high engagement    interested, but qualify before investing
  Hold          low fit, low engagement     no proactive spend

Accounts with an open opportunity are kept out of prospecting tiers. The "Pursue now" tier is capped at
sales capacity; the overflow is labelled so nobody pretends 40 accounts can get one-to-few attention.

Optionally, exclusion rules screen out accounts that fail a deal-breaker agreed with sales (a region the
business does not serve, an existing customer, a competitor). A weighted score lets strength on one
criterion make up for weakness on another, which is right for preferences but wrong for deal-breakers, so
these accounts go to an "Excluded" tier whatever they score, take no Pursue now place, and are listed with
the reason and the tier they would otherwise have had. A blank value is never treated as a match.

Optionally, a buying group check flags Pursue now and Pursue next accounts whose engagement comes from
fewer people than the configured minimum. Business purchases are decided by groups, so interest from one
person is a lead to map the buying group, not a sign the account is ready for a sales push. The check flags;
it does not change tiers.

Optionally, a fit check scores past won and lost deals (--history) with the same fit model and reports
whether high-fit accounts actually won more often, how often a won account outscored a lost one, and the
win rate for each value of each fit criterion, and how many past deals each exclusion rule would have
removed. It tests the weights and rules; it does not change tiers.

Standard library only. Run:  python3 prioritise.py --accounts accounts.csv --config icp.json --out output/tiers
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

TIERS = ["Pursue now", "Pursue next (over capacity)", "Warm up", "Check fit", "Hold", "Excluded",
         "In sales cycle"]
PLAYS = {
    "Pursue now": "Joint sales and marketing plan per account: map the buying group, personalised outreach "
                  "from the account owner, tailored content or an invitation to a small event, and a weekly "
                  "check on progress.",
    "Pursue next (over capacity)": "Same profile as Pursue now, but beyond what sales can work properly this "
                                   "period. Keep them warm with targeted advertising and promote the strongest "
                                   "when a Pursue now account closes or stalls.",
    "Warm up": "Right accounts, not buying yet. Most accounts are out of the market at any one time, so this "
               "is the long-running programme: steady advertising and content to the whole buying group so the "
               "brand is familiar when they do enter the market. Hand to sales when engagement crosses the "
               "threshold.",
    "Check fit": "Showing interest but outside the ideal profile. Qualify quickly (one call or a short "
                 "form) before spending on them; route to the standard inbound process if they are not a fit.",
    "Hold": "No proactive spend. Leave in general nurture and re-score next period.",
    "Excluded": "Fails an exclusion rule agreed with sales, so no account-based effort however well it scores "
                "on the rest. Remove from target lists and advertising audiences.",
    "In sales cycle": "Already an open opportunity. Support the deal (content for the buying group, "
                      "references, executive involvement) rather than prospecting it.",
}


def load_config(path: Path) -> dict:
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    for key in ("fit", "engagement", "thresholds"):
        if key not in cfg:
            raise SystemExit(f"{path}: missing '{key}'")
    cfg.setdefault("pursue_now_capacity", None)
    cfg.setdefault("open_opportunity_column", "open_opportunity")
    cfg.setdefault("buying_group", None)
    bg = cfg["buying_group"]
    if bg is not None and ("column" not in bg or "min_engaged" not in bg):
        raise SystemExit(f"{path}: 'buying_group' needs 'column' and 'min_engaged'")
    cfg.setdefault("exclude", [])
    for rule in cfg["exclude"]:
        if "column" not in rule or "reason" not in rule or not any(k in rule for k in ("values", "below", "above")):
            raise SystemExit(f"{path}: each 'exclude' rule needs 'column', 'reason' and one of "
                             f"'values', 'below' or 'above'")
    return cfg


def load_accounts(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        rows = [dict(r) for r in csv.DictReader(f)]
    if not rows:
        raise SystemExit(f"{path}: no accounts")
    if "account" not in rows[0]:
        raise SystemExit(f"{path}: needs an 'account' column")
    return rows


def number(value) -> float | None:
    try:
        return float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def score_criterion(name: str, rule: dict, row: dict, issues: list) -> float:
    """Return a 0-1 score for one criterion. Missing data scores 0 and is reported."""
    column = rule.get("column", name)
    raw = row.get(column, "")
    if raw is None or str(raw).strip() == "":
        issues.append(f"missing {column}")
        return 0.0
    if "values" in rule:  # categorical
        value = str(raw).strip()
        if value in rule["values"]:
            return float(rule["values"][value])
        if rule.get("warn_unknown", False):
            issues.append(f"unrecognised {column} '{value}'")
        return float(rule.get("default", 0.0))
    if "bands" in rule:  # numeric bands: [low, high_or_null, score]
        x = number(raw)
        if x is None:
            issues.append(f"non-numeric {column}")
            return 0.0
        for low, high, s in rule["bands"]:
            if x >= low and (high is None or x <= high):
                return float(s)
        return 0.0
    if "max" in rule:  # numeric, capped and scaled to 0-1
        x = number(raw)
        if x is None:
            issues.append(f"non-numeric {column}")
            return 0.0
        return max(0.0, min(x / float(rule["max"]), 1.0))
    raise SystemExit(f"Criterion '{name}' needs 'values', 'bands' or 'max'")


def score_block(block: dict, row: dict, issues: list) -> tuple[float, dict]:
    total_weight = sum(float(rule["weight"]) for rule in block.values())
    parts = {}
    for name, rule in block.items():
        parts[name] = score_criterion(name, rule, row, issues) * float(rule["weight"])
    score = 100 * sum(parts.values()) / total_weight if total_weight else 0.0
    # share of the maximum available for each criterion, used to explain the score
    shares = {n: parts[n] / float(block[n]["weight"]) for n in parts}
    return score, shares


def truthy(value) -> bool:
    return str(value).strip().lower() in {"yes", "y", "true", "1"}


def explain(fit_shares: dict, eng_shares: dict, cfg: dict) -> str:
    def label(n, block):
        return cfg[block][n].get("label", n.replace("_", " "))
    strong_fit = [label(n, "fit") for n, s in sorted(fit_shares.items(), key=lambda x: -x[1]) if s >= 0.8][:2]
    weak_fit = [label(n, "fit") for n, s in sorted(fit_shares.items(), key=lambda x: x[1]) if s < 0.5][:1]
    top_eng = [label(n, "engagement") for n, s in sorted(eng_shares.items(), key=lambda x: -x[1]) if s >= 0.6][:2]
    bits = []
    if strong_fit:
        bits.append("fits on " + " and ".join(strong_fit))
    if weak_fit:
        bits.append("weaker on " + weak_fit[0])
    bits.append(("engaged via " + " and ".join(top_eng)) if top_eng else "little engagement")
    return "; ".join(bits)


def buying_group_note(row: dict, rule: dict | None) -> str:
    """Return a warning when engagement comes from fewer people than the agreed minimum, else ''."""
    if not rule:
        return ""
    minimum = int(rule["min_engaged"])
    engaged = number(row.get(rule["column"], ""))
    if engaged is None:
        return f"number of engaged people unknown; check before outreach (minimum {minimum})"
    if engaged < minimum:
        n = int(engaged)
        people = "person" if n == 1 else "people"
        return f"engagement from {n} {people}, below the minimum of {minimum}; map the buying group first"
    return ""


def exclusion_reasons(row: dict, rules: list[dict], issues: list | None = None) -> list[str]:
    """Return the reason for every exclusion rule the row fails.

    A rule matches on 'values' (case-insensitive) or on a number 'below' or 'above' a limit. A blank or
    non-numeric value is never a match: the rule could not be checked, so it is reported, not assumed.
    """
    reasons = []
    for rule in rules:
        column = rule["column"]
        raw = str(row.get(column, "") or "").strip()
        if raw == "":
            if issues is not None:
                issues.append(f"exclusion rule on {column} not checked (blank)")
            continue
        if "values" in rule and raw.lower() in {str(v).strip().lower() for v in rule["values"]}:
            reasons.append(f"{rule['reason']} ({column}: {raw})")
            continue
        if "below" in rule or "above" in rule:
            x = number(raw)
            if x is None:
                if issues is not None:
                    issues.append(f"exclusion rule on {column} not checked (not a number)")
                continue
            if "below" in rule and x < float(rule["below"]):
                reasons.append(f"{rule['reason']} ({column}: {raw}, under {rule['below']})")
            elif "above" in rule and x > float(rule["above"]):
                reasons.append(f"{rule['reason']} ({column}: {raw}, over {rule['above']})")
    return reasons


def prioritise(accounts: list[dict], cfg: dict) -> dict:
    t_fit, t_eng = cfg["thresholds"]["fit"], cfg["thresholds"]["engagement"]
    bg_rule = cfg.get("buying_group")
    rules = cfg.get("exclude") or []
    absent = [r["column"] for r in rules if r["column"] not in accounts[0]]
    if absent:
        raise SystemExit(f"Exclusion rules need these columns in the accounts file: {', '.join(absent)}")
    scored = []
    for row in accounts:
        issues: list[str] = []
        fit, fit_shares = score_block(cfg["fit"], row, issues)
        eng, eng_shares = score_block(cfg["engagement"], row, issues)
        excluded = exclusion_reasons(row, rules, issues)
        if fit >= t_fit and eng >= t_eng:
            tier = "Pursue now"
        elif fit >= t_fit:
            tier = "Warm up"
        elif eng >= t_eng:
            tier = "Check fit"
        else:
            tier = "Hold"
        would_be = tier
        if truthy(row.get(cfg["open_opportunity_column"], "")):
            tier, excluded = "In sales cycle", []  # a live deal gets deal support whatever the rules say
        elif excluded:
            tier = "Excluded"
        scored.append({"account": row["account"], "fit": round(fit, 1), "engagement": round(eng, 1),
                       "priority": round((fit + eng) / 2, 1), "tier": tier,
                       "why": explain(fit_shares, eng_shares, cfg), "data_issues": "; ".join(issues),
                       "buying_group": buying_group_note(row, bg_rule) if tier == "Pursue now" else "",
                       "excluded_because": "; ".join(excluded),
                       "would_be": would_be if excluded else ""})

    cap = cfg.get("pursue_now_capacity")
    pursue = sorted([a for a in scored if a["tier"] == "Pursue now"], key=lambda a: -a["priority"])
    if cap is not None and len(pursue) > cap:
        for a in pursue[cap:]:
            a["tier"] = "Pursue next (over capacity)"

    order = {t: i for i, t in enumerate(TIERS)}
    scored.sort(key=lambda a: (order[a["tier"]], -a["priority"]))
    counts = {t: sum(1 for a in scored if a["tier"] == t) for t in TIERS}
    return {"accounts": scored, "counts": counts, "thresholds": cfg["thresholds"], "capacity": cap,
            "buying_group_rule": bg_rule, "exclusion_rules": rules,
            "issues": [a for a in scored if a["data_issues"]],
            "thin_buying_group": [a for a in scored if a["buying_group"]]}


# ---------------------------------------------------------------------------------------------------------
# Fit check against past outcomes
# ---------------------------------------------------------------------------------------------------------

HISTORY_DEFAULTS = {"outcome_column": "outcome", "good": ["won"], "bad": ["lost"], "min_each": 40}


def history_rule(cfg: dict) -> dict:
    """Merge the optional 'history' block of the configuration with the defaults.

    min_each defaults to 40 because Microsoft Dynamics 365 will not train a predictive opportunity scoring
    model on fewer than 40 won and 40 lost opportunities; below that, the check is a sense check only.
    """
    rule = dict(HISTORY_DEFAULTS)
    rule.update(cfg.get("history") or {})
    rule["good"] = [str(v).strip().lower() for v in rule["good"]]
    rule["bad"] = [str(v).strip().lower() for v in rule["bad"]]
    return rule


def load_history(path: Path, rule: dict) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        rows = [dict(r) for r in csv.DictReader(f)]
    if not rows:
        raise SystemExit(f"{path}: no past deals")
    if rule["outcome_column"] not in rows[0]:
        raise SystemExit(f"{path}: needs an '{rule['outcome_column']}' column (set history.outcome_column to change)")
    return rows


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson score interval for a proportion (NIST/SEMATECH e-Handbook, section 7.2.4.1)."""
    if n == 0:
        return 0.0, 1.0
    p = successes / n
    centre = p + z * z / (2 * n)
    spread = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    denominator = 1 + z * z / n
    return max(0.0, (centre - spread) / denominator), min(1.0, (centre + spread) / denominator)


def ranking_check(won_scores: list[float], lost_scores: list[float]) -> float | None:
    """Share of (won, lost) pairs in which the won account has the higher fit score; ties count as half.

    This is the area under the curve that predictive scoring tools report: 0.5 is no better than chance,
    1.0 means every won account outscored every lost one. Computed from ranks, so it is fast on large files.
    """
    n_won, n_lost = len(won_scores), len(lost_scores)
    if not n_won or not n_lost:
        return None
    pooled = sorted([(s, 1) for s in won_scores] + [(s, 0) for s in lost_scores])
    rank_sum_won, i = 0.0, 0
    while i < len(pooled):
        j = i
        while j < len(pooled) and pooled[j][0] == pooled[i][0]:
            j += 1
        average_rank = (i + 1 + j) / 2  # ranks i+1..j share their average
        rank_sum_won += average_rank * sum(1 for k in range(i, j) if pooled[k][1] == 1)
        i = j
    return (rank_sum_won - n_won * (n_won + 1) / 2) / (n_won * n_lost)


def group_rate(wins: int, n: int) -> dict:
    low, high = wilson_interval(wins, n)
    return {"deals": n, "won": wins, "rate": wins / n if n else None, "low": low, "high": high}


def band_label(low, high) -> str:
    def fmt(x):
        return f"{x:,.0f}" if float(x).is_integer() else f"{x:,}"
    return f"{fmt(low)}+" if high is None else f"{fmt(low)} to {fmt(high)}"


def criterion_value(rule: dict, row: dict, column: str) -> tuple[str, float] | None:
    """Return (label, model score) for a categorical or banded criterion; None for 'max' criteria."""
    raw = row.get(column, "")
    if raw is None or str(raw).strip() == "":
        return "(missing)", 0.0
    if "values" in rule:
        value = str(raw).strip()
        return value, float(rule["values"].get(value, rule.get("default", 0.0)))
    if "bands" in rule:
        x = number(raw)
        if x is None:
            return "(not a number)", 0.0
        for low, high, s in rule["bands"]:
            if x >= low and (high is None or x <= high):
                return band_label(low, high), float(s)
        return "(outside all bands)", 0.0
    return None


def check_fit_history(history: list[dict], cfg: dict) -> dict:
    """Score past deals with the fit model and compare the scores with what actually happened."""
    rule = history_rule(cfg)
    t_fit = cfg["thresholds"]["fit"]
    deals, skipped, incomplete = [], 0, 0
    for row in history:
        outcome = str(row.get(rule["outcome_column"], "")).strip().lower()
        if outcome in rule["good"]:
            won = True
        elif outcome in rule["bad"]:
            won = False
        else:
            skipped += 1
            continue
        issues: list[str] = []
        fit, _ = score_block(cfg["fit"], row, issues)
        incomplete += bool(issues)
        deals.append({"row": row, "fit": fit, "won": won})

    won_scores = [d["fit"] for d in deals if d["won"]]
    lost_scores = [d["fit"] for d in deals if not d["won"]]
    high = [d for d in deals if d["fit"] >= t_fit]
    low = [d for d in deals if d["fit"] < t_fit]
    high_rate = group_rate(sum(d["won"] for d in high), len(high))
    low_rate = group_rate(sum(d["won"] for d in low), len(low))

    if not high or not low or not won_scores or not lost_scores:
        verdict = "cannot tell"
    elif high_rate["rate"] <= low_rate["rate"]:
        verdict = "does not separate"
    elif high_rate["low"] > low_rate["high"]:
        verdict = "separates"
    else:
        verdict = "could be chance"

    criteria = []
    for name, crit in cfg["fit"].items():
        column = crit.get("column", name)
        groups: dict[str, dict] = {}
        for d in deals:
            got = criterion_value(crit, d["row"], column)
            if got is None:
                break
            label, score = got
            g = groups.setdefault(label, {"score": score, "deals": 0, "won": 0})
            g["deals"] += 1
            g["won"] += d["won"]
        if not groups:
            continue
        rows = [dict(group_rate(g["won"], g["deals"]), value=label, score=g["score"])
                for label, g in groups.items()]
        rows.sort(key=lambda x: (-x["score"], -x["deals"], x["value"]))
        criteria.append({"criterion": crit.get("label", name.replace("_", " ")), "values": rows})

    # How many past deals each exclusion rule would have removed, and how many of those were won
    exclusions = []
    for ex in cfg.get("exclude") or []:
        if not history or ex["column"] not in history[0]:
            exclusions.append({"reason": ex["reason"], "column": ex["column"], "checked": False})
            continue
        removed = [d for d in deals if exclusion_reasons(d["row"], [ex])]
        exclusions.append(dict(group_rate(sum(d["won"] for d in removed), len(removed)),
                               reason=ex["reason"], column=ex["column"], checked=True))

    return {"rule": rule, "threshold": t_fit, "deals": len(deals), "won": len(won_scores),
            "lost": len(lost_scores), "skipped": skipped, "incomplete": incomplete,
            "high_fit": high_rate, "low_fit": low_rate,
            "wins_scored_high": (sum(d["won"] for d in high) / len(won_scores)) if won_scores else None,
            "ranking": ranking_check(won_scores, lost_scores),
            "enough_history": len(won_scores) >= rule["min_each"] and len(lost_scores) >= rule["min_each"],
            "verdict": verdict, "criteria": criteria, "exclusions": exclusions}


def pct(x: float | None) -> str:
    return "n/a" if x is None else f"{100 * x:.0f}%"


def render_history(h: dict) -> list[str]:
    good, bad = " or ".join(h["rule"]["good"]), " or ".join(h["rule"]["bad"])
    lines = ["## Fit check against past outcomes", "",
             f"{h['deals']} past deals scored with the same fit model: {h['won']} {good}, {h['lost']} {bad}."
             + (f" {h['skipped']} rows with another outcome were left out." if h["skipped"] else "")
             + (f" {h['incomplete']} had missing fit data, which scores zero and drags their fit down."
                if h["incomplete"] else ""), ""]
    if not h["enough_history"]:
        lines += [f"**Small history.** Fewer than {h['rule']['min_each']} {good} and {h['rule']['min_each']} "
                  f"{bad} deals. Treat what follows as a sense check of the weights, not proof.", ""]
    lines += [f"| Group | Deals | {good.capitalize()} | Rate | 95% range |", "|---|---:|---:|---:|---|"]
    for label, g in ((f"High fit ({h['threshold']} or more)", h["high_fit"]),
                     (f"Low fit (under {h['threshold']})", h["low_fit"])):
        lines.append(f"| {label} | {g['deals']} | {g['won']} | {pct(g['rate'])} | "
                     f"{pct(g['low'])} to {pct(g['high'])} |")
    lines.append("")
    verdicts = {
        "separates": "High-fit accounts won clearly more often, and the gap is wider than chance alone would "
                     "explain at this sample size. The weights are doing their job.",
        "could be chance": "High-fit accounts won more often, but the ranges overlap, so the gap could still be "
                           "chance. Use the list, and re-run this check as more deals close.",
        "does not separate": "High-fit accounts did not win more often than low-fit ones. Revisit the weights "
                             "with sales before relying on the fit ranking.",
        "cannot tell": "Not enough deals on both sides of the threshold to compare.",
    }
    lines.append(f"**Verdict:** {verdicts[h['verdict']]}")
    lines.append("")
    if h["ranking"] is not None:
        lines.append(f"- **Ranking check:** in {pct(h['ranking'])} of pairs of one {good} and one {bad} deal, "
                     f"the {good} account had the higher fit score. 50% is no better than a coin toss.")
    if h["wins_scored_high"] is not None:
        lines.append(f"- **Coverage:** {pct(h['wins_scored_high'])} of {good} deals would have scored as high "
                     f"fit. A low figure means the profile is excluding accounts that do buy.")
    lines.append("")
    if h["criteria"]:
        lines += ["### Each fit criterion", "",
                  f"Compare the score each value gets in the model with how often it was {good}. A value whose "
                  f"rate is out of line with its score is a candidate for reweighting; check the deal count and "
                  f"range first.", "",
                  "| Criterion | Value | Model score | Deals | Rate | 95% range |", "|---|---|---:|---:|---:|---|"]
        for c in h["criteria"]:
            for v in c["values"]:
                lines.append(f"| {c['criterion']} | {v['value']} | {v['score']:.1f} | {v['deals']} | "
                             f"{pct(v['rate'])} | {pct(v['low'])} to {pct(v['high'])} |")
        lines.append("")
    if h.get("exclusions"):
        lines += ["### Exclusion rules against past deals", "",
                  f"The past deals each exclusion rule would have removed. Any {good} deal here is an account "
                  f"that bought but would now be kept from sales; if there are several, confirm with sales that "
                  f"the rule is still a genuine deal-breaker and not a preference, which belongs in the weights.",
                  "", f"| Rule | Deals removed | {good.capitalize()} | Rate | 95% range |", "|---|---:|---:|---:|---|"]
        for e in h["exclusions"]:
            if not e["checked"]:
                lines.append(f"| {e['reason']} | not checked: no {e['column']} column in the history | | | |")
            elif e["deals"] == 0:
                lines.append(f"| {e['reason']} | 0 | 0 | n/a | n/a |")
            else:
                lines.append(f"| {e['reason']} | {e['deals']} | {e['won']} | {pct(e['rate'])} | "
                             f"{pct(e['low'])} to {pct(e['high'])} |")
        lines.append("")
    lines += ["Use each account's details as they were when the deal opened. A field that changed because of "
              "the deal, such as technology installed after purchase, will make the model look better than it "
              "is.", ""]
    return lines


def render_markdown(r: dict, title: str) -> str:
    lines = [f"# {title}", "",
             f"{len(r['accounts'])} accounts scored. Fit threshold {r['thresholds']['fit']}, engagement threshold "
             f"{r['thresholds']['engagement']}" + (f", Pursue now capped at {r['capacity']} accounts for sales capacity."
                                                   if r["capacity"] is not None else ".")
             + (f" Buying group check: at least {r['buying_group_rule']['min_engaged']} engaged people."
                if r.get("buying_group_rule") else "")
             + (f" Exclusion rules: {'; '.join(e['reason'] for e in r['exclusion_rules'])}."
                if r.get("exclusion_rules") else ""), "",
             "## Tiers", "", "| Tier | Accounts | Play |", "|---|---:|---|"]
    for t in TIERS:
        if r["counts"][t]:
            lines.append(f"| {t} | {r['counts'][t]} | {PLAYS[t]} |")
    lines.append("")

    def tier_table(t: str) -> None:
        group = [a for a in r["accounts"] if a["tier"] == t]
        if not group:
            return
        lines.extend([f"## {t}", "", "| Account | Fit | Engagement | Why |", "|---|---:|---:|---|"])
        for a in group:
            lines.append(f"| {a['account']} | {a['fit']:.0f} | {a['engagement']:.0f} | {a['why']} |")
        lines.append("")

    tier_table("Pursue now")
    tier_table("Pursue next (over capacity)")
    if r.get("thin_buying_group"):
        rule = r["buying_group_rule"]
        lines += ["## Buying group check", "",
                  f"Business purchases are decided by groups, not individuals. These accounts score as ready, but "
                  f"the engagement comes from fewer than {rule['min_engaged']} people. Before sales outreach, "
                  f"identify the other roles involved (for example budget holder, user, procurement) and widen "
                  f"engagement to more of the group.", ""]
        for a in r["thin_buying_group"]:
            lines.append(f"- **{a['account']}** ({a['tier']}): {a['buying_group']}")
        lines.append("")
    tier_table("Warm up")
    tier_table("Check fit")
    excluded = [a for a in r["accounts"] if a["tier"] == "Excluded"]
    if excluded:
        lines += ["## Excluded", "",
                  "These accounts fail an exclusion rule agreed with sales. A weighted score lets strength on one "
                  "criterion make up for weakness on another, so a deal-breaker is applied as a rule instead: no "
                  "score, however high, brings these accounts back. Keep them out of target lists and advertising "
                  "audiences. If several would otherwise be Pursue now or Warm up, check each rule is a genuine "
                  "deal-breaker rather than a preference.", "",
                  "| Account | Fit | Engagement | Would otherwise be | Excluded because |", "|---|---:|---:|---|---|"]
        for a in excluded:
            lines.append(f"| {a['account']} | {a['fit']:.0f} | {a['engagement']:.0f} | {a['would_be']} | "
                         f"{a['excluded_because']} |")
        lines.append("")
    if r["issues"]:
        lines += ["## Data to fix", "",
                  "Missing values score zero, so these accounts may be ranked too low:", ""]
        for a in r["issues"]:
            lines.append(f"- **{a['account']}**: {a['data_issues']}")
        lines.append("")
    if r.get("history"):
        lines += render_history(r["history"])
    lines += ["## How to read this", "",
              "- Scores are relative to the weights in the configuration, not probabilities. Change the weights "
              "and the order changes; agree them with sales before acting on the list.",
              "- Engagement decays. Re-score at least monthly, and promote or demote accounts on the new scores.",
              "- Most accounts are not buying at any one time, so a long Warm up list is normal. Judge that "
              "programme over quarters, not by this month's pipeline.", ""]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--accounts", required=True, type=Path, help="CSV with an 'account' column plus scoring columns")
    ap.add_argument("--config", required=True, type=Path, help="JSON scoring configuration (ideal customer profile)")
    ap.add_argument("--out", type=Path, help="Write <out>.md and <out>.csv (otherwise print the report)")
    ap.add_argument("--history", type=Path,
                    help="Optional CSV of past deals: the fit columns plus an outcome column (won/lost by default)")
    ap.add_argument("--title", default="Account prioritisation")
    args = ap.parse_args()
    cfg = load_config(args.config)
    result = prioritise(load_accounts(args.accounts), cfg)
    if args.history:
        result["history"] = check_fit_history(load_history(args.history, history_rule(cfg)), cfg)
    report = render_markdown(result, args.title)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.with_suffix(".md").write_text(report, encoding="utf-8")
        with open(args.out.with_suffix(".csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["account", "tier", "priority", "fit", "engagement", "why",
                                              "buying_group", "excluded_because", "data_issues"],
                               extrasaction="ignore")
            w.writeheader()
            w.writerows(result["accounts"])
        print(f"Wrote {args.out.with_suffix('.md')} and {args.out.with_suffix('.csv')}")
    else:
        print(report)


if __name__ == "__main__":
    main()
