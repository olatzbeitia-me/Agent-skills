# Account prioritisation for account-based marketing

**Which accounts should sales and marketing work this month, and how?**

Most target account lists are too long to act on and ranked by gut feel. This agent scores every account on two separate questions, sorts them into tiers capped at what sales can actually handle, and explains each score in a line.

## What it does

- **Fit score (0 to 100)**: should we want this account? Industry, size, region, technology, weighted to your ideal customer profile.
- **Engagement score (0 to 100)**: is the account showing interest now? Intent data, website visits, engaged contacts, event attendance.
- **Tiers from the 2 scores together:**

| | Low engagement | High engagement |
|---|---|---|
| **High fit** | Warm up: marketing builds awareness | Pursue now: sales and marketing together |
| **Low fit** | Hold: no proactive spend | Check fit: qualify before investing |

- **Capacity cap**: Pursue now is limited to what sales can work properly. The overflow is labelled "Pursue next" rather than quietly diluting attention.
- **Exclusion rules** (optional): deal-breakers agreed with sales, such as a region the business does not serve or existing customers, are applied as rules rather than scores. Excluded accounts take no place on the list however well they score, and are shown with the reason and the tier they would otherwise have had.
- **Buying group check**: business purchases involve many people, so a Pursue now account whose interest comes from a single contact is flagged. The next step there is mapping the rest of the buying group, not a sales call.
- **Deals in progress** are kept out of prospecting and flagged for deal support instead.
- **Data gaps** are listed, because a missing value scores zero and pushes a good account down the list.
- **Fit check against past deals** (optional): scores your past won and lost deals with the same fit model and shows whether high-fit accounts actually won more often, with a range that says how far to trust the gap on your sample size. A per-value table shows where a weight is out of line with what happened.

## Example output

30 fictional European financial services accounts, configuration in [`examples/icp.json`](examples/icp.json). Full report: [`examples/output/account-tiers.md`](examples/output/account-tiers.md).

> | Account | Fit | Engagement | Why |
> |---|---:|---:|---|
> | Tidewren Analytics | 94 | 60 | fits on industry and company size; engaged via event attendance and intent data |
> | Kestrelbay Investments | 88 | 66 | fits on industry and region; engaged via engaged contacts and intent data |
>
> **Pursue next (over capacity):** Quillstone Capital: same profile, but beyond what sales can work this period.
>
> **Buying group check:** Velloway Bank: engagement from 1 person, below the minimum of 2; map the buying group first.
>
> | Account | Fit | Engagement | Would otherwise be | Excluded because |
> |---|---:|---:|---|---|
> | Lanternfield Bank | 84 | 17 | Warm up | region not served (region: North America) |

The fit check runs on 120 fictional past deals in [`examples/history.csv`](examples/history.csv):

> | Group | Deals | Won | Rate | 95% range |
> |---|---:|---:|---:|---|
> | High fit (70 or more) | 92 | 34 | 37% | 28% to 47% |
> | Low fit (under 70) | 28 | 8 | 29% | 15% to 47% |
>
> **Verdict:** High-fit accounts won more often, but the ranges overlap, so the gap could still be chance.
>
> | Criterion | Value | Model score | Deals | Rate | 95% range |
> |---|---|---:|---:|---:|---|
> | industry | Insurance | 0.8 | 29 | 24% | 12% to 42% |
> | industry | Fintech | 0.7 | 21 | 62% | 41% to 79% |

In this sample, Fintech is scored below Insurance but won far more often: a weight to raise with sales before the next refresh. The same section checks the exclusion rule: it would have removed 6 past deals, 3 of them won, so it is worth confirming with sales that the region really is no longer served.

## How it works, in plain terms

Fit is the shape of the key; engagement is whether the door is open right now. A perfect-fit account with no interest needs warming up, not a sales call. An interested account that does not fit needs a quick check, not a campaign. Only accounts where both are true get the expensive, personal treatment, and only as many as the team can actually give it to.

A weighted score lets strength on one criterion make up for weakness on another. That suits preferences, but not deal-breakers: in the sample, a bank in a region the business does not serve still scores 84 on fit, and would score 80 even if that region were scored at zero. UK Government appraisal guidance handles this by screening out options that miss a minimum requirement before any weighted comparison, and the agent does the same with exclusion rules. Method and sources: [`references/exclusion-rules.md`](references/exclusion-rules.md).

The weights behind the key are a hypothesis until they are tested. The fit check asks the simplest fair question of past deals: did the accounts the model likes win more often than the ones it does not? It reports the answer with an honest range rather than a single number, and treats fewer than 40 won and 40 lost deals as a sense check, the minimum Microsoft Dynamics 365 sets before it will build a predictive opportunity scoring model. Method and sources: [`references/checking-fit-against-history.md`](references/checking-fit-against-history.md).

Expect the Warm up tier to be the largest. Research from the Ehrenberg-Bass Institute shows why: where companies change supplier about every 5 years, only around 5% are in the market in any quarter, so most good-fit accounts are simply not buying yet. The evidence behind this and the buying group check is in [`references/buying-groups-and-timing.md`](references/buying-groups-and-timing.md).

## Run it

Python 3.9 or later, no packages to install.

```bash
python3 scripts/prioritise.py --accounts examples/accounts.csv --config examples/icp.json --history examples/history.csv --out output/tiers
python3 -m unittest discover -s tests
```

The scoring configuration is described in [`SKILL.md`](SKILL.md). With Claude Code, install the folder as a skill and ask, for example: *"Here's our target account list with intent scores. Which accounts should we work this month?"*

## Limits

- Scores are relative rankings under the weights you choose, not probabilities of buying. Agree the weights with sales before acting on the list.
- Intent data varies by provider. Calibrate each signal's maximum to what "high" means for your business.
- Exclusion rules match the values in the file, so they are only as good as the data. A blank value is listed for fixing, never treated as a match, and a rule cannot see relationships the file does not record, such as a subsidiary of an existing customer.
- The buying group check counts engaged people. It cannot tell whether they hold the roles that decide the purchase; that needs a person to look.
- The fit check tests fit weights only, because past engagement snapshots are rarely kept. Its per-value table looks at one criterion at a time, so check deal counts and ranges before moving a weight.
- All account names and deals in `examples/` are fictional.
