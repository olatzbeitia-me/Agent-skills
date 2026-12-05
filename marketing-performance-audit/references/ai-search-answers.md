# AI answers in search: is the company named and cited?

Read this before the search presence check (section 3 of the audit) and before judging it (section 4). It covers why the check matters, how the main AI search features pick their sources, a method that works from public evidence, and what the check cannot show. Checked December 2026. These features change quickly: if what you see differs from this file, trust what you see and say so in the briefing.

## Contents
1. Why it belongs in the audit
2. How the main features choose what to show
3. Method
4. What the public check cannot show
5. Traps
6. Sources

---

## 1. Why it belongs in the audit

Business buyers now use AI tools while researching purchases, but surveys disagree on how many:
- Forrester's Buyers' Journey Survey of nearly 18,000 business buyers (reported January 2026) found 94% used AI at some point in their buying process.
- Gartner's survey of 645 business buyers (reported May 2026) found 45% had used generative AI in a recent purchase, mainly to gather information on vendors and products.

The 2 studies asked different questions of different samples, so quote neither as the share of buyers in the category being audited.

Both found that buyers check AI answers against sources they trust. Forrester names peers, product experts and industry analysts, and found buyers more likely to engage with a provider on the strength of expert information than of AI tools. Gartner found 69% prefer to validate AI-generated insights with a sales representative. So the sources an AI answer leans on (review sites, analysts, trade press, forums, video) matter as much as whether the company's own site appears. This check therefore feeds the third-party coverage step as well as the search step.

## 2. How the main features choose what to show

**Google AI Overviews and AI Mode.** Google's documentation says both are built on its core search ranking and quality systems:
- They retrieve pages from Google's search index to ground the answer, and show links to the pages that support it. They may also run many related searches across subtopics (Google calls this "query fan-out") and draw on the results.
- To be eligible as a supporting link, a page must be indexed and eligible to show in Google Search with a snippet. There are no extra technical requirements.
- Google says no special files (such as llms.txt), markup or structured data are needed, that its search ignores llms.txt files, and that content does not need splitting into small chunks. It treats "answer engine optimisation" and "generative engine optimisation" as ordinary search engine optimisation.
- AI Overviews appear only where Google judges they add something, so on many searches there is none. AI Overviews and AI Mode may use different models, so the same question can bring different answers and links in each.

**Controls a site owner has, and which of them you can see.** Google lets owners manage Search, AI training and AI grounding separately:
- Rules addressed to `Googlebot` in robots.txt control crawling for all of Google Search, AI features included. Visible: read the domain's `/robots.txt`.
- `noindex` keeps a page out of Google Search entirely, AI Overviews and AI Mode included. `nosnippet` and `max-snippet` limit what Google shows from a page and can stop its content being used as a direct input to AI Overviews and AI Mode; `data-nosnippet` does the same for a passage. Visible: in the page source, where you can read it.
- The Search generative AI control in Search Console lets an owner stay in Google Search but exclude the site's links and content from AI Overviews and AI Mode. Not visible from outside.
- `Google-Extended` in robots.txt limits training and grounding for Google's AI products outside Search, such as the Gemini app. Google says it does not affect inclusion in Google Search, so blocking it does not take a site out of AI Overviews or AI Mode.

**ChatGPT search.** OpenAI's documentation says sites that block `OAI-SearchBot` in robots.txt are not shown in ChatGPT search answers, although they can still appear as navigational links. `GPTBot` is a separate setting that governs use in training, not search answers. Visible: in `/robots.txt`.

For any other assistant the industry's buyers use, check its own crawler documentation before reading anything into absence.

## 3. Method

1. **Write the questions.** Draft 5 to 10 questions a buyer in the given industry would ask before drawing up a shortlist. Use the buyer's words, not the company's name: category questions ("which tools help with…"), problem questions, and questions built from the buying situations mapped in `demand-proxies.md` section 3. Add 1 or 2 comparison questions that name the company and a competitor. Keep the wording fixed so the check can be repeated later.
2. **Run them where you can reach the tools.** Google AI Mode, the AI Overview on the ordinary results page where one appears, ChatGPT with search, and any assistant the industry's buyers are known to use. Set the region to the markets checked. Record the tool, region and date for every run.
3. **Record each answer.** For every question and tool: is the company named; is its site a supporting link, and which page; which competitors are named; which third-party sources are cited (review sites, analysts, trade press, forums, video); and is what the answer says about the company accurate and current. Outdated pricing, a retired product or an old positioning line in an answer is a finding in its own right.
4. **Read patterns, not single answers.** Run each question in each tool and report across the set: how many questions name the company against each competitor, and which sources recur. A single answer is an anecdote.
5. **Check the settings before concluding anything from absence.** Read `/robots.txt` for rules addressed to `Googlebot` and `OAI-SearchBot`, and check the page source of the homepage and 1 or 2 key pages for `noindex`, `nosnippet` or `max-snippet`. A deliberate block is a strategic choice to report, not a failure to rank. Note `Google-Extended` and `GPTBot` blocks too, but only as a stance on AI training: they do not explain absence from search answers.
6. **When the tools cannot be reached from this session**, which is common for AI Mode, record the channel as "not checked" and give the user the question list and the recording table so they can run it themselves.

Recording table:

```
Question | Tool | Region | Date | Company named? | Company page cited | Competitors named | Third-party sources cited | Accuracy notes
```

How to report it: Observed for what each answer showed, with tool, region and date. Inferred for what the pattern suggests (for example, "answers lean on review sites where the company has few recent reviews"), with the signal and the confidence level.

## 4. What the public check cannot show

- **Traffic.** Presence in an answer says nothing about how often the answer is shown or clicked. Only the company can see that. Google finished rolling out a Generative AI performance report to all Search Console properties on 31 August 2026 (sites with too few impressions in AI features may not see it). It shows clicks, impressions and click-through rate from AI Overviews and AI Mode, by page, country, device and date, and does not include the Gemini app. Google's optimisation guide also describes an impression share measure for groups of related searches in Search Console's Insights report.
- **An opt-out made in Search Console.** A site missing from every AI answer while ranking normally in ordinary results may have used the Search generative AI control (section 2). Say that this is possible; do not assert it.
- **Figures from AI visibility tracking tools.** These are paywalled estimates. Treat them like other paywalled tools (`channel-sources.md` section 7): name the tool and the report that would close the gap; do not quote figures you have not seen.

For the role lens: a candidate or agency can ask whether the team uses the Generative AI performance report and which groups of searches matter most to it. Never estimate those numbers from outside.

## 5. Traps

- Reading absence from AI answers as weak performance before checking robots.txt and the snippet settings.
- Reading a `Google-Extended` or `GPTBot` block as removal from search answers. Both govern AI training (and, for `Google-Extended`, grounding in Google's products outside Search), not Google's AI search features or ChatGPT search.
- Recommending llms.txt files, special markup, chunked content or rewriting for AI as the route into Google's AI features. Google says its search does not use them. Recommendations should rest on search fundamentals and on distinctive, first-hand content, which Google's guide puts first.
- Recommending a page for every variation of a question. Google's guide warns that doing so mainly to manipulate rankings or AI answers breaches its scaled content abuse policy.
- Treating one run as a trend. Date every observation and call it a snapshot.

---

## 6. Sources

- Google Search Central, *AI features and your website* (last updated 10 December 2025): https://developers.google.com/search/docs/appearance/ai-features
- Google Search Central, *Optimizing your website for generative AI features on Google Search* (last updated 2 December 2026): https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- Google Search Central, *Control how your content is used for generative AI at Google* (last updated 24 November 2026): https://developers.google.com/search/docs/fundamentals/gen-ai-controls, and *Overview of the Google-Extended token* (last updated 24 November 2026): https://developers.google.com/crawling/docs/google-extended
- Search Console Help, *Generative AI performance report (Search)*: https://support.google.com/webmasters/answer/16984139?hl=en
- OpenAI, *Overview of OpenAI Crawlers*: https://platform.openai.com/docs/bots
- Forrester, *The State Of Business Buying: Risk-Averse Buyers Demand Proof, Not Promises* (21 January 2026): https://www.forrester.com/blogs/state-of-business-buying-2026/
- Gartner, *Gartner Survey Finds 69% of B2B Buyers Turn to Sales Reps to Validate AI-Generated Insights* (20 May 2026): https://www.gartner.com/en/newsroom/press-releases/2026-05-20-gartner-survey-finds-sixty-nine-percent-of-b-two-b-buyers-turn-to-sales-reps-to-validate-ai-generated-insights
