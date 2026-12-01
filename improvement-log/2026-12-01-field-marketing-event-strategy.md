# 2026-12-01: field-marketing-event-strategy

**Date:** 1 December 2026
**Agent:** [field-marketing-event-strategy](../field-marketing-event-strategy/)
**Why this agent:** Every agent has been reviewed once. abm-account-prioritisation and course-generator-handwritten have open `improve/` pull requests, so count as reviewed today. Of the rest, this agent's last review (18 November) is the oldest. 2 `improve/` pull requests were open, below the limit of 3.

## What changed

1. **Follow-up email rules by country (new guardrail).** `references/regional-norms.md` said only that follow-up "relies on consent or another lawful basis". It now explains that whether a marketing email to a work address needs prior consent depends on the country, and gives the 3 positions most relevant to European event plans, each from the regulator or the statute:
   - **United Kingdom:** no consent is needed under the Privacy and Electronic Communications Regulations for emails to staff at companies and other corporate bodies, but sole traders and some partnerships count as individuals; the UK General Data Protection Regulation still applies (lawful basis, notice at collection, right to object); marketing calls must be screened against both telephone preference registers. Marked as under review.
   - **France:** business-to-business email prospecting does not always need consent, if the message relates to the person's job, they were told where their details came from and why, and they can object easily.
   - **Germany:** marketing email needs the recipient's prior express consent, with no exception for business addresses beyond a narrow existing-customer rule. A badge scan alone is not express consent.

   The general section tells Claude to check each attendee country's rule before the event, and either apply the strictest rule or route follow-up by country. It also says not to assume Austria or Switzerland follow Germany. `SKILL.md` step 7 adds the country rules to every event's sales plays (1 line). `references/sales-plays.md` adds the check before routing and in the cold-lead tier. `references/contracts-and-vendors.md` asks that the lead capture app can record an explicit opt-in.
2. **A sourced all-in cost for exhibiting.** `references/event-formats.md` replaces the unsourced rule that exhibiting costs "two to three times the space price" with AUMA's survey data on German trade fairs. In 2024/25, stand rent and running costs were about 35% of exhibitor spending at international and national fairs, before the exhibitor's own staff time. In the 2018 study, which included staff costs, rent and basic costs were 21%. That gives a cash cost of roughly 3 times rent and running costs, and roughly 5 times on the 2018 basis. The space price alone is a smaller base still, so the old rule sits at or below the bottom of the evidence. The cost criterion in the `SKILL.md` scoring table now says so and points to the file.
3. **Audited attendance figures.** `references/research-playbook.md` adds a step: prefer independently audited figures, and read their definitions. For German trade fairs, FKM-certified visitor numbers exclude stand staff and press but count admissions (at most one per visitor per day), so a 3-day visitor can count 3 times. The separate total participant figure counts people once but includes exhibitor staff and press. Where certified, FKM's visitor structure (sector, company size, area of responsibility, professional position, say in purchasing) is direct evidence for the "buyer match" score. The accuracy rules in `SKILL.md` gain one sentence pointing to this.

`SKILL.md` grows from 177 to 178 lines; the detail sits in the reference files, each with its own sources list.

## Why

- The previous review deferred more precise UK rules because the regulator's business-to-business guidance was under review. It still is (the update is planned for winter 2026/27), so the UK text stays at the level the regulator states today and says it is under review. The bigger gap was the cross-country difference. The skill plans events across regions and builds consent into badge scanning, but said nothing about how far the rules differ. A team following UK habits after a German trade fair would be emailing people without the consent German law requires.
- The French regulator's page was updated on 10 June 2026 and sets out the business-to-business conditions clearly. The German statute text is unambiguous: its phone rule distinguishes consumers from business contacts, its email rule does not.
- The "two to three times" rule fed directly into the scoring criterion for cost per qualified meeting (20% of the weighted score) and the budget section of the output. AUMA's figures, from surveys of exhibitors at German fairs, suggest it understates the all-in cost, especially once staff time is counted. That makes trade shows look cheaper per meeting than they are.
- The skill already told Claude to discount organiser attendance figures, but gave no way to find better ones. FKM's definitions show that even audited "visitor" numbers can count daily admissions rather than people, which matters when estimating how many real buyers will be in the hall.

## Considered and rejected

- **Waiting for the UK regulator's revised guidance before changing anything.** Rejected for the cross-country point, which does not depend on the UK revision. The UK paragraph is limited to what the regulator currently says and flagged as under review.
- **Rules for Austria, Switzerland, the Netherlands and other countries.** Not researched in this run. The skill now says to check each country rather than assuming the German or UK rule; extending the list is a candidate for a future review.
- **Saying that a personal reply to a request made at the stand is not marketing.** Drafted and removed: none of the sources read states this, so it is left to the company's legal team.
- **AUMA's average spend per exhibitor (about €64,000 at international and national German fairs in 2024/25) as a default budget.** Rejected: it averages every stand size and sector, so it is no guide to a specific package. The cost shares are more useful because they scale with the stand.
- **A North American cost breakdown.** No current public breakdown from a recognised research body was found in this run. The North America section already warns about official contractors and material handling.
- **AUMA's guidance on lead management and trade fair portfolio analysis.** The skill already covers both (scoring, sales plays, keep, change or drop), so no change.
- **FKM's figure that 20 to 30% of visitors at established fairs are first-time visitors.** Interesting, but it would not change any step in the method.

## Noticed outside this agent

- Nothing new. The README typo flagged in earlier reviews has been fixed.

## Sources

- Information Commissioner's Office, *Business-to-business marketing*: https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/business-to-business-marketing/
- Information Commissioner's Office, *Direct marketing and privacy and electronic communications: plans for new and updated guidance* (update due winter 2026/27): https://ico.org.uk/about-the-ico/what-we-do/our-plans-for-new-and-updated-guidance/direct-marketing-and-privacy-and-electronic-communications/
- Commission nationale de l'informatique et des libertés, *Communications par voie électronique aux prospects et clients : quelles règles respecter ?* (10 June 2026): https://www.cnil.fr/fr/communication-electronique-quelles-regles
- Federal Ministry of Justice, *Gesetz gegen den unlauteren Wettbewerb*, section 7: https://www.gesetze-im-internet.de/uwg_2004/__7.html
- AUMA, *Der Messe-Effekt: Wertschöpfung, Wachstum, Wettbewerbsfähigkeit* (Prognos study of the 2024/25 trade fair years): https://www.auma.de/fileadmin/publikationen/auma-studie-wirtschaftliche-bedeutung-messewirtschaft-deutschland.pdf
- AUMA, *Messelexikon*, entry "Messekosten" (2018 ifo Institute study, AUMA Edition 49): https://www.auma.de/messelexikon/lexicon/M/?cHash=b4d12dafac644bc86192e958e5fc8783
- AUMA, *Erfolgreiche Messebeteiligung: ein Leitfaden in neun Kapiteln* (used for the role of FKM-certified figures in the AUMA database, and checked against the skill's existing method): https://www.auma.de/fileadmin/publikationen/auma-erfolgreiche-messebeteiligung-leitfaden-in-neun-kapiteln.pdf
- AUMA, *Messekosten-Checkliste*: https://www.auma.de/fileadmin/dateien/formulare/auma-messekosten-checkliste.pdf
- FKM, *Definitionen der Messebegriffe*: https://www.fkm.de/objektive-messedaten/fragen-antworten-messebegriffe/
- FKM, *Using exhibition data*: https://www.fkm.de/en/using-exhibition-data/
