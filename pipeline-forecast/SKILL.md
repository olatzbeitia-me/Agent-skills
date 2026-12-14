---
name: pipeline-forecast
description: Forecasts a quarter's marketing-sourced pipeline from funnel history, shows low, base and high scenarios, checks how far the same method has missed on recent months, sizes the gap to target, and tests which single lever could realistically close it. Use when asked whether marketing will hit its pipeline number, to build or explain a pipeline forecast, to plan what to change after a missed or at-risk target, or to prepare a quarterly business review.
---

# Pipeline forecast

Answer three questions, in this order: **Will we hit the number? If not, by how much do we miss? What is the most realistic way to close the gap?**

The maths lives in `scripts/forecast.py` (Python 3, standard library only). Your job is to get clean inputs, run it, and turn the output into a diagnosis and a decision, not to restate the tables.

## 1. Get the inputs

You need two files. Ask for what is missing; do not invent numbers.

**Funnel history** (`funnel.csv`), one row per month, at least 3 months before the quarter (6 is better), plus any months of the current quarter that have already happened. Ask for 9 or more if they exist: the script replays the method on every month that has 3 earlier months behind it, so longer history gives a track record worth reading.

```
month,leads,mqls,sqls,opportunities,pipeline_value
2026-04,2100,714,286,103,1957000
```

**Quarter plan** (`plan.json`): label, the quarter's months, the pipeline target, and planned leads for each month still to come.

```json
{"quarter_label": "Q4 2026", "quarter_months": ["2026-10","2026-11","2026-12"],
 "pipeline_target": 5600000, "planned_leads": {"2026-11": 2200, "2026-12": 1700},
 "lead_to_opportunity_days": 45, "as_of": "2026-11-01",
 "lookback_months": 6, "currency": "£"}
```

`lead_to_opportunity_days` is optional but ask for it whenever there is a gap: it is the median number of days from a lead being created to its opportunity being opened, across recent converted leads. Without it, the script cannot tell whether extra leads would arrive in time to count. In HubSpot, take the difference between the "Date entered" properties of the two lifecycle stages; in Salesforce, the gap between a converted lead's created date and its converted date. `as_of` (optional) is today's date if the quarter is already under way; it defaults to the first day of the months still to come.

If the user only has a CRM export, help them shape it into these columns first. Then confirm what the history counts before forecasting:

- **Stage definitions.** If what counts as a marketing qualified lead changed during the window, say the rates are not comparable.
- **One kind of opportunity.** New business, expansion and renewal opportunities convert at different rates and speeds. If the history mixes them, forecast each separately or limit it to new business.
- **Buying groups.** If several people from one buying group each count as a lead, lead-based rates look low, and extra leads from accounts already in the pipeline add few new opportunities. Say so when recommending more volume.

## 2. Run it

```bash
python3 scripts/forecast.py --history funnel.csv --plan plan.json --out output/forecast
```

This writes `output/forecast.md` (the report) and `output/forecast.json` (all numbers). Read both.

## 3. Write the answer

Lead with the verdict in one sentence: base forecast, share of target, gap in money.

Then say how far to trust it, from the **Track record**. Each tested month was forecast from earlier months only, so its miss is a genuine forecast error, measured as a share of actual pipeline (the basis HubSpot's forecast accuracy view uses). If the method ran consistently high, say so straight after the verdict and give the "if the months still to come run … as well" total beside the base: a figure that over-shot every recent month is not the likely outcome. If it was consistently low, say the base may be cautious. If fewer than 3 months could be tested, say the method's accuracy is unchecked and ask for longer history.

Then the diagnosis. Use the **warning signs** first: a falling conversion rate matters more than the gap, because it means the base forecast is generous and more volume will buy less pipeline. Say where to look for the cause (for example a channel bringing lower-quality leads, a change in qualification rules, or slower sales follow-up).

Then the recommendation. Start from the levers marked **Realistic**. If none closes the gap alone, propose a combination of smaller moves and show the arithmetic. If nothing realistic closes it, say so and recommend resetting the target with this evidence, rather than promising a stretch that recent months do not support.

Never recommend more leads without the timing check. If the report has a **Timing** line, use its cut-off date and pace. If the lever says **Too late for this quarter**, move the extra volume into next quarter's plan. If the plan had no `lead_to_opportunity_days`, ask for it before recommending more leads in the second half of a quarter.

End with what to watch weekly until quarter end (normally the falling rate and lead volume against plan).

## Rules

- Never fabricate history or targets. Every number in the answer must come from the user's data or the script output.
- Call the low scenario a floor only when the track record shows no tested month below it. If actuals have fallen below it, say how often and do not present it as the worst case.
- Name the model's limits when they apply (same-month ratios, late-quarter leads converting next quarter, the timing check using the median as a cut-off, a track record of only a few months, and a track record that tests conversion but not whether the lead plan is met). If stage definitions changed during the history, the track record is no guide either.
- Plain language: say "marketing qualified lead", not acronyms, unless the user uses them.
