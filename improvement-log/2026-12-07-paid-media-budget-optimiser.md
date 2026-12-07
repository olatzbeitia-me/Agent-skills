# 2026-12-07: paid-media-budget-optimiser

**Date:** 7 December 2026
**Agent:** [paid-media-budget-optimiser](../paid-media-budget-optimiser/)
**Why this agent:** No `improve/` pull requests were open. Every agent has been reviewed before, and this one's last review (24 November 2026) is the oldest.

## What changed

1. **A range on the predicted gain (model limitation fixed in code, with tests).** The report gave a single predicted gain, such as +2%, with no sign of how sure it was. The script now refits every campaign's curve on 1,000 resamples of its own weeks, scores the same recommended plan against each refitted set of curves, and reports the range that covers 90% of the results. The plan itself stays fixed, so the range answers one question: how sure can the history make us that this plan beats the current split? If the range includes no gain, the report says so, gives the share of resamples in which the plan did no better, and asks for the first step to be treated as a test. The "Before acting" section adds that the range only measures how much past weeks scatter, so the real uncertainty is at least that wide. New options: `--resamples` (default 1,000; 0 turns the range off) and `--seed` (default 0, so reruns match). 4 new tests cover a perfect history (the range collapses to the prediction), a noisy history (the range brackets the prediction and reruns with the same seed match), a history too noisy to show any gain (the report says so) and switching the range off. The example test now checks the range too.
2. **The example's +2% turns out not to be distinguishable from noise.** On the 12 weeks of fictional example data, the 90% range runs from -1% to +4%, and the plan did no better than the current split in 16% of resamples. The regenerated example report and the `README.md` excerpt now say this plainly. The recommended budgets themselves are unchanged.
3. **Reported versus caused conversions (new guardrail).** The curves are fitted on the conversions each platform reports, and the skill never said that some of those would have happened without the ads. `SKILL.md` now asks Claude to check whether a lift test has measured any campaign the plan moves, to say when a test found far fewer caused conversions than the platform reports, and otherwise to suggest a holdout test on the largest move. It also warns that a lift result is an average over the spend change it tested, not the cost of the next conversion, so it should question a move rather than replace the curve. The generated report carries a short version of the same point, and `README.md` lists it as a limit.

`SKILL.md` grows from 55 to 58 lines; the description gains one clause about the range (599 characters, within the 1,024 limit). All 16 tests pass. The 4 new tests and the extended example test fail against the previous script.

## Why

- Meridian's model results guide says its summaries use a 90% credible interval by default, and its budget optimiser takes a confidence level for the intervals it reports. The optimiser in this repository gave a point estimate only; 90% follows Meridian's default rather than an invented level.
- PyMC-Marketing's budget allocation risk assessment guide samples the outcome under the starting split and under the optimised one and compares the 2 distributions. It finds the optimised split has a higher average but a wider spread, and frames the choice as one of risk tolerance. The same comparison, made here by resampling, shows whether a small gain is worth acting on.
- Meta's Robyn documents `robyn_clusters()` as producing bootstrapped confidence intervals, so resampling is an accepted way to put a range on results in this field, and it needs nothing beyond the Python standard library.
- The 24 November review named this as the next model improvement to make ("Uncertainty ranges on the predicted gain").
- Google Ads Help describes Conversion Lift as measuring the conversions caused by ads by comparing people who saw them with a control group who did not, and reports the cost per incremental conversion. Platform-reported conversions make no such comparison.
- Meridian's calibration guide calls incrementality experiments "perhaps the strongest basis" for judging a channel, and warns that experiments and models often measure different things. PyMC-Marketing's lift test guide makes the specific point used in the new guardrail: an experiment measures an average return over the spend change it tested, while the curve gives the local return at a chosen spend.

## Considered and rejected

- **Accepting lift test results as an input and scaling each curve by them.** This would let a measured incremental share change the plan directly. Meridian's guide says there is no single formula for turning an experiment into a model input, and both Meridian and PyMC-Marketing warn about the mismatch between an experiment's average and the curve's marginal cost. A simple multiplier would hide those caveats, so the skill asks Claude to use lift results as a check instead. It is a candidate for a future review with a more careful method.
- **Optimising for a safer plan (for example, the best plan in the worst 5% of resamples).** PyMC-Marketing offers risk-adjusted objectives of this kind. It changes the method rather than reporting on it, and the reported range already lets the user judge the risk, so it was left out.
- **Resampling whole weeks across all campaigns together.** This would keep any shared weekly shocks between campaigns. Campaigns can have different weeks in the data, and the curves are fitted separately, so each campaign is resampled on its own. The report says the range is a floor, not the full uncertainty.
- **A 95% range.** PyMC-Marketing's guide plots 95% intervals, but Meridian's default is 90%. No source sets a standard for this decision, so the script follows Meridian and states the level in the report.
- **Carry-over (lagged) effects.** Still needs more history than 10 to 16 weeks per campaign and changes the method; left for a future review, as before.
- **Brand-search-specific claims about how many reported conversions are caused.** No source read in this run supports a figure, so the guardrail stays general.

## Noticed outside this agent

- Nothing new. The Robyn features page could not be read automatically in this run, so the Robyn citation uses the package's function reference instead.

## Sources

- Google Meridian, *Generate model results output* (90% credible interval by default): https://developers.google.com/meridian/docs/user-guide/generate-model-results-output
- Google Meridian, `BudgetOptimizer` API reference (`optimize` takes a confidence level): https://developers.google.com/meridian/reference/api/meridian/analysis/optimizer/BudgetOptimizer
- Google Meridian, *Calibrate treatment priors*: https://developers.google.com/meridian/docs/advanced-modeling/roi-priors-and-calibration
- PyMC-Marketing, *Budget Allocation Risk Assessment with PyMC-Marketing*: https://www.pymc-marketing.io/en/stable/notebooks/mmm/mmm_allocation_assessment.html
- PyMC-Marketing, *Lift Test Calibration*: https://pymc-marketing.readthedocs.io/en/stable/notebooks/mmm/mmm_lift_test.html
- Meta Robyn, `robyn_clusters` reference (CRAN package documentation): https://rdrr.io/cran/Robyn/man/robyn_clusters.html
- Google Ads Help, *About Conversion Lift* (read 7 December 2026): https://support.google.com/google-ads/answer/12003020?hl=en-GB
