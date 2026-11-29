# Checking the fit model against past deals

Read this when the user has a history of closed deals, when sales questions the fit weights, or when the fit check in the report needs explaining. The check scores deals that have already been decided with the same fit model used for the target list, then compares the scores with what happened.

## Why check at all

Fit weights usually start as a team's view of the ideal customer. That view can be wrong in ways nobody notices until the list has absorbed a quarter of sales time. Practitioners who build ideal customer profiles for a living test them against the company's own data as well as the team's experience (Winning by Design, ICP Development, 2026). The fit check is a quick, transparent version of that test.

## What history to use

- **Won and lost deals, both.** A file of wins alone shows what customers look like, not what separates them from accounts that did not buy. The check needs both sides.
- **A recent, consistent period.** Microsoft's predictive opportunity scoring trains on closed deals from a window of 3 months to 2 years, chosen by the user (Microsoft Learn, Configure predictive opportunity scoring). A similar window keeps the history close to the current market and offer.
- **The better outcome, where it exists.** Winning a deal is not the only test of fit: some accounts sign, then leave quickly or never grow. Winning by Design builds the profile around the segments most likely to convert, expand and retain, and HubSpot's account-based marketing product manager suggested studying the biggest deals and the customers who renewed or bought again when defining the profile (HubSpot blog, 2023). If renewal data exists, set the outcome labels to `renewed` and `churned`.
- **Details as they were when the deal opened.** A field that changed because of the deal (technology installed after purchase, a headcount that grew after implementation) will make the model look better than it is. Use the values at the time the opportunity was created where the system keeps them, and say where it does not.

## How to read the section

| Output | What it means |
|---|---|
| Win rate by group, with a 95% range | Deals at or above the fit threshold against deals below it. The range is a Wilson score interval, as set out in the NIST/SEMATECH e-Handbook of Statistical Methods, which notes that it holds up across sample sizes and, unlike the simple textbook formula, cannot fall below 0%. |
| Verdict | "Separates" when the high-fit range sits wholly above the low-fit range; "could be chance" when high-fit wins more often but the ranges overlap; "does not separate" when high-fit accounts did not win more often. Non-overlapping ranges are a cautious test, so "could be chance" is common on small histories. |
| Ranking check | The share of (won, lost) pairs in which the won account had the higher fit score, with ties counted as half. Predictive scoring tools report the same measure as area under the curve: the chance that a randomly chosen won deal outranks a randomly chosen lost one (Microsoft Learn, View accuracy and performance of predictive scoring models). 50% is a coin toss. |
| Coverage | The share of won deals that would have scored as high fit; Microsoft's documentation calls the equivalent measure recall. A low figure means the profile is shutting out accounts that do buy. |
| Each fit criterion | For each value of each categorical or banded criterion: the score the model gives it, the number of deals and the win rate with its range. Criteria scored with `max` are left out. |

## How much history is enough

There is no single right number. As a reference point, Microsoft Dynamics 365 will not train a predictive opportunity scoring model until there are at least 40 won and 40 lost opportunities in the chosen window (Microsoft Learn, Configure predictive opportunity scoring). The check uses the same figure by default: below it, the report labels the result a sense check. Change it with `min_each` if the user has a reason.

## Turning the check into better weights

- **Propose, do not impose.** Put the per-criterion table in front of sales and agree changes together; the rules in `SKILL.md` forbid silent reweighting.
- **Read one criterion at a time with care.** Each row ignores the other criteria. A value can look strong because those accounts also happen to be the right size or region. Check the deal count and the range before moving a weight.
- **Change a little, then re-test.** Re-running many versions on the same history and keeping the best flatters the model. Microsoft tests its models on the most recent fifth of closed deals, held back from training; a simple equivalent is to set the weights on older deals and run the check on the most recent ones.
- **Re-run as deals close.** A "could be chance" verdict on a small history often firms up, one way or the other, within a few quarters.

## Configuration

All optional; these are the defaults.

```json
"history": {"outcome_column": "outcome", "good": ["won"], "bad": ["lost"], "min_each": 40}
```

Rows with any other outcome (for example `open`) are left out and counted in the report.

## Limits

- The check covers fit only. Past engagement snapshots are rarely kept, so the engagement weights are not tested here.
- It shows whether the weights rank past deals sensibly, not why. Sales and customer success interviews still matter.

## Sources

- Microsoft Learn, *Configure predictive opportunity scoring* (Dynamics 365 Sales, accessed 29 November 2026): https://learn.microsoft.com/en-us/dynamics365/sales/configure-predictive-opportunity-scoring
- Microsoft Learn, *View accuracy and performance of predictive scoring models* (Dynamics 365 Sales, accessed 29 November 2026): https://learn.microsoft.com/en-us/dynamics365/sales/scoring-model-accuracy
- NIST/SEMATECH, *e-Handbook of Statistical Methods*, section 7.2.4.1, Confidence intervals: https://itl.nist.gov/div898/handbook/prc/section2/prc241.htm
- Winning by Design, *ICP Development* (28 July 2026): https://winningbydesign.com/deploy/icp-development/
- HubSpot blog, Ethan Kopit, *How to Choose the Right Accounts for ABM, from HubSpot's ABM Product Manager* (updated 8 October 2023): https://blog.hubspot.com/sales/how-to-choose-target-accounts-account-based-marketing
