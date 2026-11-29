# 2026-11-29: abm-account-prioritisation

**Date:** 29 November 2026
**Agent:** [abm-account-prioritisation](../abm-account-prioritisation/)
**Why this agent:** every agent has now been reviewed once; this one had the oldest review (16 November 2026). No `improve/` pull requests were open.

## What changed

1. **Fit check against past deals (code, tests, example).** `prioritise.py` takes an optional `--history` file of past closed deals (the same fit columns plus an `outcome` column). It scores them with the agreed fit model and adds a "Fit check against past outcomes" section to the report:
   - win rates for high-fit and low-fit deals, each with a 95% Wilson range, and a plain verdict ("separates", "could be chance", "does not separate");
   - a ranking check: the share of won and lost pairs in which the won account had the higher fit score (the measure predictive scoring tools call area under the curve);
   - coverage: the share of won deals the model would have called high fit;
   - a per-value table for each categorical or banded fit criterion, showing the model's score next to the actual win rate, so mismatched weights stand out;
   - a "small history" label when there are fewer than 40 won and 40 lost deals, the minimum Microsoft Dynamics 365 sets before it trains a predictive opportunity scoring model.
   An optional `history` block in the configuration changes the outcome column, the labels (for example `renewed` and `churned`) and the minimum. The check never changes tiers; the accounts CSV output is identical to before. 12 new tests (26 in total, all passing), including published Wilson interval values.
2. **Fictional example history.** `examples/history.csv` holds 120 invented past deals (42 won, 78 lost, 3 open, 1 with a missing region). The regenerated example shows a "could be chance" verdict and a per-value table in which Fintech is scored below Insurance but won much more often, which is the kind of finding the check exists to surface.
3. **Guidance.** `SKILL.md` now tells Claude to run the fit check when history exists, to open the answer with its verdict, and never to reweight to match it without the user's agreement. The new `references/checking-fit-against-history.md` covers which history to use (won and lost, a consistent window, renewal outcomes where available, details as at the deal's opening date), how to read each output, how much history is enough, and how to turn the results into better weights without overfitting. The README gains the feature, an example excerpt and a limit.

## Why

- The skill told users to "base the values on closed-won history" but gave them no way to do it, so the fit weights were in practice always an untested hypothesis. Recognised practice is to test the ideal customer profile against the company's own outcomes (Winning by Design), and platform scoring tools judge a model on exactly these measures: area under the curve and recall on held-out closed deals (Microsoft Learn).
- A single win rate on a few dozen deals can mislead either way. The Wilson interval from the NIST/SEMATECH handbook gives an honest range that works on small samples, and the 40 won and 40 lost reference point comes from Microsoft's own documentation rather than an invented threshold.
- Leakage is the classic way such a check flatters a model (for example technology installed after the purchase). The report and the reference both ask for details as they were when the deal opened.

## Considered and rejected

- **Fitting the weights automatically from history (for example with a regression).** Rejected: it would swap a transparent model agreed with sales for a fitted one, and small histories overfit. The check proposes; people decide.
- **Testing the engagement weights too.** Rejected: past engagement snapshots are rarely kept, and engagement recorded after a deal opened would leak the outcome. Stated as a limit instead.
- **A significance test with p-values.** Rejected in favour of ranges, which are easier for a marketing audience to read. The non-overlap rule is cautious, and the report says so.
- **Negative points and hard exclusions.** HubSpot's scoring lets fit rules subtract points (for example for a region the business does not serve). Worth a future review; out of scope for one focused change, and a score of 0 already acts as a soft penalty here.
- **Momentum ITSMA account selection guidance.** Not used: the article URL now redirects to the firm's home page (it is now part of Accenture Song) with no account selection content.
- **Forrester's account selection tool and ideal customer profile report (January 2026).** Not used: paywalled, and the public summaries carry no method or figures.
- **Salesforce Einstein scoring minimums.** Not used: only third-party summaries came up, and official documentation was not confirmed.

## Sources

- Microsoft Learn, *Configure predictive opportunity scoring* (Dynamics 365 Sales, accessed 29 November 2026): https://learn.microsoft.com/en-us/dynamics365/sales/configure-predictive-opportunity-scoring
- Microsoft Learn, *View accuracy and performance of predictive scoring models* (Dynamics 365 Sales, accessed 29 November 2026): https://learn.microsoft.com/en-us/dynamics365/sales/scoring-model-accuracy
- NIST/SEMATECH, *e-Handbook of Statistical Methods*, section 7.2.4.1, Confidence intervals: https://itl.nist.gov/div898/handbook/prc/section2/prc241.htm
- Winning by Design, *ICP Development* (28 July 2026): https://winningbydesign.com/deploy/icp-development/
- HubSpot blog, Ethan Kopit, *How to Choose the Right Accounts for ABM, from HubSpot's ABM Product Manager* (updated 8 October 2023): https://blog.hubspot.com/sales/how-to-choose-target-accounts-account-based-marketing
- HubSpot Knowledge Base, *Overview of the lead scoring tool* (updated 16 November 2026; confirms the fit and engagement split is current and documents negative points): https://knowledge.hubspot.com/scoring/understand-the-lead-scoring-tool
