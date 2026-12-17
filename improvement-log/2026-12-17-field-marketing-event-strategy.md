# 2026-12-17: field-marketing-event-strategy

**Date:** 17 December 2026
**Agent:** [field-marketing-event-strategy](../field-marketing-event-strategy/)
**Why this agent:** abm-account-prioritisation and course-generator-handwritten have open `improve/` pull requests, so count as reviewed today. Of the rest, this agent's last review (1 December) is the oldest. 2 `improve/` pull requests were open, below the limit of 3.

## What changed

1. **Follow-up email rules for the United States and Canada.** The North America section of `references/regional-norms.md` said only that Canada's anti-spam legislation "governs follow-up emails", and said nothing about the United States. It now sets out both, from the regulators' own guidance:
   - **United States:** the CAN-SPAM Act applies to business-to-business email but does not require prior consent. Every commercial email needs accurate sender details, an honest subject line, a statement that it is an advertisement, a physical postal address and a clear opt-out, honoured within 10 business days. The company stays responsible when an agency or partner sends for it.
   - **Canada:** consent is needed, including between businesses, and the law applies to messages received in Canada from abroad, so it covers Canadian attendees met at a show in the United States. The regulator's own example of implied consent is a business card handed over at a trade show, with conditions (no refusal at the time, message relevant to the person's role). The guidance does not mention badge scans, so the skill says not to treat a scan alone as equivalent. A request for information gives 6 months of implied consent, a purchase or contract 2 years. The business-to-business exemption needs an existing relationship between the organisations, not one conversation at a stand. The sender has to prove consent.
2. **Follow-up email rules for Austria.** The skill told Claude not to assume Austria follows Germany but gave no Austrian rule. It now summarises section 174 of the Telecommunications Act 2021: marketing email and text messages need the recipient's prior consent, with no line drawn between consumers and businesses; the only exception covers the sender's own customers; addresses on the national opt-out register kept by the telecoms regulator are excluded. Switzerland is marked as not covered, with a pointer to the relevant article.
3. **A record of how each contact was collected (new guardrail).** `references/regional-norms.md` adds a general rule: for every contact, record the event, the date, the capture method and what the person agreed to receive. `SKILL.md` step 7 now asks for that record in every event's sales plays (1 line changed, still 178 lines). `references/sales-plays.md` holds back marketing emails to contacts in consent-first countries until the record is complete. `references/contracts-and-vendors.md` asks that the lead capture app stores date, event and capture method, not only the opt-in.

The UK paragraph is unchanged; its source note now records that the regulator's guidance was still marked as under review on 17 December 2026.

## Why

- The skill plans events across named regions, and North America holds many of the largest shows. A team using UK templates after a show in the United States could miss the postal address and advertisement statement the United States requires. A team treating Canadian contacts like UK corporate contacts would be emailing without the consent Canada requires, and without the evidence it would need to show if challenged.
- The Canadian regulator's guidance speaks directly to trade-show contacts, which is rare and directly useful: it says what a business card does and does not allow, and suggests a dated confirmation email as evidence.
- The 1 December review left Austria as an open question inside the skill ("check each separately"). The statute is short and clear, so the gap could be closed from the primary source.
- Both Canada (burden of proof on the sender) and the German and Austrian consent rules make the capture record the thing that decides whether a lead list can be emailed at all. The skill asked for an opt-in but not for the context of capture.

## Considered and rejected

- **Switzerland.** The official consolidated text could not be fetched in this run; the only copy reached was a 2012 version. Not used for a rule; the skill now says Switzerland is not covered and where the rule sits.
- **The Netherlands and other countries.** Not researched in this run. The general rule now tells Claude to check any other country rather than borrow a neighbour's rule. A candidate for a future review.
- **Treating a badge scan as a business card in Canada.** The regulator's pages do not mention badge or lead scanning, so the skill does not claim it.
- **A time limit for business-card consent in Canada.** The guidance says implied consent is generally time-limited but gives no period for this route. None was invented.
- **Penalty amounts.** The United States figure is adjusted for inflation each year and would go stale; it would not change any step in the method.
- **State privacy laws in the United States.** Not researched; outside what a follow-up email rule needs at this level of detail.
- **Moving unrecorded leads to the cold tier.** Drafted and replaced: it would delay a hot lead's agreed next step. The rule now holds back marketing emails only.
- **Changes from Forrester's 2026 events research.** The June 2026 post reports fewer and smaller events, more interactive formats, a rise in planned virtual events, net-new lead generation as the main objective for over half of organisations (which Forrester warns narrows the value events show), and higher satisfaction where the event platform is deeply integrated with the sales and marketing systems (62% against 37%). The skill already covers each point: tiers that favour fewer, better events; a format mix with roundtables and workshops; event jobs beyond lead generation; same-day lead upload and an end-to-end lead capture test. No change.
- **Forrester's paid reports on event budgets and event measurement.** Only titles and short summaries are public, so not used.

## Noticed outside this agent

- Nothing new.

## Sources

- Federal Trade Commission, *CAN-SPAM Act: A Compliance Guide for Business* (August 2023, updated July 2025): https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business
- Canadian Radio-television and Telecommunications Commission, *Guidance on Implied Consent* (modified 5 August 2024): https://crtc.gc.ca/eng/com500/guide.htm
- Canadian Radio-television and Telecommunications Commission, *Frequently Asked Questions about Canada's Anti-Spam Legislation* (modified 26 February 2026): https://crtc.gc.ca/eng/com500/faq500.htm
- Government of Canada, Spam Reporting Centre, *Getting consent to send email*: https://www.fightspam.gc.ca/eic/site/030.nsf/eng/00008.html
- Rechtsinformationssystem des Bundes, Telekommunikationsgesetz 2021, section 174 (in force since 1 November 2021): https://www.ris.bka.gv.at/eli/bgbl/i/2021/190/P174/NOR40238632
- Wirtschaftskammer Österreich (Austrian Economic Chamber), guidance on email, fax and telephone marketing under the Telecommunications Act (status 20 February 2023): https://www.wko.at/service/wirtschaftsrecht-gewerberecht/E-Mail-Fax-Telefonwerbung-Telekommunikationsgesetz-Detail.html
- Information Commissioner's Office, *Business-to-business marketing* (checked for updates; still under review): https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/business-to-business-marketing/
- Information Commissioner's Office, *Direct marketing and privacy and electronic communications: plans for new and updated guidance* (lists an update to its small-organisation advice, due winter 2026/27): https://ico.org.uk/about-the-ico/what-we-do/our-plans-for-new-and-updated-guidance/direct-marketing-and-privacy-and-electronic-communications/
- Forrester, Conrad Mills and Rosa Tardio, *The Next Era Of B2B Events: Eight Data-Backed Shifts Defining 2026* (25 June 2026; considered, no change): https://www.forrester.com/blogs/the-next-era-of-b2b-events-eight-data-backed-shifts-defining-2026/
- Swiss Federal Act against Unfair Competition, article 3 (2012 version via WIPO Lex; considered, not used): https://www.wipo.int/wipolex/en/text/480699
