"""Tests for engine/captions.py: caption cues, caption files and chapter lists.

Run from the repository root:
    python3 -m unittest discover -s course-generator-handwritten/tests

Pure Python: no Node, ffmpeg or third-party packages needed. The narration below
is fictional, written in the style of the shipped examples.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "engine"))

import captions as C  # noqa: E402

NARRATION = [
    "You ask a chatbot a question. It answers. Then it forgets you exist until you type again. "
    "Now picture something different: an assistant that notices your flight got cancelled at three "
    "in the morning, rebooks you, and messages you before you wake up.",
    "Why? Start with a surprising fact: on a computer, adding decimal numbers in a different order "
    "can give a slightly different result, because every step rounds a little.",
    "To recap. A chatbot is a function you call. An agent is a process that lives somewhere, and done "
    "means the world is in the right state, not that it replied.",
    "Set temperature to zero, which should mean no randomness at all. And here's the thing.",
]


def all_cues(max_chars=C.MAX_CHARS):
    return [lines for text in NARRATION for lines in C.cue_texts(text, max_chars)]


class CueTextTest(unittest.TestCase):
    def test_every_word_kept_in_order(self):
        for text in NARRATION:
            with self.subTest(text=text[:30]):
                cues = C.cue_texts(text)
                self.assertEqual(" ".join(" ".join(c) for c in cues).split(), text.split())

    def test_at_most_two_lines_of_37_characters(self):
        for lines in all_cues():
            self.assertLessEqual(len(lines), 2, lines)
            for line in lines:
                self.assertLessEqual(len(line), 37, line)

    def test_line_length_can_be_changed(self):
        # The W3C's tip is under 32 characters a line; CAPTION_CHARS=32 in mux.py passes this through.
        for lines in all_cues(max_chars=32):
            for line in lines:
                self.assertLessEqual(len(line), 32, line)

    def test_whole_beat_is_never_one_block(self):
        cues = C.cue_texts(NARRATION[0])
        self.assertGreater(len(cues), 4)

    def test_sentence_that_fits_is_not_split_across_captions(self):
        cues = [" ".join(c) for c in C.cue_texts(NARRATION[0])]
        self.assertIn("Now picture something different:", cues)
        self.assertTrue(any(c.endswith("Then it forgets you exist until you type again.") for c in cues), cues)

    def test_no_unpunctuated_line_ends_on_a_weak_word(self):
        for lines in all_cues():
            for line in lines:
                last = line.split()[-1]
                if last[-1].isalpha():
                    self.assertNotIn(C._norm(last), C.WEAK_END, lines)

    def test_prefers_a_comma_to_a_weak_line_break(self):
        # The whole sentence fits in 2 lines only by breaking after "which";
        # two captions split at the comma read better.
        cues = C.cue_texts("Set temperature to zero, which should mean no randomness at all.")
        self.assertEqual(cues[0], ["Set temperature to zero,"])

    def test_very_short_sentence_shares_a_caption(self):
        cues = C.cue_texts(NARRATION[1])
        self.assertTrue(cues[0][0].startswith("Why?"), cues[0])
        cues = C.cue_texts(NARRATION[2])
        self.assertEqual(cues[0], ["To recap.", "A chatbot is a function you call."])

    def test_short_sentence_joins_the_previous_caption_when_the_next_is_too_long(self):
        cues = C.cue_texts("You ask a chatbot a question. It answers. "
                           "Then it forgets you exist until you type again, every single time.")
        joined = [" ".join(c) for c in cues]
        self.assertFalse(any(c == "It answers." for c in joined), joined)

    def test_word_longer_than_a_line_gets_its_own_caption(self):
        long_word = "x" * 50
        cues = C.cue_texts("Visit " + long_word + " today.")
        self.assertIn([long_word], cues)
        self.assertEqual(" ".join(" ".join(c) for c in cues).split(), ["Visit", long_word, "today."])

    def test_empty_narration(self):
        self.assertEqual(C.cue_texts(""), [])
        self.assertEqual(C.beat_cues("", 0, 3), [])


class TimingTest(unittest.TestCase):
    def test_cues_fill_the_beat_in_proportion_to_length(self):
        cues = C.beat_cues(NARRATION[0], 10.0, 20.0)
        self.assertAlmostEqual(cues[0][0], 10.0)
        self.assertAlmostEqual(cues[-1][1], 30.0)
        for (a, b, _), (c, _, _) in zip(cues, cues[1:]):
            self.assertAlmostEqual(b, c)
        longest = max(cues, key=lambda c: len(" ".join(c[2])))
        shortest = min(cues, key=lambda c: len(" ".join(c[2])))
        self.assertGreater(longest[1] - longest[0], shortest[1] - shortest[0])

    def test_short_gaps_are_closed_and_long_ones_kept(self):
        cues = [(0.0, 2.0, ["a"]), (2.2, 4.0, ["b"]), (6.0, 7.0, ["c"])]
        out = C.close_gaps(cues)
        self.assertEqual(out[0][1], 2.2)     # 0.2 s gap closed
        self.assertEqual(out[1][1], 4.0)     # 2 s pause kept
        self.assertEqual(out[2], (6.0, 7.0, ["c"]))


class FileFormatTest(unittest.TestCase):
    CUES = [(0.0, 1.5, ["One line"]), (1.5, 59.9996, ["Two", "lines & <tags>"])]

    def test_srt(self):
        self.assertEqual(C.srt(self.CUES),
                         "1\n00:00:00,000 --> 00:00:01,500\nOne line\n\n"
                         "2\n00:00:01,500 --> 00:01:00,000\nTwo\nlines & <tags>\n\n")

    def test_vtt(self):
        out = C.vtt(self.CUES)
        self.assertTrue(out.startswith("WEBVTT\n\n00:00:00.000 --> 00:00:01.500\nOne line\n\n"))
        self.assertIn("00:00:01.500 --> 00:01:00.000\nTwo\nlines &amp; &lt;tags&gt;\n", out)


class ChapterTest(unittest.TestCase):
    STARTS = [("S01_Intro", 0.0), ("S02_Gateway", 31.5), ("S03_Loop", 80.0),
              ("S04_Check", 120.0), ("S05_Recap", 127.0)]
    TITLES = {"S01_Intro": "Introduction", "S02_Gateway": "Gateway", "S03_Loop": "Agent loop",
              "S04_Check": "Quick check", "S05_Recap": "Recap"}

    def test_one_chapter_per_scene(self):
        chs = C.chapters(self.STARTS, 160.0, self.TITLES)
        self.assertEqual([c[2] for c in chs], ["Introduction", "Gateway", "Agent loop", "Quick check", "Recap"])
        self.assertEqual(chs[1][:2], (31.5, 80.0))
        self.assertEqual(chs[-1][1], 160.0)

    def test_titles_fall_back_to_scene_ids(self):
        chs = C.chapters([("S02_Durable_orchestrator", 0.0)], 20.0)
        self.assertEqual(chs[0][2], "Durable orchestrator")

    def test_neighbouring_scenes_with_the_same_title_merge(self):
        chs = C.chapters([("S01_Intro", 0), ("S02_A", 10), ("S03_B", 20)], 30,
                         {"S01_Intro": "Introduction", "S02_A": "Gateway", "S03_B": "Gateway"})
        self.assertEqual(chs, [(0, 10, "Introduction"), (10, 30, "Gateway")])

    def test_ffmetadata(self):
        out = C.ffmetadata([(0.0, 31.5, "Introduction"), (31.5, 80.0, "Cost = speed; #1")])
        self.assertTrue(out.startswith(";FFMETADATA1\n[CHAPTER]\nTIMEBASE=1/1000\nSTART=0\nEND=31500\ntitle=Introduction\n"))
        self.assertIn("START=31500\nEND=80000\ntitle=Cost \\= speed\\; \\#1\n", out)

    def test_youtube_list_follows_youtube_rules(self):
        text, warnings = C.youtube_chapters(C.chapters(self.STARTS, 160.0, self.TITLES))
        # The 7-second quick check is under YouTube's 10-second minimum, so it joins the recap.
        self.assertEqual(text, "00:00 Introduction\n00:31 Gateway\n01:20 Agent loop\n02:00 Quick check and recap\n")
        self.assertEqual(warnings, [])

    def test_short_last_chapter_joins_the_previous_one(self):
        text, _ = C.youtube_chapters([(0, 30, "Introduction"), (30, 60, "Gateway"),
                                      (60, 90, "Agent loop"), (90, 95, "Recap")])
        self.assertTrue(text.endswith("01:00 Agent loop and recap\n"), text)

    def test_first_timestamp_is_zero(self):
        text, _ = C.youtube_chapters([(0.4, 30, "Introduction"), (30, 60, "A"), (60, 90, "B")])
        self.assertTrue(text.startswith("00:00 Introduction\n"))

    def test_too_few_chapters_warns(self):
        _, warnings = C.youtube_chapters([(0, 30, "Introduction"), (30, 60, "Recap")])
        self.assertEqual(len(warnings), 1)
        self.assertIn("at least 3", warnings[0])

    def test_hours_in_timestamps(self):
        text, _ = C.youtube_chapters([(0, 30, "A"), (30, 3700, "B"), (3700, 3800, "C")])
        self.assertIn("1:01:40 C\n", text)

    def test_acronym_titles_keep_their_capitals_when_joined(self):
        text, _ = C.youtube_chapters([(0, 30, "A"), (30, 60, "B"), (60, 65, "Quick check"), (65, 90, "GPU costs")])
        self.assertIn("Quick check and GPU costs", text)


if __name__ == "__main__":
    unittest.main()
