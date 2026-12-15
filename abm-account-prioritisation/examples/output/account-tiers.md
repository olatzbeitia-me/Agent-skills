# Account prioritisation: European financial services (fictional sample)

30 accounts scored. Fit threshold 70, engagement threshold 50, Pursue now capped at 4 accounts for sales capacity. Buying group check: at least 2 engaged people. Exclusion rules: region not served.

## Tiers

| Tier | Accounts | Play |
|---|---:|---|
| Pursue now | 4 | Joint sales and marketing plan per account: map the buying group, personalised outreach from the account owner, tailored content or an invitation to a small event, and a weekly check on progress. |
| Pursue next (over capacity) | 1 | Same profile as Pursue now, but beyond what sales can work properly this period. Keep them warm with targeted advertising and promote the strongest when a Pursue now account closes or stalls. |
| Warm up | 13 | Right accounts, not buying yet. Most accounts are out of the market at any one time, so this is the long-running programme: steady advertising and content to the whole buying group so the brand is familiar when they do enter the market. Hand to sales when engagement crosses the threshold. |
| Check fit | 2 | Showing interest but outside the ideal profile. Qualify quickly (one call or a short form) before spending on them; route to the standard inbound process if they are not a fit. |
| Hold | 6 | No proactive spend. Leave in general nurture and re-score next period. |
| Excluded | 3 | Fails an exclusion rule agreed with sales, so no account-based effort however well it scores on the rest. Remove from target lists and advertising audiences. |
| In sales cycle | 1 | Already an open opportunity. Support the deal (content for the buying group, references, executive involvement) rather than prospecting it. |

## Pursue now

| Account | Fit | Engagement | Why |
|---|---:|---:|---|
| Tidewren Analytics | 94 | 60 | fits on industry and company size; engaged via event attendance and intent data |
| Kestrelbay Investments | 88 | 66 | fits on industry and region; engaged via engaged contacts and intent data |
| Velloway Bank | 92 | 55 | fits on industry and region; engaged via intent data and website visits |
| Halcyra Insurance | 86 | 54 | fits on region and CRM fit; engaged via engaged contacts |

## Pursue next (over capacity)

| Account | Fit | Engagement | Why |
|---|---:|---:|---|
| Quillstone Capital | 76 | 50 | fits on industry and CRM fit; weaker on company size; engaged via intent data and engaged contacts |

## Buying group check

Business purchases are decided by groups, not individuals. These accounts score as ready, but the engagement comes from fewer than 2 people. Before sales outreach, identify the other roles involved (for example budget holder, user, procurement) and widen engagement to more of the group.

- **Velloway Bank** (Pursue now): engagement from 1 person, below the minimum of 2; map the buying group first

## Warm up

| Account | Fit | Engagement | Why |
|---|---:|---:|---|
| Silverhythe Bank | 90 | 47 | fits on industry and company size; engaged via event attendance and intent data |
| Wrenhollow Bank | 96 | 33 | fits on industry and company size; engaged via event attendance and website visits |
| Cindral Asset Management | 82 | 44 | fits on industry and CRM fit; engaged via engaged contacts and event attendance |
| Peverell Mutual | 87 | 34 | fits on company size and region; engaged via engaged contacts |
| Thornwick Assurance | 87 | 34 | fits on company size and region; engaged via intent data |
| Ostrel Investments | 84 | 32 | fits on industry and company size; weaker on CRM fit; engaged via intent data |
| Ebbridge Wealth | 92 | 24 | fits on industry and company size; little engagement |
| Harrowgate Mutual | 83 | 31 | fits on company size and industry; engaged via engaged contacts |
| Marrowfield Capital | 88 | 21 | fits on industry and region; engaged via engaged contacts |
| Corvane Asset Management | 100 | 7 | fits on industry and company size; little engagement |
| Pellucid Payments | 84 | 21 | fits on company size and CRM fit; engaged via engaged contacts |
| Brightmere Fintech | 76 | 27 | fits on company size and region; little engagement |
| Rushgrove Capital | 72 | 24 | fits on industry; little engagement |

## Check fit

| Account | Fit | Engagement | Why |
|---|---:|---:|---|
| Oakhurst Ledger | 62 | 67 | engaged via website visits and event attendance |
| Yarrowby Bank | 68 | 52 | fits on industry; weaker on CRM fit; engaged via intent data |

## Excluded

These accounts fail an exclusion rule agreed with sales. A weighted score lets strength on one criterion make up for weakness on another, so a deal-breaker is applied as a rule instead: no score, however high, brings these accounts back. Keep them out of target lists and advertising audiences. If several would otherwise be Pursue now or Warm up, check each rule is a genuine deal-breaker rather than a preference.

| Account | Fit | Engagement | Would otherwise be | Excluded because |
|---|---:|---:|---|---|
| Lanternfield Bank | 84 | 17 | Warm up | region not served (region: North America) |
| Fenmarch Fintech | 74 | 11 | Warm up | region not served (region: North America) |
| Norvane Re | 57 | 14 | Hold | region not served (region: North America) |

## Data to fix

Missing values score zero, so these accounts may be ranked too low:

- **Duskwater Payments**: missing region; exclusion rule on region not checked (blank)
- **Brackenvale Software**: missing employees

## Fit check against past outcomes

120 past deals scored with the same fit model: 42 won, 78 lost. 3 rows with another outcome were left out. 1 had missing fit data, which scores zero and drags their fit down.

| Group | Deals | Won | Rate | 95% range |
|---|---:|---:|---:|---|
| High fit (70 or more) | 92 | 34 | 37% | 28% to 47% |
| Low fit (under 70) | 28 | 8 | 29% | 15% to 47% |

**Verdict:** High-fit accounts won more often, but the ranges overlap, so the gap could still be chance. Use the list, and re-run this check as more deals close.

- **Ranking check:** in 62% of pairs of one won and one lost deal, the won account had the higher fit score. 50% is no better than a coin toss.
- **Coverage:** 81% of won deals would have scored as high fit. A low figure means the profile is excluding accounts that do buy.

### Each fit criterion

Compare the score each value gets in the model with how often it was won. A value whose rate is out of line with its score is a candidate for reweighting; check the deal count and range first.

| Criterion | Value | Model score | Deals | Rate | 95% range |
|---|---|---:|---:|---:|---|
| industry | Banking | 1.0 | 36 | 44% | 30% to 60% |
| industry | Asset management | 1.0 | 20 | 30% | 15% to 52% |
| industry | Insurance | 0.8 | 29 | 24% | 12% to 42% |
| industry | Fintech | 0.7 | 21 | 62% | 41% to 79% |
| industry | Professional services | 0.4 | 9 | 0% | 0% to 30% |
| industry | Software | 0.1 | 5 | 0% | 0% to 43% |
| company size | 1,000 to 9,999 | 1.0 | 42 | 40% | 27% to 56% |
| company size | 200 to 999 | 0.7 | 46 | 37% | 25% to 51% |
| company size | 10,000+ | 0.6 | 14 | 29% | 12% to 55% |
| company size | 0 to 199 | 0.2 | 18 | 22% | 9% to 45% |
| region | UK and Ireland | 1.0 | 43 | 37% | 24% to 52% |
| region | DACH | 0.9 | 38 | 47% | 32% to 63% |
| region | Benelux | 0.8 | 16 | 6% | 1% to 28% |
| region | Nordics | 0.7 | 12 | 25% | 9% to 53% |
| region | Southern Europe | 0.5 | 4 | 0% | 0% to 49% |
| region | North America | 0.2 | 6 | 50% | 19% to 81% |
| region | (missing) | 0.0 | 1 | 100% | 21% to 100% |
| CRM fit | Salesforce | 1.0 | 56 | 38% | 26% to 51% |
| CRM fit | HubSpot | 0.8 | 31 | 29% | 16% to 47% |
| CRM fit | Microsoft Dynamics | 0.5 | 18 | 39% | 20% to 61% |
| CRM fit | Other | 0.3 | 15 | 33% | 15% to 58% |

### Exclusion rules against past deals

The past deals each exclusion rule would have removed. Any won deal here is an account that bought but would now be kept from sales; if there are several, confirm with sales that the rule is still a genuine deal-breaker and not a preference, which belongs in the weights.

| Rule | Deals removed | Won | Rate | 95% range |
|---|---:|---:|---:|---|
| region not served | 6 | 3 | 50% | 19% to 81% |

Use each account's details as they were when the deal opened. A field that changed because of the deal, such as technology installed after purchase, will make the model look better than it is.

## How to read this

- Scores are relative to the weights in the configuration, not probabilities. Change the weights and the order changes; agree them with sales before acting on the list.
- Engagement decays. Re-score at least monthly, and promote or demote accounts on the new scores.
- Most accounts are not buying at any one time, so a long Warm up list is normal. Judge that programme over quarters, not by this month's pipeline.
