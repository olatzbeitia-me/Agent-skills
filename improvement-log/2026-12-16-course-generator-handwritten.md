# 2026-12-16: course-generator-handwritten

**Date:** 16 December 2026
**Agent:** [course-generator-handwritten](../course-generator-handwritten/)
**Why this agent:** abm-account-prioritisation has an open improvement pull request, so it counts as reviewed today. Of the rest, this agent's last review (30 November) is the oldest.

## What changed

1. **A rights check for someone else's book.** The skill offers to turn "a book, PDF or notes" into lectures but said nothing about whose book it is. `SKILL.md`'s Accuracy section becomes "Accuracy and rights". Before planning from another author's book, course, report or PDF, Claude now asks whether the user wrote it or has permission to adapt it. If not, it teaches the topic in its own words with the book as one named source among several. It does not retell the book chapter by chapter, quotes only as much as each point needs, and credits the author aloud and on screen. It also states that a paid or client course cannot rely on the teaching exception, and that this is not legal advice. The old instruction to quote the book's own example now says to use it "retold briefly and credited", so the accuracy rule and the rights rule agree.
2. **Disclosure of the synthetic voice.** Every lecture is narrated by text to speech, and the skill never told the client what that means on YouTube. The Deliver step now says to explain YouTube's "AI use" question in one line. A stock synthetic voice over hand-drawn drawings normally answers No. The answer is Yes if the voice clones a real person other than the client, or makes a named person seem to say what they didn't. Claude must also never clone anyone's voice without permission.
3. **New reference file and README.** `references/rights-and-disclosure.md` holds the evidence, how the skill applies it, its limits and the sources for both changes, in the same layout as `learning-design.md`. The agent README replaces its example request ("Turn the attached PDF into a… course, one video per chapter", which modelled the riskiest case) with a request based on the user's own workshop notes. It also gains a short "Rights and disclosure" section. No code changed. All 40 tests still pass with ffmpeg, Node, numpy and soundfile present, so none were skipped.

## Why

- Section 30(1ZA) of the Copyright, Designs and Patents Act 1988 allows quotation without permission only if 4 conditions all hold: the work is already public, the use is fair dealing, the quotation is no longer than its purpose needs, and it is acknowledged. The Intellectual Property Office judges fair dealing partly by market effect: a use that substitutes for the original and costs the owner sales is not likely to be fair. A video course that follows a book chapter by chapter is the clearest form of that substitute, and the README's own example asked for exactly that.
- The same guidance limits the illustration for instruction exception to non-commercial use. A course made for a client or for sale cannot lean on it, which a user could easily assume it does.
- YouTube's help page (renamed during 2026 to "Disclosing the use of GenAI content") asks for disclosure when AI content seems realistic: a real person made to say or do something they did not, altered real footage, a realistic scene that never happened, or AI music as the main focus. Fully animated content, AI help with scripts and captions, and cloning your own voice are listed as not needing it. Disclosure alone does not limit reach or earnings, while consistently failing to disclose can lead to removal or suspension from the Partner Programme. Clients uploading these lectures need that one-line answer, and the skill previously gave none.

## Considered and rejected

- **A code check in `extract.js` that warns about long quotations.** Rejected: the guidance sets no word or page limit for fair dealing, so any threshold would be an invented figure. The rule asks for the shortest quotation that makes the point instead.
- **Embedding a "synthetic narration" tag or Content Credentials in the MP4.** Rejected for now. YouTube would then label the video itself, and a label from Content Credentials cannot be removed. Signing also needs certificate tooling. On YouTube's own test this content does not need a label, so the choice stays with the client.
- **Changing the voice selection rule based on research on synthetic voices.** The 2022 study read for this review turned out to compare enthusiasm levels within one synthetic voice, not a human voice against a synthetic one, and found no difference in retention or transfer. The earlier studies it cites were not read directly, so nothing changed.
- **The European Union's Artificial Intelligence Act transparency duties for synthetic audio.** These matter mainly for cloned voices of real people, which the new guardrail already rules out without permission. They were not researched to this review's standard, so they are left for a future review.
- **Stating that copyright protects the expression of ideas, not the ideas themselves.** This is widely said, but neither of the GOV.UK pages read for this review says it, so the guidance does not rely on it.
- **Two-pass loudness normalisation in `mux.py`.** This is a possible audio quality gain, but there is no evidence of a problem in the output and no source was read on it this run. Left for a future review.

## Sources

- Intellectual Property Office, *Exceptions to copyright* (GOV.UK, last updated 4 January 2021): https://www.gov.uk/guidance/exceptions-to-copyright
- *Copyright, Designs and Patents Act 1988*, section 30 (legislation.gov.uk, latest revised version, checked December 2026): https://www.legislation.gov.uk/ukpga/1988/48/section/30
- GOV.UK, *A quick guide to protecting your creative work* (published 11 November 2026): https://www.gov.uk/guidance/a-quick-guide-to-protecting-your-creative-work
- YouTube Help, *Disclosing the use of GenAI content* (checked December 2026): https://support.google.com/youtube/answer/14328491
- YouTube Help, *Understanding 'How this content was made' disclosures on YouTube* (checked December 2026): https://support.google.com/youtube/answer/15447836

Read but not used for a change: *Education and Information Technologies*, open-access study of enthusiasm in a synthetic narrator's voice (2022): https://link.springer.com/10.1007/s10639-022-11255-6

The source list in the review brief is aimed at marketing agents. For rights and platform rules, the nearest equivalents are United Kingdom legislation, the Intellectual Property Office's own guidance and the platform's own help pages.
