# Paid media budget reallocation

Across the 5 campaigns with readable history, moving budget without changing the total (£9,187 a week) is predicted to lift conversions from 99.2 to 101.7 a week (**+2%**), taking cost per conversion from £93 to £90.

**How sure is that?** Refitting every curve on 1,000 resamples of its own weeks and re-scoring the same plan, the change falls between -1% and +4% in 90% of resamples.

That range includes no gain at all (the plan did no better than the current split in 16% of resamples), so the history cannot yet show that this plan beats what you are doing now. Treat the first step as a test of the prediction, not as a result.

## Recommended weekly budgets

| Platform | Campaign | Now | Recommended | Change | Average cost per conversion | Cost of the next conversion: now → after |
|---|---|---:|---:|---:|---:|---|
| Microsoft Ads | Search: generic category terms | £539 | £689 | +28% | £91 | £98 → £99 |
| Google Ads | Search: brand | £1,451 | £1,751 | +21% | £39 | £135 → £154 |
| Google Ads | Search: generic category terms | £2,792 | £3,317 | +19% | £119 | £147 → £153 |
| Meta | Prospecting: lookalike audiences | £2,202 | £1,877 | -15% | £109 | £185 → £172 |
| LinkedIn | Lead gen forms: finance decision makers | £2,203 | £1,553 | -30% | £184 | £240 → £222 |

The last column is the one that matters: budget moves from where the next conversion is most expensive to where it is cheapest, until the two meet or a campaign reaches its limits (30% up or down, and no further than the lowest or highest weekly spend in its history).

**Stopped at the edge of its history.** Beyond the lowest and highest weekly spend a campaign has actually run at, the curve has no weeks to learn from, so a prediction there would be a guess:

- **Meta: Prospecting: lookalike audiences** stopped at £1,877 a week; the lowest weekly spend in its history is £1,860.

To learn whether a bigger move would pay, test a step past that edge for 2 weeks, keeping everything else fixed, then rerun with the new weeks added.

Check before increasing **Google Ads: Search: brand**: brand search is limited by how many people search for you. Look at Search lost impression share (budget): how often the ads were not shown because the budget was too low. If it is close to zero, budget is not what holds this campaign back, so the extra conversions the curve predicts are unlikely to appear, and the curve cannot see that.

## Held at current budget

The history cannot support a reliable recommendation for these campaigns:

- **Google Ads: Performance Max** (£1,200 a week): spend barely varied (0% week to week), so the curve cannot be read.

To make them readable, run a structured spend test: change the budget by about 20% for 2 weeks, then 20% the other way for 2 weeks, keeping everything else fixed.

## Possible waste

- **LinkedIn: Thought leader ads: awareness** (£768 a week): no conversions in the last 4 weeks. Check conversion tracking first; if tracking is sound, pause or rebuild it.

## Before acting

- Move budget in 2 steps and compare actual results with the prediction before taking the second. Judge each step over 2 weeks or 2 conversion cycles, whichever is longer, allowing for conversions that are reported late.
- The curves describe the past. Seasonality, new creative, bidding changes or a competitor's push can all change them. The range above cannot see any of that: it only measures how much the past weeks scatter, so the real uncertainty is at least that wide.
- Conversions are only comparable if every platform counts them the same way, with similar attribution windows. If one platform counts view-throughs and another does not, fix that first.
- These are the conversions each platform reports, which include some that would have happened without the ads. If a lift test has measured a campaign the plan moves, check the move against it; if none has, a holdout test on the largest move is the way to find out.
