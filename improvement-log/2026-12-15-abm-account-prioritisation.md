# 2026-12-15: abm-account-prioritisation

**Date:** 15 December 2026
**Agent:** [abm-account-prioritisation](../abm-account-prioritisation/)
**Why this agent:** it had the oldest review (29 November 2026). No `improve/` pull requests were open.

## What changed

1. **Exclusion rules (code, tests, example).** `prioritise.py` accepts an optional `exclude` list in the configuration. Each rule names a column, a reason, and either `values` to match (whatever the case) or a numeric `below` or `above` limit. An account that fails a rule goes to a new **Excluded** tier whatever it scores, so it takes no Pursue now place. The report lists each excluded account with its scores, the tier it would otherwise have had and the reason, and the accounts CSV gains an `excluded_because` column. Guardrails:
   - a blank or non-numeric value is never treated as a match; it is listed under Data to fix instead;
   - every rule's column must exist in the accounts file, or the script stops, so a rule cannot be skipped silently;
   - accounts with an open opportunity stay in the In sales cycle tier.
2. **Exclusion rules in the fit check.** With `--history`, the report shows how many past won and lost deals each rule would have removed, and how many of those were won, with a 95% range. A rule on a column the history lacks is shown as not checked.
3. **Guidance.** The new `references/exclusion-rules.md` explains why deal-breakers are rules and not low scores, what counts as a deal-breaker, how the script applies the rules, how to read the past-deal check and why scored criteria must not double count. `SKILL.md` gains an exclusion rules step, a note on keeping criteria independent, an "Excluded accounts" item in the answer, a rule and an updated description. The README gains the feature, an example row, a plain-terms explanation and a limit.

13 new tests (39 in total, all passing). The example configuration now excludes North America, a region the fictional business does not serve: Lanternfield Bank and Fenmarch Fintech leave Warm up, Norvane Re leaves Hold, and Mirelight Insurance stays In sales cycle because it has an open opportunity. In the fictional history, the rule would have removed 6 past deals, 3 of them won, which the report flags for a conversation with sales.

## Why

- The fit and engagement scores are weighted averages, so strength on one criterion can make up for weakness on another. The UK Government's multi-criteria analysis manual calls this compensatory scoring and notes that options below a minimum acceptable level are rejected outright, because better results elsewhere cannot make up for the shortfall. HM Treasury's 2024 Green Book guidance likewise screens options against critical success factors before any weighted comparison.
- The model had no way to do this. In the example, Lanternfield Bank scored 84 on fit in a region the business does not serve; even scoring that region at 0 would have left it at 80, above the threshold of 70. It sat in Warm up, where it would have drawn advertising budget. The 29 November review had flagged hard exclusions for a future review.
- Both government sources warn against overusing thresholds (the 2009 manual on arbitrariness, the Analysis Function guide on narrowing limits more than necessary), hence the reasons, the "would otherwise be" column, and the check of each rule against past deals.
- The same sources make independence of criteria a condition for a weighted sum and warn against double counting, which the skill did not mention.

## Considered and rejected

- **Negative points for undesirable values instead of rules.** Rejected: a penalty is still compensatory, so a strong enough account clears it, as the Lanternfield Bank arithmetic shows. Softer penalties are still possible by giving a value a low or zero score.
- **Dropping excluded accounts from the output.** Rejected: hiding them would make the rules unreviewable. They are listed with reasons instead.
- **Letting exclusions override open opportunities.** Rejected: a live deal needs support; whether to stop a deal is a decision for sales leadership, not the scoring.
- **Treating excluded past deals as low fit in the fit check.** Rejected: it would change the tested split and blur what is being tested. The fit check still tests the weights; the rules get their own table.
- **LinkedIn company list figures for the Warm up advertising play** (a suggested list of at least 1,000 companies, 24 to 48 hours to build an audience). Not used: neither the Matched Audiences tips page nor the Marketing API page on Microsoft Learn shows a date, and the help pages that might confirm company-list exclusions refused automated reading.
- **HubSpot Knowledge Base, Gartner Digital Markets and Winning by Design pages.** Not read in this run, because automated access was not available. Nothing from them is cited here; the HubSpot mapping in `references/buying-groups-and-timing.md` is unchanged from its November check.
- **Forrester, *Start With Customer Insights To Determine Your Highest-Fit Opportunities* (Nora Conklin, 14 March 2023).** Read, but not cited in the change: it argues for building fit around lasting customer value and against over-weighting quick-win buying signals, which the existing renewal outcome option already covers. It does not discuss exclusion criteria.

## Sources

- Department for Communities and Local Government, *Multi-criteria analysis: a manual* (January 2009), sections 4.3.3, 4.5, 5.4.4.4, 5.4.4.5 and 5.5.2.2: https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/7612/1132618.pdf
- HM Treasury, *Use of multi-criteria decision analysis in options appraisal of economic cases*, Green Book supplementary guidance (16 May 2024): https://www.gov.uk/government/publications/green-book-supplementary-guidance-multi-criteria-decision-analysis/use-of-multi-criteria-decision-analysis-in-options-appraisal-of-economic-cases
- Government Analysis Function, *An introductory guide to multi-criteria decision analysis* (1 May 2024): https://analysisfunction.civilservice.gov.uk/policy-store/an-introductory-guide-to-mcda
- Forrester, Nora Conklin, *Start With Customer Insights To Determine Your Highest-Fit Opportunities* (14 March 2023; read, not cited in the change): https://www.forrester.com/blogs/start-with-customer-insights-to-determine-your-highest-fit-opportunities

These are public-sector appraisal guides rather than marketing sources. They were chosen because the agent's scoring is a weighted multi-criteria model, and they are the UK Government's standing guidance on building one.
