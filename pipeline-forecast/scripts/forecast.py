#!/usr/bin/env python3
"""Pipeline forecast: will this quarter's marketing-sourced pipeline hit target, and if not, what closes the gap?

Reads monthly funnel history (leads, marketing qualified leads, sales qualified leads, opportunities,
pipeline value) and a quarter plan (target, planned leads for the months still to come). Produces:

  * a low / base / high forecast built from the conversion rates of recent months;
  * the size of any gap to target;
  * what each lever would have to do, on its own, to close that gap, checked against the best month
    actually achieved recently, so the answer separates realistic levers from wishful ones;
  * if the plan gives the typical days from lead to opportunity, a timing check on the lead volume
    lever: extra leads only help if they have time to become opportunities before the quarter ends;
  * warning signs where a conversion rate is falling;
  * a track record: the same method replayed on recent months, using only the months before each one,
    so the report shows how far the forecast has missed, in which direction, and how often the actual
    landed outside the low to high range.

Standard library only. Run:  python3 forecast.py --history funnel.csv --plan plan.json --out report
"""
from __future__ import annotations

import argparse
import calendar
import csv
import json
import statistics
from datetime import date, timedelta
from pathlib import Path

STAGES = ["leads", "mqls", "sqls", "opportunities"]
STAGE_LABELS = {
    "leads": "Leads",
    "mqls": "Marketing qualified leads",
    "sqls": "Sales qualified leads",
    "opportunities": "Opportunities",
}
RATES = [  # (key, from stage, to stage, plain-English label)
    ("lead_to_mql", "leads", "mqls", "Lead to marketing qualified lead"),
    ("mql_to_sql", "mqls", "sqls", "Marketing qualified to sales qualified"),
    ("sql_to_opp", "sqls", "opportunities", "Sales qualified lead to opportunity"),
]
VALUE_KEY = "value_per_opp"
LEVER_LABELS = {
    "leads": "More leads in the remaining months",
    "lead_to_mql": "Better lead to marketing qualified lead rate",
    "mql_to_sql": "Better marketing qualified to sales qualified rate",
    "sql_to_opp": "Better sales qualified lead to opportunity rate",
    VALUE_KEY: "Higher average opportunity value",
}
TREND_ALERT = 0.10  # flag a rate that fell more than 10% (relative) between the two halves of the window
MIN_WINDOW = 3  # months of earlier history needed to forecast a month, in the live forecast and the track record
BACKTEST_MAX_MONTHS = 12  # the track record replays at most this many of the most recent months
MIN_BACKTEST = 3  # fewer tested months than this is too few to judge the method
CONSISTENT_SHARE = 0.75  # "consistently high/low" means missing the same way in at least this share of months


# ---------- loading and validation ----------

def load_history(path: Path) -> list[dict]:
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for line_no, raw in enumerate(csv.DictReader(f), start=2):
            try:
                row = {"month": raw["month"].strip()}
                for key in STAGES:
                    row[key] = int(float(raw[key]))
                row["pipeline_value"] = float(raw["pipeline_value"])
            except (KeyError, ValueError) as exc:
                raise SystemExit(f"{path}, line {line_no}: missing or non-numeric value ({exc})")
            for a, b in zip(STAGES, STAGES[1:]):
                if row[b] > row[a]:
                    raise SystemExit(f"{path}, line {line_no}: {b} ({row[b]}) is larger than {a} ({row[a]})")
            rows.append(row)
    rows.sort(key=lambda r: r["month"])
    if len({r["month"] for r in rows}) != len(rows):
        raise SystemExit(f"{path}: duplicate months")
    return rows


def load_plan(path: Path) -> dict:
    plan = json.loads(Path(path).read_text(encoding="utf-8"))
    for key in ("quarter_label", "quarter_months", "pipeline_target", "planned_leads"):
        if key not in plan:
            raise SystemExit(f"{path}: missing '{key}'")
    plan.setdefault("lookback_months", 6)
    plan.setdefault("currency", "£")
    days = plan.get("lead_to_opportunity_days")
    if days is not None:
        if isinstance(days, bool) or not isinstance(days, (int, float)) or days < 0:
            raise SystemExit(f"{path}: 'lead_to_opportunity_days' must be a number of days, 0 or more")
    if plan.get("as_of") is not None:
        try:
            date.fromisoformat(plan["as_of"])
        except (TypeError, ValueError):
            raise SystemExit(f"{path}: 'as_of' must be a date written as YYYY-MM-DD")
    return plan


# ---------- maths ----------

def month_rates(row: dict) -> dict:
    rates = {}
    for key, a, b, _ in RATES:
        rates[key] = row[b] / row[a] if row[a] else 0.0
    rates[VALUE_KEY] = row["pipeline_value"] / row["opportunities"] if row["opportunities"] else 0.0
    return rates


def quantile(values: list[float], q: float) -> float:
    """Linear-interpolated quantile, q between 0 and 1."""
    s = sorted(values)
    if len(s) == 1:
        return s[0]
    pos = (len(s) - 1) * q
    lo, hi = int(pos), min(int(pos) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def rate_keys() -> list[str]:
    return [k for k, *_ in RATES] + [VALUE_KEY]


def scenario_rates(window: list[dict]) -> tuple[dict, dict]:
    """Low (25th percentile), base (median) and high (75th percentile) rates from a window of months."""
    per_month = [month_rates(r) for r in window]
    series = {k: [m[k] for m in per_month] for k in rate_keys()}
    rates = {
        "low": {k: quantile(series[k], 0.25) for k in series},
        "base": {k: statistics.median(series[k]) for k in series},
        "high": {k: quantile(series[k], 0.75) for k in series},
    }
    return rates, series


def backtest(history: list[dict], lookback: int, max_months: int = BACKTEST_MAX_MONTHS) -> dict:
    """Replay the method on past months to show how far, and which way, it has missed.

    Each month with at least MIN_WINDOW earlier months is forecast exactly as the live quarter is: rates from
    up to `lookback` earlier months only (nothing from that month or later), applied to the leads the month
    actually had. Comparing with the pipeline that actually arrived tests the conversion rates and opportunity
    value, not the lead plan. Errors are the miss as a share of actual pipeline, the same basis HubSpot uses
    for its forecast error percentage.
    """
    months = []
    for i, row in enumerate(history):
        window = history[max(0, i - lookback):i]
        if len(window) < MIN_WINDOW:
            continue
        rates, _ = scenario_rates(window)
        fc = {name: project(row["leads"], rates[name])["pipeline_value"] for name in ("low", "base", "high")}
        actual = row["pipeline_value"]
        diff = fc["base"] - actual
        if abs(diff) <= 1e-9 * max(1.0, abs(actual)):
            direction = "exact"
        else:
            direction = "high" if diff > 0 else "low"
        if actual < fc["low"] - 1e-9:
            position = "below low"
        elif actual > fc["high"] + 1e-9:
            position = "above high"
        else:
            position = "inside"
        months.append({"month": row["month"], "forecast": fc["base"], "low": fc["low"], "high": fc["high"],
                       "actual": actual, "error": diff / actual if actual else None, "direction": direction,
                       "position": position, "window": [r["month"] for r in window]})
    months = months[-max_months:]
    tested = len(months)
    result = {"tested": tested, "months": months, "enough": tested >= MIN_BACKTEST, "high": 0, "low": 0,
              "weighted_abs_error": None, "net_bias": None, "consistent": None, "below_low": 0, "above_high": 0}
    if not tested:
        return result
    result["high"] = sum(m["direction"] == "high" for m in months)
    result["low"] = sum(m["direction"] == "low" for m in months)
    result["below_low"] = sum(m["position"] == "below low" for m in months)
    result["above_high"] = sum(m["position"] == "above high" for m in months)
    total_actual = sum(m["actual"] for m in months)
    if total_actual > 0:
        # weighted so that one small month cannot dominate, which plain percentage errors allow
        result["weighted_abs_error"] = sum(abs(m["forecast"] - m["actual"]) for m in months) / total_actual
        result["net_bias"] = sum(m["forecast"] for m in months) / total_actual - 1
    if result["enough"]:
        for direction in ("high", "low"):
            if result[direction] >= CONSISTENT_SHARE * tested:
                result["consistent"] = direction
    return result


def project(leads: float, rates: dict) -> dict:
    """Push a volume of leads through the funnel with a given set of rates."""
    out = {"leads": leads}
    for key, a, b, _ in RATES:
        out[b] = out[a] * rates[key]
    out["pipeline_value"] = out["opportunities"] * rates[VALUE_KEY]
    return out


def month_bounds(month: str) -> tuple[date, date]:
    """First and last day of a 'YYYY-MM' month."""
    year, mon = (int(part) for part in month.split("-"))
    return date(year, mon, 1), date(year, mon, calendar.monthrange(year, mon)[1])


def lead_timing(plan: dict, remaining: list[str], extra_leads: float) -> dict | None:
    """Can extra leads still become opportunities before the quarter ends?

    Uses the median days from lead to opportunity as a cut-off: an extra lead counts only if it arrives
    at least that many days before the last day of the quarter. Extra leads can start arriving on the
    first day of the months still to come, or on 'as_of' if that is later. Returns None when the plan
    gives no lead_to_opportunity_days.
    """
    days = plan.get("lead_to_opportunity_days")
    if days is None or not remaining:
        return None
    quarter_end = month_bounds(plan["quarter_months"][-1])[1]
    cutoff = quarter_end - timedelta(days=int(round(days)))
    start = month_bounds(remaining[0])[0]
    if plan.get("as_of"):
        start = max(start, date.fromisoformat(plan["as_of"]))
    usable = {}
    for m in remaining:
        first, last = month_bounds(m)
        window_first, window_last = max(first, start), min(last, cutoff)
        usable[m] = max(0, (window_last - window_first).days + 1)
    usable_days = sum(usable.values())
    timing = {"lead_to_opportunity_days": days, "start": start.isoformat(), "cutoff": cutoff.isoformat(),
              "quarter_end": quarter_end.isoformat(), "usable_days": usable_days, "extra_leads": extra_leads,
              "too_late": usable_days == 0, "peak_monthly_pace": None, "peak_month": None}
    if usable_days:
        per_day = extra_leads / usable_days
        for m in remaining:
            if usable[m]:
                first, last = month_bounds(m)
                # the planned month plus the extra daily rate, expressed as a full month's pace so it can be
                # compared with the best month in the window
                pace = float(plan["planned_leads"][m]) + per_day * ((last - first).days + 1)
                if timing["peak_monthly_pace"] is None or pace > timing["peak_monthly_pace"]:
                    timing["peak_monthly_pace"], timing["peak_month"] = pace, m
    return timing


def forecast(history: list[dict], plan: dict) -> dict:
    quarter = plan["quarter_months"]
    actuals = [r for r in history if r["month"] in quarter]
    window = [r for r in history if r["month"] < quarter[0]][-plan["lookback_months"]:]
    if len(window) < MIN_WINDOW:
        raise SystemExit(f"Need at least {MIN_WINDOW} months of history before the quarter starts.")
    remaining = [m for m in quarter if m not in {r["month"] for r in actuals}]
    missing = [m for m in remaining if m not in plan["planned_leads"]]
    if missing:
        raise SystemExit(f"plan.json: planned_leads missing for {', '.join(missing)}")

    keys = rate_keys()
    rates_by_scenario, series = scenario_rates(window)
    planned = sum(float(plan["planned_leads"][m]) for m in remaining)
    to_date = sum(r["pipeline_value"] for r in actuals)
    target = float(plan["pipeline_target"])

    scenarios = {}
    for name, rates in rates_by_scenario.items():
        proj = project(planned, rates)
        total = to_date + proj["pipeline_value"]
        scenarios[name] = {"rates": rates, "funnel": proj, "remaining_value": proj["pipeline_value"],
                           "total": total, "vs_target": total / target if target else 0.0}

    base = scenarios["base"]
    gap = target - base["total"]
    levers = []
    if gap > 0 and base["remaining_value"] > 0:
        needed_multiplier = (target - to_date) / base["remaining_value"]
        best_month_leads = max(r["leads"] for r in window)
        for key in ["leads"] + keys:
            if key == "leads":
                current = planned
                needed = planned * needed_multiplier
                # compare monthly lead volume against the best month in the window
                per_month_needed = needed / len(remaining) if remaining else needed
                best = best_month_leads
                achievable = per_month_needed <= best
                # if conversion time is known, only extra leads arriving early enough can count this quarter
                timing = lead_timing(plan, remaining, needed - planned)
                if timing is not None:
                    achievable = (not timing["too_late"]) and timing["peak_monthly_pace"] <= best
                levers.append({"lever": key, "label": LEVER_LABELS[key], "current": current, "needed": needed,
                               "needed_per_month": per_month_needed, "best_recent": best,
                               "change": needed_multiplier - 1, "achievable": achievable, "timing": timing})
            else:
                current = base["rates"][key]
                needed = current * needed_multiplier
                best = max(series[key])
                levers.append({"lever": key, "label": LEVER_LABELS[key], "current": current, "needed": needed,
                               "best_recent": best, "change": needed_multiplier - 1,
                               "achievable": needed <= best})
        levers.sort(key=lambda x: (not x["achievable"], x["change"]))

    warnings = []
    half = len(window) // 2
    if half >= 2:
        for key in keys:
            early = statistics.mean(series[key][:half])
            late = statistics.mean(series[key][-half:])
            if early and (early - late) / early > TREND_ALERT:
                warnings.append({"metric": key, "earlier": early, "recent": late, "change": late / early - 1,
                                 "months": half})

    track = backtest([r for r in history if r["month"] <= quarter[-1]], plan["lookback_months"])
    if track["consistent"] and track["net_bias"] is not None and track["net_bias"] > -1:
        # what the quarter would total if the months still to come miss the same way, by the same overall share
        remaining_adjusted = base["remaining_value"] / (1 + track["net_bias"])
        total_adjusted = to_date + remaining_adjusted
        track["if_bias_continues"] = {"remaining_value": remaining_adjusted, "total": total_adjusted,
                                      "vs_target": total_adjusted / target if target else 0.0,
                                      "gap_to_target": target - total_adjusted}
    else:
        track["if_bias_continues"] = None
    return {
        "quarter": plan["quarter_label"], "currency": plan["currency"], "target": target,
        "months_with_actuals": [r["month"] for r in actuals], "months_remaining": remaining,
        "lookback": [r["month"] for r in window], "lookback_months": plan["lookback_months"],
        "pipeline_to_date": to_date, "planned_leads": planned,
        "scenarios": scenarios, "gap_to_target": gap, "levers": levers, "warnings": warnings,
        "series": series, "track_record": track,
    }


# ---------- report ----------

def money(x: float, cur: str) -> str:
    return f"{cur}{x:,.0f}"


def long_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}"


def month_name(month: str) -> str:
    return f"{date.fromisoformat(month + '-01'):%B %Y}"


def verdict(lever: dict) -> str:
    timing = lever.get("timing")
    if timing and timing["too_late"]:
        return "Too late for this quarter"
    return "Realistic" if lever["achievable"] else "Beyond recent performance"


def timing_note(lv: dict) -> str:
    t = lv["timing"]
    days = f"{t['lead_to_opportunity_days']:g}"
    if t["too_late"]:
        return (f"Timing: leads take a median of {days} days to become opportunities, so a lead would have to "
                f"arrive by {long_date(t['cutoff'])} to count this quarter. That date is before "
                f"{long_date(t['start'])}, so extra leads cannot close this quarter's gap. Plan them for next "
                "quarter and look at the conversion rates instead.")
    return (f"Timing: leads take a median of {days} days to become opportunities, so the extra "
            f"{t['extra_leads']:,.0f} leads have to arrive between {long_date(t['start'])} and "
            f"{long_date(t['cutoff'])} ({t['usable_days']} days) to count this quarter. That means running "
            f"{month_name(t['peak_month'])} at a pace of {t['peak_monthly_pace']:,.0f} "
            f"leads a month, against a best recent month of {lv['best_recent']:,.0f}. The median is used as a "
            "cut-off, so treat this as a guide to timing rather than an exact count.")


def fmt_value(key: str, x: float, cur: str) -> str:
    if key == VALUE_KEY:
        return money(x, cur)
    if key == "leads":
        return f"{x:,.0f}"
    return f"{x:.1%}"


def label(key: str) -> str:
    if key == VALUE_KEY:
        return "Average opportunity value"
    if key == "leads":
        return "Leads"
    return next(l for k, *_, l in RATES if k == key)


def track_summary(t: dict) -> str | None:
    """One sentence on which way, and how far, the method has missed. None when too few months were tested."""
    if not t["enough"] or t["net_bias"] is None:
        return None
    n = t["tested"]
    if t["high"] == t["low"] == 0:
        return f"matched actual pipeline in each of the last {n} months it could be tested on"
    if t["consistent"]:
        way = t["consistent"]
        more = "more" if t["net_bias"] > 0 else "less"
        how_often = f"in each of the last {n} months" if t[way] == n else f"in {t[way]} of the last {n} months"
        return (f"ran {way} {how_often} it could be tested on, forecasting "
                f"{abs(t['net_bias']):.0%} {more} pipeline than arrived")
    return (f"missed by {t['weighted_abs_error']:.0%} of actual pipeline across the last {n} months it could be "
            f"tested on, with no consistent direction ({t['high']} high, {t['low']} low)")


def render_track_record(r: dict) -> list[str]:
    t, cur = r["track_record"], r["currency"]
    lines = ["## Track record", ""]
    if not t["tested"]:
        return lines + [f"No month could be tested: each needs at least {MIN_WINDOW} earlier months of history. "
                        "Add earlier months to see how far this method has missed in the past.", ""]
    lines += [f"Each month below was forecast the way this quarter is: rates from up to {r['lookback_months']} "
              "earlier months only, applied to the leads that month actually had. So this tests the conversion "
              "rates and opportunity value, not the lead plan.", "",
              "| Month | Forecast | Actual | Miss | Actual against the low to high range |",
              "|---|---:|---:|---:|---|"]
    position_text = {"inside": "Inside", "below low": "Below the low scenario", "above high": "Above the high scenario"}
    for m in t["months"]:
        miss = f"{m['error']:+.0%}" if m["error"] is not None else "n/a (no actual pipeline)"
        lines.append(f"| {m['month']} | {money(m['forecast'], cur)} | {money(m['actual'], cur)} | {miss} | "
                     f"{position_text[m['position']]} |")
    lines.append("")
    n = t["tested"]
    if not t["enough"]:
        return lines + [f"Only {n} month{'s' if n != 1 else ''} could be tested; at least {MIN_BACKTEST} are needed "
                        "to judge the method. Add earlier months to the history.", ""]
    summary = track_summary(t)
    if summary:
        sentence = f"The method {summary}."
        if t["consistent"] and round(t["weighted_abs_error"], 2) != round(abs(t["net_bias"]), 2):
            sentence += (f" Ignoring direction, misses averaged {t['weighted_abs_error']:.0%} of actual pipeline "
                         "(total of the misses divided by total actual pipeline).")
        lines += [sentence, ""]
    inside = n - t["below_low"] - t["above_high"]
    range_note = f"The actual landed inside the low to high range in {inside} of {n} months"
    extras = []
    if t["below_low"]:
        extras.append(f"below the low scenario in {t['below_low']}")
    if t["above_high"]:
        extras.append(f"above the high scenario in {t['above_high']}")
    if len(extras) == 1:
        range_note += " and " + extras[0]
    elif extras:
        range_note += ", " + " and ".join(extras)
    lines.append(range_note + ".")
    adj = t.get("if_bias_continues")
    if adj:
        way = "high" if t["net_bias"] > 0 else "low"
        result = (f"a gap of {money(adj['gap_to_target'], cur)}" if adj["gap_to_target"] > 0
                  else f"headroom of {money(-adj['gap_to_target'], cur)}")
        lines += ["", f"If the months still to come run {abs(t['net_bias']):.0%} {way} as well, the quarter would "
                  f"total {money(adj['total'], cur)} ({adj['vs_target']:.0%} of target), {result}. "
                  f"{n} months is a small sample, so read this as a sign of direction rather than a precise "
                  "correction."]
    lines.append("")
    return lines


def render_markdown(r: dict) -> str:
    cur = r["currency"]
    base = r["scenarios"]["base"]
    t = r["track_record"]
    lines = [f"# Pipeline forecast: {r['quarter']}", ""]
    status = "on track" if r["gap_to_target"] <= 0 else "short of target"
    lines += [
        f"**Target:** {money(r['target'], cur)}  ",
        f"**Base forecast:** {money(base['total'], cur)} ({base['vs_target']:.0%} of target, {status})  ",
    ]
    gap_line = (f"**Gap to close:** {money(r['gap_to_target'], cur)}" if r["gap_to_target"] > 0
                else f"**Headroom:** {money(-r['gap_to_target'], cur)}")
    summary = track_summary(t)
    if summary:
        lines += [gap_line + "  ", f"**Track record:** this method {summary}."]
    else:
        lines.append(gap_line)
    lines += ["", f"Pipeline created so far this quarter ({', '.join(r['months_with_actuals']) or 'none yet'}): "
              f"{money(r['pipeline_to_date'], cur)}. Months still to come: {', '.join(r['months_remaining'])}, "
              f"with {r['planned_leads']:,.0f} leads planned.", ""]

    lines += ["## Scenarios", "",
              "| Scenario | Rates used | Pipeline still to come | Quarter total | Share of target |",
              "|---|---|---:|---:|---:|"]
    desc = {"low": "25th percentile of recent months", "base": "median of recent months",
            "high": "75th percentile of recent months"}
    for name in ("low", "base", "high"):
        s = r["scenarios"][name]
        lines.append(f"| {name.title()} | {desc[name]} | {money(s['remaining_value'], cur)} | "
                     f"{money(s['total'], cur)} | {s['vs_target']:.0%} |")
    lines.append("")
    if t["below_low"]:
        lines.append(f"The low scenario puts every rate at a weak-month level at once, yet in {t['below_low']} of "
                     f"{t['tested']} tested months the actual came in below it (see Track record). Do not treat "
                     "it as a floor.")
    elif t["enough"]:
        lines.append("The low scenario puts every rate at a weak-month level at once, and no tested month came in "
                     "below it, so treat it as a floor rather than a likely outcome.")
    else:
        lines.append("The low scenario puts every rate at a weak-month level at once, so it is usually a floor "
                     "rather than a likely outcome. There is too little history to check that it has held.")
    lines.append("")
    lines += render_track_record(r)

    lines += ["## How the base forecast is built", "",
              f"Rates come from {len(r['lookback'])} months of history ({r['lookback'][0]} to {r['lookback'][-1]}).", "",
              "| Step | Volume | Rate used | Range in recent months |", "|---|---:|---:|---|"]
    f = base["funnel"]
    lines.append(f"| Leads planned | {f['leads']:,.0f} | | |")
    for key, a, b, lab in RATES:
        lo, hi = min(r["series"][key]), max(r["series"][key])
        lines.append(f"| {STAGE_LABELS[b]} | {f[b]:,.0f} | {base['rates'][key]:.1%} | {lo:.1%} to {hi:.1%} |")
    lo, hi = min(r["series"][VALUE_KEY]), max(r["series"][VALUE_KEY])
    lines.append(f"| Pipeline value | {money(f['pipeline_value'], cur)} | {money(base['rates'][VALUE_KEY], cur)} "
                 f"per opportunity | {money(lo, cur)} to {money(hi, cur)} |")
    lines.append("")

    if r["levers"]:
        lines += ["## What it would take to close the gap", "",
                  "Each row is one lever on its own, with everything else at the base rate. "
                  "\"Realistic\" means the level needed has been reached in at least one recent month.", "",
                  "| Lever | Now | Needed | Best recent month | Verdict |", "|---|---:|---:|---:|---|"]
        for lv in r["levers"]:
            key = lv["lever"]
            if key == "leads":
                now = f"{lv['current']:,.0f} total"
                t = lv.get("timing")
                if t and t["too_late"]:
                    pace = f"would need to arrive by {long_date(t['cutoff'])}"
                elif t:
                    pace = f"a pace of {t['peak_monthly_pace']:,.0f} a month until {long_date(t['cutoff'])}"
                else:
                    pace = f"{lv['needed_per_month']:,.0f} a month"
                needed = f"{lv['needed']:,.0f} total ({pace})"
                best = f"{lv['best_recent']:,.0f} in a month"
            else:
                now, needed, best = (fmt_value(key, lv[k], cur) for k in ("current", "needed", "best_recent"))
            lines.append(f"| {lv['label']} | {now} | {needed} (+{lv['change']:.0%}) | {best} | {verdict(lv)} |")
        realistic = [lv for lv in r["levers"] if lv["achievable"]]
        lines.append("")
        adj = r["track_record"].get("if_bias_continues")
        if adj and adj["gap_to_target"] > r["gap_to_target"]:
            lines += [f"These levers are sized on the base forecast. If the method keeps running high, the gap is "
                      f"nearer {money(adj['gap_to_target'], cur)}, so treat each stretch above as a minimum.", ""]
        lead_lever = next((lv for lv in r["levers"] if lv["lever"] == "leads"), None)
        if lead_lever and lead_lever.get("timing"):
            lines += [timing_note(lead_lever), ""]
        if realistic:
            lines.append(f"Start with: **{realistic[0]['label'].lower()}**. It needs the smallest stretch that "
                         "recent months show is possible. Combining two smaller moves is usually easier than one big one.")
        else:
            lines.append("No single lever closes the gap within recent performance. Either combine levers, "
                         "or reset the target with the evidence above.")
        lines.append("")

    if r["warnings"]:
        lines += ["## Warning signs", ""]
        for w in r["warnings"]:
            lines.append(f"- **{label(w['metric'])}** fell from {fmt_value(w['metric'], w['earlier'], cur)} to "
                         f"{fmt_value(w['metric'], w['recent'], cur)} ({w['change']:.0%}), comparing the first and "
                         f"last {w['months']} months of the window. If it keeps falling, the base forecast is too high.")
        lines += ["", "Find the cause before adding volume: extra leads at a falling conversion rate buy less "
                  "pipeline than this forecast assumes.", ""]

    lines += ["## Assumptions and limits", "",
              "- Rates are same-month ratios (for example, this month's opportunities divided by this month's sales "
              "qualified leads). That works when lead volume is steady; if volume swings sharply, use cohort data.",
              "- Leads created in the last weeks of the quarter often turn into opportunities after it ends, so the "
              "final month's contribution is optimistic.",
              "- The forecast is only as good as the stage definitions behind the numbers. If the definition of a "
              "qualified lead changed during the window, the rates are not comparable, and the track record is "
              "not a guide either.",
              "- The track record uses each month's actual leads, so it says nothing about whether the lead plan "
              f"will be met. It covers at most the last {BACKTEST_MAX_MONTHS} testable months."]
    if r["levers"] and not any(lv.get("timing") for lv in r["levers"]):
        lines.append("- The lead volume lever assumes extra leads have time to become opportunities before the "
                     "quarter ends. Add `lead_to_opportunity_days` to the plan to check this.")
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--history", required=True, type=Path, help="CSV: month,leads,mqls,sqls,opportunities,pipeline_value")
    ap.add_argument("--plan", required=True, type=Path, help="JSON quarter plan")
    ap.add_argument("--out", type=Path, help="Write <out>.md and <out>.json (otherwise print the report)")
    args = ap.parse_args()
    result = forecast(load_history(args.history), load_plan(args.plan))
    report = render_markdown(result)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.with_suffix(".md").write_text(report, encoding="utf-8")
        args.out.with_suffix(".json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(f"Wrote {args.out.with_suffix('.md')} and {args.out.with_suffix('.json')}")
    else:
        print(report)


if __name__ == "__main__":
    main()
