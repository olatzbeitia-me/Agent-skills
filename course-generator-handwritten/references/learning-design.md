# Learning design: the evidence behind the teaching rules

Read this when planning a course, when a client asks why lectures are short, why there is a quick check or how captions and chapters are made, or when deciding whether to bend a rule. `SKILL.md` holds the rules; this file holds the reasons, the limits of the evidence and the sources.

## Contents

1. Keep each lecture to 6 minutes of speech or less
2. Ask the viewer to recall before the recap
3. Show key words, say everything
4. What the evidence already supports in this skill
5. Readable captions and chapters
6. Sources

## 1. Keep each lecture to 6 minutes of speech or less

**Evidence.** Guo, Kim and Rubin studied 6.9 million viewing sessions across 4 edX courses from autumn 2012. The median time a viewer spent on a video was never more than about 6 minutes, however long the video was, and on videos longer than 9 minutes viewers often stopped before the halfway point. Their recommendation to producers was to plan lessons as chunks of under 6 minutes. Brame's review of the cognitive load research reaches the same guide: segment content into videos of 6 minutes or less, because shorter pieces manage how much is new at once and are more likely to be watched to the end.

**How the skill applies it.**

- Aim for 6 minutes of speech or less per lecture. At the engine's estimate of 2.65 words a second, that is about 950 words of narration.
- `extract.js` prints a `LONG` warning when a lecture's estimated speech goes over 6 minutes, before any text to speech is paid for. The warning does not stop the build. Set `LECTURE_MAX_MIN` (for example `LECTURE_MAX_MIN=8 ./build.sh L03_Topic`) only when the client has asked for longer lectures.
- Fix a long lecture by splitting it at a section boundary into 2 lectures, each with its own hook, framework and recap, and chain them with "up next". Do not fix it by speeding up the voice: the pace rule in `SKILL.md` still applies.

**Limits.** Watch time is a proxy for attention, not proof of learning, and the authors say so. The courses were mathematics and science, the learners were early adopters of online courses, and the study is observational. Treat 6 minutes as a strong default, not a law.

## 2. Ask the viewer to recall before the recap

**Evidence.** Szpunar, Khan and Schacter ran 2 experiments with 80 students learning a 21-minute statistics lecture split into 4 segments of about 5.5 minutes. In the second experiment, students who answered short questions after each segment got 89% of questions on the final segment right, against 70% for students who did arithmetic instead and 65% for students who saw the same questions with the answers. The tested students also reported mind wandering on 19% of attention checks, against roughly 40% in the other 2 groups, took more notes and felt less anxious about the final test. The detail that matters for video design: seeing questions with their answers gave no benefit. The gain came from the effort of recalling. Brame's review lists packaging videos with questions as one of the main ways to turn watching into active learning.

**How the skill applies it.**

- Add a quick check beat after the last section and before the recap: 1 or 2 short questions about the lecture's framework.
- In the narration, ask the viewer to pause and answer from memory, and say that the recap has the answers.
- Do not show the answers in the same beat. The recap, which already ticks off each point, is the reveal.
- Use `section(id, null, 'y', [beat], 'Quick check')`. Passing `null` as the layer shows the whole framework in the corner with nothing highlighted, which signals "this covers the whole lecture".
- Keep it to 1 short beat (a question, the pause prompt and a pointer to the recap) so it does not eat into the length guide.
- If the course will sit in a learning platform, give the client the same questions to place after each video, where viewers actually have to answer.

**Limits.** The experiment used questions answered outside the video, by undergraduates in a laboratory. A spoken "pause the video" in a plain video file only invites recall; viewers can carry on watching. It is still the closest a non-interactive video can get, and it costs one short beat.

## 3. Show key words, say everything

**Evidence.**

- *On screen, key words rather than sentences.* Brame, drawing on Mayer's multimedia learning research, recommends that pictures and narration carry complementary information, and notes that putting printed text next to a narrated animation overloads the visual channel and hurts learning. Highlighting 2 or 3 key words, a colour change or an arrow (signalling) helps viewers see what matters.
- *In the narration, everything that matters on screen.* The World Wide Web Consortium's accessibility guidance (updated September 2024) says a video whose visuals carry information needed to understand it needs a description of those visuals for people who cannot see them; the Web Content Accessibility Guidelines require this at level AA for pre-recorded video (success criterion 1.2.5). For new instructional videos, the guidance prefers integrated description: the speaker's script covers the relevant visual information, including any text on screen, so no separate described version is needed. The wording does not have to match the screen exactly, but the information does. The guidance also suggests checking, before the video is finalised, that every relevant visual is covered in the audio.

**How the skill applies it.**

- Visual items are labels, key words, numbers and diagrams, never the narration copied onto the screen.
- Every number, name, setting, table row that is highlighted, and on-screen claim is also said in the narration, in words that can be spoken (no symbols).
- The QA pass checks for anything shown that is never said. Fix it by saying it or by cutting it.
- Captions are embedded in each MP4 and written as `.srt` and `.vtt`, which covers viewers who cannot hear. Section 5 covers how they are laid out.

## 4. What the evidence already supports in this skill

These parts of the skill were checked against the same sources and left unchanged:

- **The hand-drawn style.** Guo and colleagues found that tutorials drawn freehand on a tablet held viewers 1.5 to 2 times as long as slide or code screencast tutorials. They also observed that the best drawn tutorials had careful layout so the canvas did not get crowded, which is what the QA sheets check.
- **Pace and trimmed silence.** Faster speakers held attention better in the same study (speaking rates ranged from 48 to 254 words a minute, mean 156), but the authors put this down to enthusiasm, not speed itself. Their advice was not to slow down artificially and to edit out pauses and filler. The skill already trims silence and sets a lively but unrushed pace.
- **Conversational voice.** Brame cites Mayer's personalisation principle: a conversational style, addressing the viewer as "you", improves learning. This matches the "peer explaining over coffee" voice.
- **One idea per beat and a framework on screen.** Segmenting and signalling (Brame) match short beats and the mini framework in the corner.

## 5. Readable captions and chapters

**Evidence.**

- *Captions in short pieces, broken where the sense breaks.* The BBC's Subtitle Guidelines (March 2026 edition), which bring together earlier Ofcom and BBC guidance, recommend no more than 2 lines per subtitle on landscape video, and lines of no more than 37 characters for broadcast (online, 68% of the width of a 16:9 picture). Each subtitle should ideally hold one sentence; a long sentence should run over several subtitles, split at a clause or major phrase. Line breaks should fall at punctuation where possible, and should not separate an article from its noun, a preposition or conjunction from what follows, a pronoun from its verb, or the parts of a verb. The guidelines recommend a speed of 160 to 180 words a minute, prefer verbatim subtitles to edited ones, allow short sentences to share a subtitle, and say that gaps between subtitles of under 1 second look jerky.
- The World Wide Web Consortium's guidance on captions gives the same shape: 1 or 2 lines, a new sentence on a new line, and long sentences broken at a logical phrase. Its tip on length is tighter, under 32 characters a line. It names WebVTT as the most common caption format on the web, with SRT as an alternative.
- *Chapters.* Brame's review cites Zhang and colleagues (2006): students who could move around a video, choosing sections to review and going back when they wanted, achieved the learning outcomes better and were more satisfied than students watching the same material without that control. Brame suggests labelled chapters as a simple way to give that control, adds that chapters also show how the lesson is organised, and lists chapters alongside short videos as a way of segmenting.
- *YouTube's rules for chapters* (help page checked November 2026): chapters come from a list of timestamps and titles in the video description; the first timestamp must be 00:00, there must be at least 3 in ascending order, and each chapter must last at least 10 seconds.

**How the skill applies it.**

- `mux.py` no longer writes a whole beat's narration (often 40 to 60 words) as one caption. `captions.py` splits it into captions of 1 or 2 lines of at most 37 characters. Each sentence starts a new caption where it can; a long sentence is split at punctuation or before a clause; an unpunctuated line never ends on a word such as "the", "of" or "and" when another break fits. Set `CAPTION_CHARS=32` to follow the tighter World Wide Web Consortium tip.
- A sentence of 1 or 2 words ("Why?", "To recap.") shares a caption with its neighbour, so nothing flashes past, and gaps of under 1 second between captions are closed.
- Captions are verbatim, because the narration is the script. At the engine's planning estimate of 2.65 words a second (about 160 words a minute), they run at the bottom of the BBC's recommended speed.
- The voice API returns no word timings, so each caption gets a share of its beat's spoken time in proportion to its length in characters. The engine already times drawings to words with the same kind of estimate.
- Each lecture gets one chapter per scene: Introduction, each section under its on-screen title (usually its framework layer), Quick check and Recap. Neighbouring sections with the same title merge. `extract.js` writes the titles to `chapters.json`; `mux.py` embeds them in the MP4.
- `mux.py` also writes `.chapters.txt`, a list ready to paste into a YouTube description. In that list a chapter shorter than 10 seconds (often the quick check) joins the next one, the first timestamp is always 00:00, and a `CHAPTERS` warning is printed if fewer than 3 chapters remain.
- Delivered per lecture: the MP4 (captions and chapters embedded), `.srt`, `.vtt` for learning platforms and web players, and `.chapters.txt`.

**Limits.**

- Automatic line breaking is a heuristic. The BBC prefers line breaks placed by hand and advises against automatic breaking, so skim one caption file per course. Fix only breaks that change the meaning, by rewording the narration (the captions are rebuilt from it).
- Proportional timing can change a caption a fraction of a second early or late within a beat. Captions never cross a beat boundary, so the error does not build up over a lecture.
- Zhang and colleagues studied interactive video in a university computer science course, and chapters were one part of a wider set of controls. Chapters cost nothing to add, but treat the learning gain as plausible rather than proven.
- Not every player shows embedded chapters or captions, which is why the separate files are delivered.

## 6. Sources

- Philip J. Guo, Juho Kim and Rob Rubin, *How Video Production Affects Student Engagement: An Empirical Study of MOOC Videos*, Proceedings of the First ACM Conference on Learning at Scale, 2014: https://up.csail.mit.edu/other-pubs/las2014-pguo-engagement.pdf
- Cynthia J. Brame, *Effective Educational Videos: Principles and Guidelines for Maximizing Student Learning from Video Content*, CBE Life Sciences Education 15(4), 2016: https://pmc.ncbi.nlm.nih.gov/articles/PMC5132380/
- Karl K. Szpunar, Novall Y. Khan and Daniel L. Schacter, *Interpolated memory tests reduce mind wandering and improve learning of online lectures*, Proceedings of the National Academy of Sciences 110(16), 2013: https://pmc.ncbi.nlm.nih.gov/articles/PMC3631699/
- World Wide Web Consortium, Web Accessibility Initiative, *Description of Visual Information* (updated 17 September 2024): https://www.w3.org/WAI/media/av/description/
- BBC, *Subtitle Guidelines* (March 2026 edition): https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles/
- World Wide Web Consortium, Web Accessibility Initiative, *Captions/Subtitles* (updated 17 September 2024): https://www.w3.org/WAI/media/av/captions/
- World Wide Web Consortium, Web Accessibility Initiative, *Transcribing Audio to Text*, section "More on Captions" (updated 24 November 2020): https://www.w3.org/WAI/media/av/transcribing/
- YouTube Help, *Video chapters* (checked 30 November 2026): https://support.google.com/youtube/answer/9884579
- Zhang and colleagues are cited through Brame, as listed in her references: D. Zhang, L. Zhou, R. O. Briggs and J. F. Nunamaker Jr, *Instructional video in e-learning: assessing the impact of interactive video on learning effectiveness*, Information and Management 43, pages 15 to 27, 2006.
