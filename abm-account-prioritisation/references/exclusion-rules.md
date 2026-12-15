# Exclusion rules: when a score should not decide

Read this when agreeing the model with sales, when someone asks why a high-scoring account is excluded, or when the fit check shows a rule removing accounts that went on to buy.

## Why a rule and not a low score

The fit and engagement scores are weighted averages. The UK Government's multi-criteria analysis manual calls methods like this compensatory: a low score on one criterion can be made up by high scores on others (Department for Communities and Local Government, 2009, section 4.3.3). That is right for preferences. A slightly smaller company in a strong industry and region is still a good target.

It is wrong for deal-breakers. The same manual notes that options often have to reach a minimum acceptable level on a criterion, and that those below it are rejected outright, because better performance elsewhere cannot make up for the shortfall (section 5.4.4.4). HM Treasury's Green Book guidance on multi-criteria decision analysis follows the same order: options are first tested against critical success factors, and those that fail the minimum threshold are dismissed before any weighted comparison (HM Treasury, 2024, section 3).

The example shows the problem. Lanternfield Bank is in a region the sample business does not serve, yet strong industry and size scores give it a fit of 84, well above the threshold of 70. Without a rule it sits in Warm up and draws advertising budget. Lowering the region's score cannot fix this: even a score of 0 for the region would leave Lanternfield Bank at 80, because any account strong enough elsewhere still clears the threshold.

## What makes a good exclusion rule

Typical deal-breakers:

- a country or region the business cannot serve or sell to (no legal entity, no support, a regulatory barrier);
- existing customers, in a new-business programme (they belong with account management);
- competitors and partners;
- accounts on a legal, compliance or reputational do-not-target list;
- a size below which the product cannot work, set with `below`.

Not deal-breakers: anything sales would trade off, such as "we prefer the UK" or "banks close faster". Those belong in the weights. The Government Analysis Function's introductory guide to multi-criteria decision analysis warns against setting acceptable limits more narrowly than necessary (Analysis Function, 2024), and the 2009 manual accepts that choosing such thresholds involves some arbitrariness (section 5.5.2.2). So keep the list short, give every rule a plain reason, and agree each one with sales.

## How the script applies them

```json
"exclude": [
  {"column": "region", "values": ["North America"], "reason": "region not served"},
  {"column": "customer_status", "values": ["Customer"], "reason": "existing customer: account management"},
  {"column": "employees", "below": 50, "reason": "too small for the product"}
]
```

- `values` match whatever the case and surrounding spaces. `below` and `above` are strict, so the limit itself is allowed; a rule may set both to keep a range.
- Excluded accounts go to the Excluded tier whatever they score, and take no Pursue now place. The report lists each one with its fit and engagement scores, the tier it would otherwise have had and the reason.
- A blank or non-numeric value never counts as a match: the rule could not be checked, so the account appears under Data to fix instead.
- Accounts with an open opportunity stay in the In sales cycle tier: a live deal needs support whatever the rules say. If a rule should stop a deal, that is a conversation for sales leadership, not the scoring.
- Every rule's column must exist in the accounts file; the script stops otherwise, so a rule is never silently skipped.

## Checking a rule against past deals

With `--history`, the report shows how many past won and lost deals each rule would have removed, and how many of those were won. A won deal there is an account that bought but would now be kept from sales. There are 2 honest explanations: the rule is newer than the deal (the business has since withdrawn from that region, say), or the rule is really a preference. Ask sales which.

In the sample, the region rule removes 6 past deals, 3 of them won. That is a prompt to confirm the region is genuinely no longer served before the rule takes accounts off the list. A rule on a column the history file does not have, such as customer status, is shown as not checked.

## Keep the scored criteria separate

A weighted sum is only sound when each criterion adds something the others do not. The 2009 manual ties weighted averages to the criteria being independent in this sense and warns against double counting (sections 4.3.3 and 5.4.4.5), and HM Treasury's guidance asks for criteria that are mutually independent (2024, step 1). In practice, do not score both employees and annual revenue, or 2 signals of the same technology, unless sales agrees each adds something distinct. Otherwise that factor is counted twice and carries more weight than the configuration shows.

## Sources

- Department for Communities and Local Government, *Multi-criteria analysis: a manual* (January 2009): https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/7612/1132618.pdf
- HM Treasury, *Use of multi-criteria decision analysis in options appraisal of economic cases*, Green Book supplementary guidance (16 May 2024): https://www.gov.uk/government/publications/green-book-supplementary-guidance-multi-criteria-decision-analysis/use-of-multi-criteria-decision-analysis-in-options-appraisal-of-economic-cases
- Government Analysis Function, *An introductory guide to multi-criteria decision analysis* (1 May 2024): https://analysisfunction.civilservice.gov.uk/policy-store/an-introductory-guide-to-mcda
