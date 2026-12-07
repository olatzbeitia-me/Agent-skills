---
name: paid-media-budget-optimiser
description: Reallocates a fixed weekly paid media budget across campaigns and platforms using marginal cost per conversion (what the next pound buys) rather than average cost, fitted from weekly spend and conversion history. Flags campaigns whose history is too thin or flat to trust, and spend with no recent conversions, and puts a range on the predicted gain so noise is not mistaken for a result. Use when asked where to move paid media budget, whether to scale or cut a campaign, why a cheap-looking campaign should not get more money, or to plan a budget shift across Google, Microsoft, Meta and LinkedIn.
---

# Paid media budget optimiser

Answer: **if the total budget stays the same, where should each pound go next week?**

The modelling lives in `scripts/optimise.py` (Python 3, standard library only). Your job is to get comparable data, run it, sense-check what the model cannot see, and give a staged plan.

## 1. Get comparable data

Weekly rows, ideally 10 to 16 weeks per campaign:

```
week,platform,campaign,spend,conversions
2026-08-17,Google Ads,Search: brand,1612.40,40
```

Before running, confirm with the user:
- **The same conversion on every platform** (for example a qualified demo request, not "lead" on one and "page view" on another), with similar attribution windows. If one platform counts view-through conversions and another does not, fix that first or the comparison is meaningless.
- **No major structural change mid-window** (new bidding strategy, tracking break, campaign restructure). If there was one, start the history after it.

## 2. Run it

```bash
python3 scripts/optimise.py --data weekly.csv --out output/plan
```

Useful options: `--max-change 0.2` for a more cautious plan, `--reallocate-waste` to move budget out of campaigns with no recent conversions, `--currency €`.

The plan never takes a campaign below the lowest or above the highest weekly spend in its history, because the curve is only known inside that range; the documentation for Google's Meridian, Meta's Robyn and PyMC-Marketing all cautions that response curves are least reliable outside the spend they were fitted on. Campaigns stopped at that edge are listed with a test to extend it. `--allow-extrapolation` lifts the limit; use it only if the user accepts that predictions beyond the range are guesses, and say so in the answer.

The report also gives a range for the predicted gain: every curve is refitted on 1,000 resamples of its own weeks and the same plan is scored again, and the range covers 90% of the results (Meridian's default for its credible intervals). PyMC-Marketing's risk assessment guide compares the spread of outcomes under the current and optimised split for the same reason: a higher expected outcome can come with more risk. `--seed` makes reruns match; `--resamples 0` turns the range off.

## 3. Sense-check what the model cannot see

The curves only know spend and conversions. Before recommending, check:
- **Search increases, brand above all**: limited by how many people search. Ask for Search lost impression share (budget) over the last 4 weeks, or the equivalent in Microsoft Advertising: how often the ads were not shown because the budget was too low. If it is close to zero, budget is not the constraint and the predicted gain is unlikely to appear; Search lost impression share (rank) shows whether Ad Rank is the constraint instead.
- **Audience size**: a LinkedIn or Meta audience can be exhausted. Ask for frequency; if it is already high, more budget means seeing the same people more often.
- **Automated bidding**: on Google Ads, budget changes take effect in the next auction and do not trigger a "Learning" status; only a new bid strategy, campaigns or keywords added to or removed from it, or a changed conversion goal does. Smart Bidding still needs 1 to 2 conversion cycles to settle after a change. For Meta, LinkedIn and Microsoft Advertising, check the platform's current help pages before a large move rather than assuming. The plan caps and stages changes because the curves are estimates, not because of learning.
- **Campaign purpose**: an awareness campaign judged on conversions will always look like waste. Say so rather than recommending a cut by default.
- **Reported or caused**: the curves are fitted on the conversions each platform reports, which include some that would have happened without the ads, so the plan can favour whichever platform claims the most credit. Ask whether a lift test has measured any campaign the plan moves (Google Ads Conversion Lift, where the account has it, reports the cost per incremental conversion). If a test found far fewer caused conversions than the platform reports, say the curve overstates what that campaign's next pound buys. A lift result is an average over the spend change it tested, not the cost of the next conversion, so use it to question a move rather than to replace the curve. If there is none, suggest a holdout test on the largest move.

## 4. Write the answer

1. The headline: same budget, predicted conversions before and after with the range, cost per conversion before and after. If the range includes no gain, say plainly that the history cannot yet show the plan beats the current split, and present the first step as a test.
2. The moves, biggest first, each with the reason in marginal terms ("the next conversion on LinkedIn costs £240 against £98 on Microsoft Ads"), and any campaign stopped at the edge of its spend history.
3. Held campaigns and how to make them readable (a structured spend test).
4. Possible waste, with tracking checked first.
5. A staged plan: half the change now, the rest once results track the prediction, judged over 2 weeks or 2 conversion cycles, whichever is longer, allowing for conversions reported late.

## Rules

- Never invent performance data. If history is too short, say so and recommend a test instead.
- Present predictions as estimates from past data, not guarantees.
- Explain marginal cost in plain words the first time: "what the next pound buys", not jargon.
