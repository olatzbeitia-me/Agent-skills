# 2026-11-30: course-generator-handwritten

**Date:** 30 November 2026
**Agent:** [course-generator-handwritten](../course-generator-handwritten/)
**Why this agent:** every agent has been reviewed once. abm-account-prioritisation has an open improvement pull request, so it counts as reviewed today; of the rest, this agent's review (17 November) is the oldest.

## What changed

1. **Readable captions (code, tests).** The muxer wrote each beat's whole narration as a single caption: in the shipped examples, up to 62 words and 373 characters (more than 10 lines at 37 characters a line) at once. A new module, `engine/captions.py`, splits each beat into captions of 1 or 2 lines of at most 37 characters. A new sentence starts a new caption where it can, long sentences break at punctuation or before a clause, and an unpunctuated line never ends on a word like "the", "of" or "and" when another break fits. Sentences of 1 or 2 words share a caption so nothing flashes past, and gaps of under 1 second between captions are closed. Each caption gets a share of its beat's spoken time in proportion to its length, because the voice API returns no word timings. `CAPTION_CHARS` changes the line length. Across both examples this gives 115 captions instead of 23, none longer than 37 characters a line or 2 lines, none on screen for less than 1.2 seconds, every word kept in order.
2. **A WebVTT copy of the captions.** `mux.py` now writes `.vtt` alongside `.srt`, for learning platforms and web players.
3. **Chapters (code, tests).** `extract.js` now writes `chapters.json`: one title per scene (Introduction, each section's on-screen title, Quick check, Recap). `mux.py` embeds the chapters in the MP4 and writes `.chapters.txt`, a list ready to paste into a YouTube description that follows YouTube's rules: first timestamp 00:00, at least 3 chapters, none under 10 seconds (a short chapter, usually the quick check, joins the next one; a `CHAPTERS` warning is printed if fewer than 3 remain).
4. **Tests.** 25 new tests in `tests/test_captions.py` (pure Python), 1 new test in `tests/test_extract.py` for chapter titles, and 5 in `tests/test_mux.py`, which muxes a small fake lecture and checks the embedded captions and chapters with ffprobe (skipped without ffmpeg, numpy and soundfile). All 40 tests pass. The shipped examples are specs, not rendered outputs, so there was nothing to regenerate; this environment has no text to speech key for a full render.
5. **Documentation.** `references/learning-design.md` gains section 5 (evidence, how the engine applies it, limits, sources). `SKILL.md` updates the outputs, the render comment and the Deliver step (what to give the client, and a quick skim of one caption file per course). The agent README lists the new outputs and test layers.

## Why

- The BBC's Subtitle Guidelines (March 2026) recommend at most 2 lines on landscape video, lines of up to 37 characters for broadcast, one sentence per subtitle where possible, long sentences split at clauses, line breaks that keep articles, prepositions and verb groups with their words, verbatim text, and no gaps under 1 second. The World Wide Web Consortium's caption guidance agrees on the shape, with a tighter tip of under 32 characters a line, and names WebVTT as the most common caption format on the web. A block of 10 or more lines held for over 20 seconds (62 words at the engine's planning pace) met none of this, and the skill's accessibility claim rested on those captions.
- Brame's review cites Zhang and colleagues (2006): students who could move around a video and pick sections to review learned more and were more satisfied, and labelled chapters are her suggested way to give that control. The last review of this agent had already flagged chapters as worth doing.
- YouTube's help page sets the rules for description chapters (00:00 first, at least 3, at least 10 seconds each); applying them in code means the list works when pasted.

## Considered and rejected

- **Word-level timing from forced alignment or a speech-to-text pass.** More accurate cue timing, but it adds a model and a dependency to every build. Proportional timing stays within a beat, so errors do not build up; left as a possible future step.
- **The World Wide Web Consortium's 32-character line as the default.** The BBC figure is the more specific broadcast standard and is the more recent document; 32 is available through `CAPTION_CHARS`.
- **Editing captions down to a slower reading speed.** The BBC prefers verbatim subtitles, and at the engine's planning pace (about 160 words a minute) the captions already sit at the bottom of its recommended range.
- **Burned-in (open) captions.** They cannot be switched off and would cover the drawings; closed captions and separate files serve more players.
- **A WebVTT chapters track for web players.** Useful, but no source in this review covered it; the embedded MP4 chapters and the YouTube list cover the common cases.
- **Changing the skill description.** No evidence the skill is being missed; it would be cosmetic.

## Sources

- BBC, *Subtitle Guidelines* (March 2026 edition): https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles/
- World Wide Web Consortium, Web Accessibility Initiative, *Captions/Subtitles* (updated 17 September 2024): https://www.w3.org/WAI/media/av/captions/
- World Wide Web Consortium, Web Accessibility Initiative, *Transcribing Audio to Text*, section "More on Captions" (updated 24 November 2020): https://www.w3.org/WAI/media/av/transcribing/
- YouTube Help, *Video chapters* (checked 30 November 2026): https://support.google.com/youtube/answer/9884579
- Cynthia J. Brame, *Effective Educational Videos: Principles and Guidelines for Maximizing Student Learning from Video Content* (CBE Life Sciences Education, 2016), including its summary of Zhang, Zhou, Briggs and Nunamaker (2006): https://pmc.ncbi.nlm.nih.gov/articles/PMC5132380/

The source list in the review brief is aimed at marketing agents; for a learning video engine the nearest equivalents are broadcast subtitling standards, the World Wide Web Consortium's accessibility guidance, the platform's own documentation and peer-reviewed learning research.
