# GTM tool landscape (checked October 2026; HubSpot and Salesforce re-checked 2 December 2026)

Prices, plan gating and features move monthly. Treat every figure here as a starting point: re-check the vendor's pricing page before giving a budget, and quote the date you checked. Where this file says "verify", it was not confirmed from a primary or recent source. Sections 6 and 7 were checked against the vendors' own pricing pages and help articles (listed at the end of this file); the other sections still carry their October 2026 figures.

## Contents
1. Market shifts to know (December 2025 – October 2026)
2. The six-layer model
3. Clay
4. Cargo
5. Outreach
6. HubSpot and Breeze agents
7. Salesforce and Agentforce
8. n8n
9. Zapier and Make
10. Signal tools
11. Partner ecosystem — Crossbeam
12. Events platforms
13. Senders for cold email and LinkedIn
14. Product marketing tools
15. Quick selection guide
16. Sources for sections 6 and 7

---

## 1. Market shifts to know (December 2025 – October 2026)

- **Salesloft and Clari merged** (December 2025).
- **Apollo acquired Pocus** (March 2026).
- **Persana shut its platform** (May 2026) after joining Rox.
- **Outreach rebranded to Outreach.ai** and launched Agent Studio, Omni and new agents (April 2026).
- **HubSpot acquired Warmly** (announced 30 June 2026). Warmly said contracts, pricing and product stay unchanged for now, with deeper HubSpot integration planned — likely to favour HubSpot-native customers over Salesforce users.
- **Zoom agreed to acquire Common Room** (2 July 2026) to sit inside Zoom Revenue Accelerator; Common Room continues standalone for now.

What it means for architecture: the signal layer is being absorbed into larger platforms. Keep scoring, routing and qualification logic documented outside any single tool, and avoid making a tool at acquisition risk the only place a critical rule lives.

## 2. The six-layer model

A 2026 survey of 62 companies' GTM stacks (ColdIQ) found the same four core layers in every stack — data and enrichment, automation, CRM, specialist senders — with Clay in 71% of stacks, n8n in 48%, HubSpot in 39% and Attio in 32%. For programme work (events, partners, product marketing) two more layers matter, giving six:

| Layer | Job | Examples |
|---|---|---|
| 1. System of record | Holds the truth about accounts, contacts, deals, campaigns | Salesforce, HubSpot, Attio; Snowflake or BigQuery as warehouse |
| 2. Data and enrichment | Fills gaps: emails, phones, firmographics, research | Clay, Apollo, Hunter, Cognism, provider APIs |
| 3. Signals | Tells you who is in market now | Website visitor identification, intent data, social listening, product usage, partner overlap |
| 4. Orchestration and agents | Decides what happens next and runs it | Clay Workflows and Account Agents, Cargo, n8n, Make, Zapier, Outreach Agent Studio, HubSpot Breeze Studio, Claude with MCP servers |
| 5. Engagement (senders) | Sends the message | Outreach, Salesloft, HubSpot sequences, Clay Sequencer, Instantly, Smartlead, lemlist, HeyReach |
| 6. Programme-specific | Runs a programme end to end | Events (Swoogo, Luma), partners (Crossbeam, PartnerStack), competitive intelligence (Klue, Crayon), call recording (Gong) |

Analogy: layer 1 is the bank account, layers 2–3 are the information coming in, layer 4 is the person deciding what to do, layer 5 is the post room, layer 6 is the specialist department.

---

## 3. Clay

**What it is:** a spreadsheet-like workbench for enrichment, research and personalisation, now positioning itself as an end-to-end GTM system.

**Notable 2026 capabilities:**
- Waterfall enrichment across 150+ data providers (tries provider A, then B if A finds nothing, and so on).
- Claygent — AI web-research agent; open-weight model options added July 2026.
- Sculptor — natural-language builder and co-pilot for tables and workflows; Sculptor Sandbox Mode (May 2026) lets you review AI-generated columns before they go live and before credits burn.
- Audiences — combines CRM data, signals and enrichment in one view; generally available from June 2026, with SOQL imports from Salesforce, HubSpot deal imports, and reporting on the pipeline and revenue Clay-sourced accounts drove.
- Sequencer — native email sending from Clay. Since September 2026 it requires Launch or above; Growth can buy domains and inboxes for it.
- Account Agents, Workflows, Clay Plugin and command-line tool, Clay MCP server, company and people lookalikes, ad audiences.

**Pricing since 11 March 2026 ("Pricing 3.0") — two meters:**

| Plan | Monthly billing | Annual billing (per month) | Data Credits / month | Actions / month | Notable |
|---|---|---|---|---|---|
| Free | $0 | $0 | 100 | 500 | — |
| Launch | $185 | $167 | 2,500 | 15,000 | Phone enrichment, signals |
| Growth | $495 | $446 | 6,000 | 40,000 | CRM sync, HTTP API, webhooks, web intent, ads |
| Enterprise | Custom | Custom annual | Custom | Custom | — |

- **Data Credits** buy data from the marketplace (from about $0.05 each, cheaper at volume).
- **Actions** meter platform work — an enrichment step, an AI task, an HTTP call, a CRM push (under $0.01 each). Every step that fills in data or runs AI on a row uses one Action.
- Failed lookups no longer cost Data Credits.
- Using your own provider API key removes the Data Credit charge for that provider, but the step still uses one Action.
- Data Credits roll over up to 2× the monthly amount on Launch and Growth; Actions reset every month.
- Each paid plan is two sliders added together. Launch = $60 for 15,000 Actions + $125 for 2,500 Data Credits; Growth = $205 for 40,000 Actions + $290 for 6,000 Data Credits. Growth Action steps published in October 2026: 40,000 ≈ $205, 60,000 ≈ $290, 100,000 ≈ $450, 200,000 ≈ $850 — use these for overage arithmetic.
- **Plan gating is an architecture decision:** CRM sync (Salesforce, HubSpot), HTTP API calls, webhooks and web intent are Growth features. A design that writes back to the CRM from Clay needs Growth, or a different write-back route. Check before designing.
- Clay's guidance: a fully enriched contact typically uses 6–20 Data Credits; emails are cheap, phone numbers expensive.
- Legacy plans (Starter, Explorer, Pro) can stay indefinitely, but the newer features (Audiences, Account Agents, Workflows, Plugin, Sequencer on Audiences) are available to legacy plans only until 31 December 2026.

**Where it fits:** research-heavy enrichment, list and total-addressable-market building, row-level personalisation, rapid prototyping of plays, event and partner list processing.

**Where it breaks:** it is a build-it-yourself surface, so table sprawl and undocumented logic accumulate; orchestration-heavy flows can exhaust Actions quickly (a 10,000-row, four-provider waterfall can consume around 28,000 Actions — nearly double Launch's monthly allowance); it is not a system of record.

## 4. Cargo (getcargo.ai)

**What it is:** a Y Combinator-backed GTM orchestration platform that describes itself as infrastructure for AI agents. SOC 2 Type II.

**Core building blocks:**
- **Data models** — warehouse-hosted tables built from CRM, APIs, webhooks and SQL; can track processed records so plays do not handle the same row twice.
- **Plays** — event-driven automations bound to a data model that fire as rows change (enrich, score, route, write back, notify).
- **Agents** — workers with a prompt, a step budget, an evaluator and a set of permitted tools; can be chained (research → qualify → route).
- Operable from a visual interface, a command-line tool and over MCP; definitions can live as TypeScript in your own code repository. Waterfalls across providers such as Apollo and Cognism.

**Pricing:** credits split across three meters (enrichment, orchestration, storage), bought on a volume slider. Published points have included roughly 1,500 credits ≈ $165/month, 2,500 ≈ $250, 17,000 ≈ $1,190, and 50,000+ from ≈ $3,000; a free trial gives 100 credits. Third-party write-ups disagree on tier names — verify on the pricing page.

**Where it fits:** scale-ups with a GTM engineer or technical RevOps owner, a warehouse or many systems, always-on plays, and a wish to version-control GTM logic.

**Where it breaks:** steep learning curve, few public reviews, and a large price gap between the 2,500- and 17,000-credit points. Overkill for a team of one running a handful of workflows.

## 5. Outreach (Outreach.ai)

**What it is:** sales engagement and revenue workflow platform, now marketed as an agentic AI platform.

**2026 capabilities:**
- Agents and AI hub in the navigation (February 2026); Research Agent with a scheduler for recurring account research; Outreach MCP server so external agents (for example Claude) can read Outreach knowledge and trigger actions.
- Spring release (April 2026): **Omni** conversational agent (including Slack and mobile); **Agent Studio**, a visual canvas with pre-built agent workflow templates that admins configure and deploy (including running Research Agent inside a workflow and acting on deal inactivity); **Meeting Prep Agent**; **Prospect Research Agent**; **Deal Agent** sending suggested field updates to Slack; Deal Alerts.
- AI usage metered by AI credits. Third-party reviews describe Amplify Core, Plus and Pro packaging — verify with Outreach.

**Where it fits:** sales-led teams already running sequences in Outreach who want agents close to sequences and deals.

**Where it breaks:** enrichment depth is shallower than Clay; marketing programmes (events, partners, launches) are not its native territory; enterprise pricing.

## 6. HubSpot and Breeze agents (re-checked 2 December 2026)

**Credits model:** Breeze agents, AI actions in workflows, Data Studio and HubSpot's other credit-based features all draw from one shared HubSpot Credits pool.

| Included HubSpot Credits per month | Starter | Professional | Enterprise |
|---|---|---|---|
| Marketing, Sales, Service, Content or Revenue Hub, or Smart CRM | 500 | 3,000 | 5,000 |
| Data Hub, or the Customer Platform bundle | 500 | 5,000 | 10,000 |

- Allowances do not add up across hubs: the account gets the single highest allowance its subscriptions qualify for. Accounts on HubSpot's flexible seats-and-credits pricing get larger allowances (5,000, 10,000 and 15,000), so ask which pricing model the account is on.
- Extra credits cost $0.01 each, bought as capacity packs (1,000 a month for $10); once extra credits have been bought, pay-as-you-go covers usage beyond the monthly limit.
- Credits reset every month and unused credits expire. If the included credits run out and no extra credits have been bought, credit-based features stop until the reset date.
- Spend limits can be set for the whole account, for each feature and for each activity; features can be paused, and usage reporting shows which action used what.

**Outcome-based agent pricing (from 14 April 2026) and plan gating:**

| Agent or feature | Charge | Plans |
|---|---|---|
| Customer Agent | 50 credits (≈ $0.50) per resolved conversation on text channels | Professional or Enterprise |
| Prospecting Agent | 100 credits (≈ $1.00) for each lead it recommends outreach for, however the lead was enrolled | Starter, Professional or Enterprise of Marketing, Sales, Service, Data or Content Hub; Smart CRM Professional or Enterprise |
| Data Agent, including the AI actions in workflows (custom prompt, research, fill smart property) | 10 credits (≈ $0.10) per prompt per record | Any paid plan; limited on Starter |

- **AI steps inside workflows are not free.** Each AI action in a workflow uses 10 credits. On HubSpot's standard seat-based pricing, rule-based workflow actions (branches, property edits, tasks) use none, which is still a strong reason to keep rule-based logic native. On flexible seats-and-credits pricing every workflow action uses credits (3 each in the lowest volume tier, falling to 0.1 at the highest), so ask which pricing the account is on before costing a rule-heavy workflow. If the account has run out of credits, the custom prompt action fails and writes empty values, so any branch or property edit that reads its output can misroute records without anyone noticing. Give every AI action a branch for empty outputs that routes to a human queue, and alert on it (see `build-test-iterate.md`, sections 2 and 10).
- **Sandbox accounts cannot run Prospecting Agent steps that use credits.** Test those in production on a small, hand-picked enrolment under a feature-level spend limit.
- **Breeze Studio** customises agents; the Breeze Marketplace offers beta agents (for example an account-based marketing landing page agent, a request-for-proposal agent, a sales-to-marketing feedback agent, a customer health agent). The rate sheet already lists credit rates for several beta agents, for example the Inbound agent (1,000 credits, about $10, to qualify one lead in a conversation) and the Nurture agent (10 credits per personalised email). Budget on the listed rate, not on any free beta period.
- **Some features charge every month while switched on.** The rate sheet charges recurring features (such as signal monitoring) on activation and then monthly for as long as they stay enabled. Switch them off when a programme ends.
- Marketing Hub is priced by marketing contacts: records pushed in from enrichment tools can raise the contact tier. Custom objects need Enterprise (verify), so on Professional model things like partners as company records with a type property and associations.
- Warmly's visitor identification and Inbound and TAM (total addressable market) agents will be folded in over time.

**Watch-out:** a Prospecting Agent pointed at a messy database burns credits recommending leads nobody would call. Clean and segment the data before switching agents on.

## 7. Salesforce and Agentforce (checked 2 December 2026)

**Rule-based logic:** use Salesforce Flow for rules on CRM records, and campaign member statuses for event and programme attribution. Flow automation does not appear on the Flex Credits rate card; an Agentforce agent that runs a Flow as one of its actions is charged for that action.

**Ways to pay for Agentforce** (list prices; UK prices where Salesforce publishes them):

| Model | Price | Fits |
|---|---|---|
| Flex Credits | $500 (£400) per 100,000 credits; bought upfront, committed and billed monthly, or pay as you go | Customer-facing and employee agents, metered per action |
| Conversations | $2 (£1.60) per conversation | Customer-facing agents |
| Agentforce add-ons for Sales, Service, and Field Service and Operations | $150 per user per month ($175 for the Industries clouds) | Unmetered agent use by employees who hold the licence |
| Agentforce User License | $5 (£4) per user per month, plus Flex Credits for usage | Metered agent access for every employee |
| Max Edition | Includes the add-on and 2.75 million Flex Credits per Salesforce organisation per year | Larger Sales or Service organisations |
| Salesforce Foundations | Free | Agentforce Builder and Prompt Builder, to start building |

**Flex Credits rules** (rate card updated 30 November 2026):

- A standard or custom agent action uses 20 credits (≈ $0.10, £0.08); a voice action uses 30. Prompts sent to a model use 2, 4 or 16 credits each by prompt class (basic, standard or advanced), on editions that no longer use Einstein Requests.
- An action is charged every time it runs, whether the agent chose it while reasoning or a script called it. Utilities such as handing over to a person, setting a variable or switching topic are not charged.
- In sandboxes and scratch organisations an action uses 16 credits instead of 20: testing is cheaper, not free.
- Credits must be used before the order end date; nothing rolls over. Consumption is tracked in Digital Wallet.
- Flex Credits need Salesforce Foundations, available on Enterprise, Performance, Unlimited and Developer editions.
- Some standard actions will need a Sales or Service add-on for each user who uses them. Salesforce says this is not yet enforced, so check before building a design around them.
- Data 360 processing (rows prepared, unified, segmented, activated or queried) is metered separately on the same rate card. Count it when an agent works from unified data.

**Agentforce Engagement** (previously called Agentforce Lead Nurturing): the sales development agent that emails and replies to leads on behalf of reps.

- Needs Enterprise, Performance or Unlimited edition with Sales and Einstein for Sales. The agent runs as its own user with an Einstein Agent licence, and its emails are logged through Einstein Activity Capture, which needs each rep's own email connection.
- The metering is chosen during setup. **Leads Worked:** a flat 400 Flex Credits (≈ $2) for each unique person the agent responds to, counted once in a rolling 30 days across channels. **Per action:** 20 credits per action, plus data usage. Salesforce says Leads Worked costs less for most customers. The break-even is 400 ÷ 20 = 20 actions per lead in 30 days, before data usage: measure the real figure in Digital Wallet during a pilot before choosing.
- The marketing-side Buyer Engagement agent needs Marketing Cloud Next Advanced edition.

**Where it fits:** Salesforce-native teams who want agents to work inside the CRM, where the records, permissions and audit trail already live.

**Where it breaks:** a design that lets the agent do lookups and rules a Flow could do pays 20 credits for each one. The rate card was reissued several times during 2026, so quote figures with the date checked.

## 8. n8n

**What it is:** open-source workflow automation with a visual canvas and a self-hosting option.

**Pricing — execution-based** (one execution = one complete workflow run, however many steps):

| Plan | Monthly | Executions / month |
|---|---|---|
| Starter | €24 | 2,500 |
| Pro | €60 | 10,000 |
| Business | €800 | 40,000 |
| Enterprise | Custom | Custom |

Roughly 17% off on annual billing. Since April 2026 every plan has unlimited workflows and users. The self-hosted Community Edition is free with unlimited executions (you pay for hosting). n8n Cloud is hosted in Frankfurt, useful for EU data residency. AI Workflow Builder credits are a separate allowance from executions.

**AI capability:** AI Agent node (built on LangChain) that can call any other node as a tool, memory and vector store nodes, an MCP Client node for connecting to MCP servers, and human-in-the-loop approval for agent tool calls (January 2026).

**Where it fits:** joining many systems, custom APIs, high volumes, cost-sensitive teams, EU data residency, Claude-powered agents that need approval gates.

**Where it breaks:** it has no built-in GTM concepts (no notion of account, contact or play — you model them); ownership can drift to a data or engineering team, putting GTM back in a ticket queue; polling triggers burn executions — use webhooks.

## 9. Zapier and Make

- **Zapier** is task-based: every step in a Zap counts as a task. Paid entry around $19.99/month (annual) for 750 tasks. Zapier Agents is a separate product that calls Zaps. Best for low-volume glue owned by non-technical teams.
- **Make** is a visual builder metered by operations or credits, with an AI Agents module — verify current pricing.
- Rule of thumb from 2026 comparisons: for technical teams, n8n becomes clearly cheaper from roughly 5,000 workflow runs a month.

## 10. Signal tools

| Tool | What it watches | Price signal (verify) |
|---|---|---|
| Unify | Website, research and social signals for warm outbound | Free tier, then about $20 rising to $60 per seat per month (August 2026) |
| Trigify | LinkedIn post engagement, topics, tracked accounts | From about $40/month |
| Common Room | Multi-source: social, community, product, web | Essential about $2,100–2,500/month billed annually; Zoom acquisition pending |
| Warmly | Person-level website visitor identification | Now part of HubSpot |
| 6sense, Bombora | Third-party intent | Verify |

## 11. Partner ecosystem — Crossbeam

- Maps account overlap with partners (your prospects who are their customers, and so on) and surfaces ecosystem-qualified leads.
- **Clay integration:** import overlapping accounts into a Clay table or enrich a company with partner data (partner owner, populations, record fields from the account overlaps endpoint). Requires Crossbeam's Supernode plan; Clay-side plan gating has changed with the 2026 repackaging — verify.
- **Crossbeam MCP** (read-only) gives AI clients overlaps, a single-account view, partner health metrics (overlap counts, open deals, win rate, recency), partner recommendations on an open opportunity and recent ecosystem activity.
- **August 2026 release:** Crossbeam Agents watch for a condition (for example a new mutual customer, or a partner closing a deal on a shared account) and post to Slack; Partner Invitations and Open Data Partners are generally available; an integration seat type for managing data connections.

## 12. Events platforms

- **Swoogo** — registration and event management. Typical integration pattern with Salesforce, HubSpot or Marketo: one CRM campaign per event; registrant status synced as Registered, Attended, No-show or Cancelled; no-show follow-up tasks; post-event survey answers written to the contact. Often wired through an integration platform; custom registration fields vary per event, so field mapping needs a per-event check.
- **Luma** — lightweight community and meetup events with an API and webhooks; good for community and ecosystem programmes.
- **Clay for events** — Clay's own playbook for event sign-ups scores registrants against the ideal customer profile with AI first and enriches only the best fits. Sculptor can assemble lists of companies linked to a public event; coverage depends on how public the attendee data is, and legality depends on the source's terms (see the compliance reference).

## 13. Senders for cold email and LinkedIn

Instantly, Smartlead and lemlist (email) and HeyReach (LinkedIn) are common specialist senders; Clay Sequencer is the native option inside Clay. Keep cold sending on separate domains and inboxes. LinkedIn's terms prohibit automated tools on its platform, so LinkedIn automation carries account-restriction risk — say so when recommending it. Prices not checked here — verify.

## 14. Product marketing tools

Competitive intelligence (Klue, Crayon), call recording and conversation intelligence (Gong), sales enablement content hubs (Highspot, Seismic), product change sources (Jira, Linear, changelogs). Not priced here — verify. In many stacks the cheapest competitive monitoring is a scheduled Claygent or n8n agent summarising competitor pages, with a product marketer approving the digest.

## 15. Quick selection guide

| If the job is… | Start with | Because |
|---|---|---|
| Rules on CRM records only (routing, status changes, reminders) | Native HubSpot workflow or Salesforce Flow | No credits, one system, easiest to maintain |
| Enrich and research a list, personalise per row | Clay | Waterfalls, Claygent and row-level AI in one place |
| Always-on plays across many systems with agents, owned by an engineer | Cargo | Data models plus plays plus agents, version-controlled |
| Glue many systems or custom APIs at volume, or EU hosting | n8n | Execution pricing, self-host option, agent nodes with approval |
| Two or three apps, low volume, marketer-owned | Zapier or Make | Fastest to set up, no engineering |
| Agents inside the sales engagement flow | Outreach Agent Studio | Agents sit next to sequences and deals |
| Agents on HubSpot data for a HubSpot-native team | Breeze agents | Native data, outcome pricing — clean data first |
| Agents on Salesforce data for a Salesforce-native team | Agentforce, with Flow doing the rules | Native data and permissions; every agent action is metered, Flow is not |
| Partner overlap into pipeline | Crossbeam plus Clay or the Crossbeam MCP | Overlap data where the outreach is built |

---

## 16. Sources for sections 6 and 7 (read 2 December 2026)

- HubSpot, *HubSpot Credits: pricing, usage and spend limits*: https://www.hubspot.com/products/artificial-intelligence/credits
- HubSpot, *Products and Services Catalog* (included credits, rate sheet, agent plan gating): https://legal.hubspot.com/hubspot-product-and-services-catalog
- HubSpot, *Flexible Seats-and-Credits Pricing Product and Services Catalog Supplement*: https://www.hubspot.com/flexible-seats-and-credits-pricing-supplement
- HubSpot, *Customer Agent and Prospecting Agent: now you pay when the task is complete* (13 April 2026): https://www.hubspot.com/company-news/hubspots-customer-agent-and-prospecting-agent-now-you-pay-when-the-task-is-complete
- HubSpot Knowledge Base, *Use AI actions to manage data in workflows* (updated 28 September 2026): https://knowledge.hubspot.com/workflows/use-ai-to-manage-data-in-workflows
- HubSpot Knowledge Base, *Enroll contacts to prospecting agent* (updated 1 December 2026): https://knowledge.hubspot.com/prospecting/use-the-prospecting-agent
- Salesforce, *Agentforce Pricing*: https://www.salesforce.com/agentforce/pricing/
- Salesforce, *Flex Credits Rate Card* (updated 30 November 2026): https://www.salesforce.com/en-us/wp-content/uploads/sites/4/assets/pdf/agentforce/Flex-Credits-Rate-Card-11.3.2026.pdf
- Salesforce Help, *Flex Credits Billable Usage Types*: https://help.salesforce.com/s/articleView?id=ai.usage_flex_credits.htm&type=5
- Salesforce Help, *Set Up Agentforce Engagement* and *Leads Worked Billable Usage Types*: https://help.salesforce.com/s/articleView?language=en_US&id=sales.einstein_sdr_setup.htm&type=5 and https://help.salesforce.com/s/articleView?id=mktg.mktg_leads_worked_billable_usage_types.htm&language=en_US&type=5
