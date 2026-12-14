# 2026-12-10: pipeline-forecast

**Date:** 10 December 2026
**Agent:** [pipeline-forecast](../pipeline-forecast/)
**Why this agent:** 2 `improve/` pull requests were open (paid-media-strategist and pardot-to-hubspot-migration), so those agents count as reviewed today. Of the rest, this agent's last review (28 November 2026) is the oldest.

## What changed

1. **A track record for the forecast (model limitation fixed in code, with tests).** The report gave a base forecast and a low to high range but never said how well the method had done before, so a reader could not tell whether 91% of target meant 91%. `scripts/forecast.py` now replays the method on every past month that has at least 3 earlier months behind it (up to the last 12). Each month is forecast exactly as the live quarter is, from up to `lookback_months` earlier months only, using the leads that month actually had, and compared with the pipeline that actually arrived. The report gains:
   - a **Track record** line under the headline, saying which way the method has missed and by how much overall;
   - a **Track record** section with a month-by-month table (forecast, actual, miss, and whether the actual landed inside the low to high range);
   - when the method missed the same way in at least 3 of every 4 tested months, a what-if total: the quarter if the months still to come miss by the same overall share, labelled as a sign of direction rather than a correction;
   - a note under the levers that they are sized on the base, so if the method keeps running high each stretch is a minimum.

   The size of the miss is total misses divided by total actual pipeline, so one small month cannot dominate and a month with no pipeline does not break the measure. Each month's miss uses the same basis as HubSpot's forecast error percentage. With fewer than 3 testable months, the report says the accuracy cannot be judged yet. 5 new tests cover an exact match on a steady history, a check that no month's forecast uses that month or later, a method that runs high on a falling rate (with the what-if arithmetic checked), too little history, and a month with no pipeline. The example test now checks the track record too. All 16 tests pass; the 6 new or extended tests fail against the previous script.
2. **The low scenario is no longer called a floor by default.** The report and `SKILL.md` both said the low scenario was a floor. On the fictional example, the actual came in below it in 2 of the 4 months that could be tested. The report now says so and drops the "floor" wording whenever a tested month fell below it, and `SKILL.md` tells Claude to call it a floor only when the track record supports that.
3. **Example regenerated, and the reading changes.** All existing figures are unchanged. The new section shows the method over-forecast each of the last 4 testable months (by 8% to 22%; 15% overall), because a median of 6 months lags a qualification rate that keeps falling. If that continues, the quarter would land at £4,631,589 (83% of target), close to the low scenario, with a gap of £968,411 rather than £524,916. `SKILL.md` now tells Claude to say how far to trust the forecast straight after the verdict, and to ask for 9 or more months of history when it exists. The `README.md` example, explanation and limits are updated. The skill description gains one clause (453 characters). `SKILL.md` is 67 lines.

## Why

- Meta's Prophet paper (Taylor and Letham, 2017) evaluates forecasts with "simulated historical forecasts": forecasts made at past cut-off dates so the results can be compared with what happened. It also recommends flagging large errors for an analyst to review, and warns that an abrupt change in the underlying process makes these error estimates close to useless. The new section follows that approach at monthly cut-offs, and the limits now say a change in stage definitions makes the track record no guide.
- Hyndman and Athanasopoulos's *Forecasting: Principles and Practice* says accuracy must be judged on data the method did not use, because errors on the fitting data are not a reliable guide. Its time series cross-validation builds each test forecast only from earlier observations and skips the earliest ones, where too little history makes forecasts unreliable. Hence the "earlier months only" rule and the 3-month minimum, which matches the live forecast's own minimum. The same section explains that percentage errors are undefined when the actual is zero and extreme near zero, which is why the overall miss is weighted by total actual pipeline.
- HubSpot's knowledge base (updated 29 May 2026) defines forecast error as the gap between actual and forecast as a share of actual, and accuracy as 1 minus that, floored at 0. Using the same basis means the figures line up with the accuracy view many revenue teams already look at.
- Gartner's 2020 press release on its State of Sales Operations survey found only 45% of sales leaders and sellers had high confidence in their organisation's forecast accuracy. It is dated, so it is used only as context for why a forecast should show its own record.
- The 28 November review named a backtest of the method's accuracy as worth a future review.

## Considered and rejected

- **Correcting the base forecast automatically by the measured bias.** This would change the headline figure on the strength of a few months. The Prophet paper notes that errors drift over time and become meaningless after a process change. The correction is therefore shown as a clearly labelled what-if beside the base, not applied to it.
- **Comparing the method against a simple baseline**, such as last month's rates. The Prophet paper recommends baseline comparisons. With 4 to 6 testable months, the difference between 2 methods would mostly be noise, and a second forecast in the report would confuse the headline. Worth a future review once longer histories are typical.
- **Averaging monthly percentage errors (the usual mean absolute percentage error).** Hyndman and Athanasopoulos set out its problems at or near zero; the weighted version avoids them and reads the same way. Scaled errors, which the book recommends for comparing across series, are harder to explain to a marketing audience and add nothing with a single series.
- **Testing whole quarters rather than months.** Typical histories of 9 to 12 months would give only 1 or 2 quarters to test. Monthly tests give more points, and a consistent monthly bias carries into the quarter.
- **Widening the low to high range to a stated confidence level.** Reporting how often actuals landed inside the range is the evidence-first step. Changing how the range is built is a separate change to the method.
- **Testing the lead plan's accuracy.** That needs a history of planned leads, which the inputs do not hold.

## Noticed outside this agent

- Nothing.

## Sources

- Sean J. Taylor and Benjamin Letham, *Forecasting at Scale* (Meta Prophet paper, 13 January 2017), sections 3.1 to 3.4: https://facebook.github.io/prophet/static/prophet_paper_20170113.pdf
- Rob J. Hyndman and George Athanasopoulos, *Forecasting: Principles and Practice* (2nd edition), section 3.4, *Evaluating forecast accuracy*: https://otexts.com/fpp2/accuracy.html
- HubSpot Knowledge Base, *Track the accuracy of forecasts* (updated 29 May 2026): https://knowledge.hubspot.com/forecast/track-the-accuracy-of-forecasts
- Gartner, press release on sales leaders' confidence in forecast accuracy, from its State of Sales Operations survey (12 February 2020): https://www.gartner.com/en/newsroom/press-releases/2020-02-12-gartner-says-less-than-50--of-sales-leaders-and-selle

The 3rd edition's section on time series cross-validation (https://otexts.com/fpp3/tscv.html) was also opened, but could not be read in full automatically, so the points above rest on the 2nd edition's text.
