# 2026-12-02: gtm-automation-architect

**Date:** 2 December 2026
**Agent:** [gtm-automation-architect](../gtm-automation-architect/)
**Why this agent:** Every agent has been reviewed at least once and no `improve/` pull requests were open. This agent's last review (19 November) is the oldest.

## What changed

1. **Salesforce and Agentforce section written from Salesforce's own pricing pages.** `references/tool-landscape.md` section 7 previously said only that Salesforce had not been checked and that Agentforce pricing should be verified. It now sets out, checked on 2 December 2026:
   - the ways to pay: Flex Credits ($500, or £400, per 100,000), $2 per conversation, $150 per user per month add-ons for unmetered employee use, a $5 per user licence plus credits, Max Edition with 2.75 million credits a year, and free Salesforce Foundations for building;
   - the metering rules from the rate card updated 30 November 2026: 20 credits per agent action, charged whether the model or a script calls it; utilities not charged; 16 credits per action in sandboxes; no rollover past the order end date; Data 360 processing metered separately;
   - Agentforce Engagement (previously called Agentforce Lead Nurturing): its edition and licence prerequisites, and the choice between Leads Worked (400 credits per person per rolling 30 days) and per-action metering, with the 20-actions break-even.
2. **HubSpot credits refreshed and 2 statements corrected.** Section 6 now gives the included credits table from the catalog (including the larger Data Hub and Customer Platform allowances and the separate flexible-pricing allowances), monthly expiry, what happens when credits run out, spend limits by feature and activity, and plan gating per agent. Corrections:
   - The skill said standard workflows use no credits. That holds only on the standard seat-based pricing and only for rule-based actions: each AI action in a workflow costs 10 credits, and on flexible seats-and-credits pricing every workflow action uses credits.
   - The skill said autonomous agents need Professional or Enterprise. The Prospecting Agent is now available on Starter editions of most hubs; the Customer Agent still needs Professional or Enterprise.
   - The Prospecting Agent's "10 credits per research task" was removed: it is not on the current rate sheet. Listed rates for beta agents (Inbound, Nurture) replace the old note that beta agents are free.
3. **New guardrail: design and test for the allowance running out.** HubSpot's knowledge base says the AI custom prompt action fails and writes empty values when credits run out, which can misroute records silently. `references/build-test-iterate.md` adds a failure-handling line and test-cost lines to the blueprint, 2 testing bullets ("budget the test runs" and "test the empty case"), and 2 monitoring alerts (allowance left against the reset date; AI steps returning empty outputs). `references/credit-optimisation.md` adds a Salesforce row and a corrected HubSpot row to the platform table, 3 worked examples (HubSpot AI action, Agentforce inbound qualification, Engagement metering), and expiry and recurring-feature checks to the monthly review. `SKILL.md` adds one placement rule ("keep rules out of metered agent loops"), a planned response for when the allowance runs out in phase 6, Agentforce in the description, and updated dates.

`SKILL.md` grows from 161 to 162 lines; the detail sits in `references/`.

## Why

- The tool reference already priced Clay, Cargo, HubSpot and n8n but left Salesforce blank, although the skill recommends Salesforce Flow and names Salesforce as a core system of record. Salesforce now publishes per-action pricing and a dated rate card, so the gap could be filled from primary sources rather than estimates.
- Both CRMs now charge per action or per outcome, and both treat rule-based automation differently from AI steps. That changes architecture, not only budgets: on Salesforce, a lookup the agent performs costs 20 credits while the same lookup in a Flow is not on the rate card. The new placement rule turns the skill's existing "logic lives closest to the data" principle into a cost rule.
- The skill's test protocol (added on 19 November) asks for 3 runs of every AI step over 30 to 50 records, but treated testing as free. Salesforce charges sandbox actions at 80% of the production rate, and HubSpot cannot run credit-using Prospecting Agent steps in a sandbox at all, so test cost and test environment belong in the blueprint.
- The previous review deferred a pricing pass "against each vendor's pricing page". This run covers the two CRMs; the other vendors are left for a later review.

## Considered and rejected

- **Re-checking Clay, Cargo, n8n, Zapier and Outreach prices in the same pass.** Rejected to keep the change reviewable; the file header now says which sections were re-checked.
- **Stating that HubSpot custom objects need Enterprise.** The catalog's feature table was not clear enough on which tier the limit belongs to, so the existing "(verify)" stays.
- **Salesforce's "Flat Fee Access" figure ($125 per user per month) in the pricing comparison table.** It does not match the $150 add-on price shown higher on the same page, and the page does not explain it, so it was left out.
- **The default switch to Leads Worked metering for Engagement agents enabled after 20 October 2026.** This came from a summarised part of the help page rather than text read in full, so it was not added.
- **A typical number of actions per lead for Agentforce Engagement.** No source gives one; the reference gives the break-even and tells the user to measure it in a pilot.
- **Re-checking the EU compliance section.** Still not researched for this agent; the field-marketing-event-strategy review on 1 December covered France and Germany for event follow-up, and a later review could carry those rules across.

## Sources

- Salesforce, *Agentforce Pricing*: https://www.salesforce.com/agentforce/pricing/
- Salesforce, *Flex Credits Rate Card* (updated 30 November 2026): https://www.salesforce.com/en-us/wp-content/uploads/sites/4/assets/pdf/agentforce/Flex-Credits-Rate-Card-11.3.2026.pdf
- Salesforce Help, *Flex Credits Billable Usage Types*: https://help.salesforce.com/s/articleView?id=ai.usage_flex_credits.htm&type=5
- Salesforce Help, *Set Up Agentforce Engagement* and *Leads Worked Billable Usage Types*: https://help.salesforce.com/s/articleView?language=en_US&id=sales.einstein_sdr_setup.htm&type=5 and https://help.salesforce.com/s/articleView?id=mktg.mktg_leads_worked_billable_usage_types.htm&language=en_US&type=5
- HubSpot, *Products and Services Catalog* (included credits, rate sheet) and *Flexible Seats-and-Credits Pricing Supplement*: https://legal.hubspot.com/hubspot-product-and-services-catalog and https://www.hubspot.com/flexible-seats-and-credits-pricing-supplement
- HubSpot, *HubSpot Credits: pricing, usage and spend limits*: https://www.hubspot.com/products/artificial-intelligence/credits
- HubSpot Knowledge Base, *Use AI actions to manage data in workflows* (updated 28 September 2026) and *Enroll contacts to prospecting agent* (updated 1 December 2026): https://knowledge.hubspot.com/workflows/use-ai-to-manage-data-in-workflows and https://knowledge.hubspot.com/prospecting/use-the-prospecting-agent
- HubSpot, *Customer Agent and Prospecting Agent: now you pay when the task is complete* (13 April 2026), used to confirm the existing outcome-based rates: https://www.hubspot.com/company-news/hubspots-customer-agent-and-prospecting-agent-now-you-pay-when-the-task-is-complete
- Anthropic, *Skill authoring best practices* (used for the description change: include the key terms users will mention): https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
