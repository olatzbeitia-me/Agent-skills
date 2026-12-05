# 2026-12-05: marketing-performance-audit

**Date:** 5 December 2026
**Agent:** [marketing-performance-audit](../marketing-performance-audit/)
**Why this agent:** every agent has been reviewed at least once. `marketing-leadership-development` has an open `improve/` pull request, so it counts as reviewed today; of the rest, this agent's last review (22 November 2026) is the oldest.

## What changed

1. **AI answers in search added to the audit (missing method step, new guardrails).** The search step covered rankings, the content library and share of search, but never asked whether AI answers name or cite the company. A new reference file, `references/ai-search-answers.md` (86 lines, with contents and sources), sets out:
   - why it matters, with 2 buyer surveys that disagree on scale and agree that buyers check AI answers against trusted sources;
   - how Google's AI Overviews and AI Mode and ChatGPT search pick their sources, and which of the owner's controls an outsider can see (robots.txt rules, `noindex` and snippet settings) and cannot see (Google's new Search generative AI control in Search Console);
   - a 6-step method: a fixed set of buyer questions built partly from the buying situations already mapped in `demand-proxies.md`, a recording table, patterns across the set rather than single answers, and a settings check before reading anything into absence;
   - what the public check cannot show (clicks and impressions, which only the company's Search Console report shows) and a question a candidate or agency can ask instead;
   - traps: absence read as weakness, `Google-Extended` or `GPTBot` blocks read as removal from search answers, and recommending llms.txt files, special markup or content rewritten for AI as the route into Google's AI features.

   `SKILL.md` gains the check in the search step, a "presence in AI answers" proxy, 2 traps and a line in the final check. `channel-sources.md` points to the new file and adds AI visibility trackers to the paywalled tools.
2. **Ad library entries corrected against the platforms' own documentation (outdated or missing platform facts).** LinkedIn's Ad Library covers ads from 1 June 2023 and keeps each for 1 year after its last impression, so an empty result means "nothing shown in roughly the past year", not "never advertised". It hides restricted ads' preview, advertiser and payer, and for ads targeted at the European Union it shows whether predictive audiences or audience expansion were switched on. Microsoft's Ad Library records impressions in the European Union and European Economic Area from June 2023, can be searched by words in the ad copy, shows first and last dates, an impressions range and a country split, and its end date can lag 1 to 3 days. `channel-sources.md` now has its own sources list for the re-checked entries.
3. **Description rewritten in the third person, with an AI answers trigger (clearer description).** It now starts "Audits…" rather than "Audit…", lists AI search answers among the evidence, and adds "asks how visible a company is in AI answers such as Google's AI Overviews or ChatGPT search" to the triggers. At 548 characters it stays within the 1,024-character limit.

`SKILL.md` grows from 139 to 142 lines; the detail sits in `references/`.

## Why

- Google's guide to optimising for its generative AI features (updated 2 December 2026) says AI Overviews and AI Mode are rooted in its core ranking systems, retrieve pages from the search index and may run many related searches ("query fan-out"). It says llms.txt files, special markup and chunked content are not needed and that Google Search ignores llms.txt, and it treats "answer engine optimisation" and "generative engine optimisation" as search engine optimisation. An audit that recommends those tactics for Google would mislead the reader, so the skill now warns against it.
- Google's AI features page says AI Overviews often do not appear and that AI Overviews and AI Mode may use different models, so answers and links differ between them. That is why the method asks for patterns across a fixed question set, tool by tool, and treats each run as a dated snapshot.
- Google's page on generative AI controls (updated 24 November 2026) and its Google-Extended page separate 4 controls: `noindex` and snippet settings (visible in page source), the new Search generative AI control in Search Console (not visible), and `Google-Extended`, which Google says does not affect inclusion in Search. OpenAI's crawler documentation says sites that block `OAI-SearchBot` are not shown in ChatGPT search answers, while `GPTBot` governs training only. Together these give the settings check and stop the agent reading a training opt-out as a search opt-out.
- Search Console Help says the Generative AI performance report reached all properties by 31 August 2026, with clicks, impressions and click-through rate from AI Overviews and AI Mode, excluding the Gemini app. So traffic from AI features is knowable, but only to the company, which turns a gap in public evidence into a sharp interview or pitch question.
- Forrester's survey of nearly 18,000 business buyers (January 2026) found 94% used AI during their buying process; Gartner's survey of 645 business buyers (May 2026) found 45% used generative AI in a recent purchase, mainly to gather information on vendors and products. The gap shows how much these figures depend on the question asked, so the skill quotes both with their samples and tells the agent not to apply either to a particular category. Both found buyers validate AI answers with trusted sources (Forrester: peers, product experts and analysts; Gartner: 69% prefer to check with a sales representative), which is why the method records the third-party sources each answer cites.
- LinkedIn's and Microsoft's documentation showed coverage windows the reference lacked. Without them the agent could read an empty LinkedIn result as "never advertised" when the library only keeps a year of history.
- Anthropic's skill authoring guidance says descriptions should always be written in the third person and should include the key terms that decide when a skill is used. This was one of only 2 agents in the repository still written in the imperative, and it lacked any trigger for questions about AI search visibility.

## Considered and rejected

- **A share-of-buyers figure for AI use in the reference without the other survey alongside it.** Either figure alone would overstate or understate the trend; both are quoted with their sample sizes and dates, and the agent is told to apply neither to a specific category.
- **Saying that the same question asked twice can produce a different answer.** It is widely reported, but none of the sources read in this run states it. The method asks for patterns across a question set and dated snapshots, which rests on what Google does say.
- **Meta Ad Library's searchable database of branded content (paid partnerships).** Meta's Transparency Center page describing it is dated August 2023, older than this review's 12-month preference for platform features, so the entry was left unchanged.
- **TikTok Commercial Content Library.** Its support page could not be loaded in this run, so the entry was not re-checked.
- **Bing Webmaster Tools reporting on Copilot citations.** No Microsoft documentation was read in this run, so it is not mentioned.
- **Replacing the "60 to 90 days" ad longevity heuristic.** It has no cited source, but no reputable source found in this run gives a better figure. Flagged for a future review rather than swapped for another unsourced number.
- **Third-party articles on Search Console's AI reporting and "AI visibility" vendor blogs** that ranked highly in search. Skipped in favour of Google's own documentation.

## Noticed outside this agent

- `course-generator-handwritten` is now the only agent whose description is written in the imperative; its 17 November review chose to leave it.

## Sources

- Google Search Central, *Optimizing your website for generative AI features on Google Search* (last updated 2 December 2026): https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- Google Search Central, *AI features and your website* (last updated 10 December 2025): https://developers.google.com/search/docs/appearance/ai-features
- Google Search Central, *Control how your content is used for generative AI at Google* (last updated 24 November 2026): https://developers.google.com/search/docs/fundamentals/gen-ai-controls, and *Overview of the Google-Extended token*: https://developers.google.com/crawling/docs/google-extended
- Search Console Help, *Generative AI performance report (Search)*: https://support.google.com/webmasters/answer/16984139?hl=en
- OpenAI, *Overview of OpenAI Crawlers*: https://platform.openai.com/docs/bots
- Forrester, *The State Of Business Buying: Risk-Averse Buyers Demand Proof, Not Promises* (21 January 2026): https://www.forrester.com/blogs/state-of-business-buying-2026/
- Gartner, *Gartner Survey Finds 69% of B2B Buyers Turn to Sales Reps to Validate AI-Generated Insights* (20 May 2026): https://www.gartner.com/en/newsroom/press-releases/2026-05-20-gartner-survey-finds-sixty-nine-percent-of-b-two-b-buyers-turn-to-sales-reps-to-validate-ai-generated-insights
- LinkedIn Marketing Solutions Help, *LinkedIn's Ad Library*: https://www.linkedin.com/help/lms/answer/a1517918, and LinkedIn Help, *Ad Library targeting parameters and impressions*: https://www.linkedin.com/help/linkedin/answer/a1620070
- Microsoft Learn, *Ad Library API*: https://learn.microsoft.com/en-us/advertising/guides/ad-library-api
- Anthropic, *Skill authoring best practices*: https://docs.claude.com/en/docs/agents-and-tools/agent-skills/best-practices
