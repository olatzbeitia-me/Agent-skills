"""End-to-end test for engine/mux.py: captions and chapters in the finished MP4.

Run from the repository root:
    python3 -m unittest discover -s course-generator-handwritten/tests

Builds a fake 3-scene lecture (silent audio, plain-colour video) and muxes it.
Skipped unless ffmpeg, ffprobe, numpy and soundfile are installed.
"""
import importlib.util
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
MUX = os.path.join(os.path.dirname(HERE), "engine", "mux.py")
READY = (shutil.which("ffmpeg") and shutil.which("ffprobe")
         and importlib.util.find_spec("numpy") and importlib.util.find_spec("soundfile"))

SCENES = [  # scene, chapter title, [(beat, start, duration, narration)], scene duration
    ("S01_Intro", "Introduction", [("hook", 0.5, 5.0, "You ask a chatbot a question. It answers. Then it forgets you exist."),
                                   ("title", 5.7, 6.0, "This lecture pins down exactly what changes when a chatbot becomes an agent.")], 12.5),
    ("S02_First", "Who starts the work", [("fi1", 0.5, 14.0, "So the first big difference is who starts the work. With a chatbot, it's always you, every single turn. An agent can also be woken by a schedule.")], 15.0),
    ("S03_Recap", "Recap", [("recap", 0.5, 6.0, "To recap. A chatbot is a function you call. An agent is a process."),
                            ("outro", 6.7, 4.0, "Next, the agent landscape.")], 11.5),
]


@unittest.skipUnless(READY, "needs ffmpeg, ffprobe, numpy and soundfile")
class MuxTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import numpy as np
        import soundfile as sf
        cls.tmp = tempfile.mkdtemp()
        L = os.path.join(cls.tmp, "L01_Test")
        for d in ("audio", "timing", "parts"):
            os.makedirs(os.path.join(L, d))
        beats = []
        for sc, _, bs, dur in SCENES:
            info = {"dur": dur, "beats": {}}
            for b, s, d, text in bs:
                beats.append([sc, b, text])
                info["beats"][b] = {"s": s, "d": d}
                sf.write(os.path.join(L, "audio", b + ".wav"), np.zeros(int(d * 24000), dtype=np.float32), 24000)
            with open(os.path.join(L, "timing", sc + ".json"), "w") as f:
                json.dump(info, f)
            n = math.ceil(dur * 30) / 30
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=black:s=320x180:r=30:d=%.4f" % n,
                            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                            os.path.join(L, "parts", sc + ".mp4")], check=True)
        with open(os.path.join(L, "beats.json"), "w") as f:
            json.dump(beats, f)
        with open(os.path.join(L, "chapters.json"), "w") as f:
            json.dump({sc: title for sc, title, _, _ in SCENES}, f)
        os.makedirs(os.path.join(cls.tmp, "out"))
        cls.result = subprocess.run([sys.executable, MUX, "L01_Test", "out/01 - Test.mp4"], cwd=cls.tmp,
                                    capture_output=True, text=True)
        cls.base = os.path.join(cls.tmp, "out", "01 - Test")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def probe(self):
        out = subprocess.run(["ffprobe", "-v", "error", "-show_chapters", "-show_streams", "-of", "json",
                              self.base + ".mp4"], capture_output=True, text=True, check=True).stdout
        return json.loads(out)

    def test_mux_succeeds(self):
        self.assertEqual(self.result.returncode, 0, self.result.stderr)
        self.assertIn("3 chapters", self.result.stdout)

    def test_chapters_are_embedded(self):
        chs = self.probe()["chapters"]
        self.assertEqual([c["tags"]["title"] for c in chs], ["Introduction", "Who starts the work", "Recap"])
        self.assertAlmostEqual(float(chs[0]["start_time"]), 0.0, places=2)
        self.assertAlmostEqual(float(chs[1]["start_time"]), 12.5, places=1)

    def test_captions_are_embedded(self):
        streams = self.probe()["streams"]
        subs = [s for s in streams if s["codec_type"] == "subtitle"]
        self.assertEqual(len(subs), 1)
        self.assertEqual(subs[0]["codec_name"], "mov_text")

    def test_caption_files_hold_short_cues(self):
        with open(self.base + ".srt", encoding="utf-8") as f:
            blocks = [b.split("\n") for b in f.read().strip().split("\n\n")]
        self.assertGreater(len(blocks), len([b for _, _, bs, _ in SCENES for b in bs]))
        for block in blocks:
            lines = block[2:]
            self.assertLessEqual(len(lines), 2, block)
            self.assertTrue(all(len(line) <= 37 for line in lines), block)
        with open(self.base + ".vtt", encoding="utf-8") as f:
            self.assertTrue(f.read().startswith("WEBVTT\n\n00:00:00.500 --> "))

    def test_youtube_chapter_list(self):
        with open(self.base + ".chapters.txt", encoding="utf-8") as f:
            self.assertEqual(f.read(), "00:00 Introduction\n00:12 Who starts the work\n00:27 Recap\n")


if __name__ == "__main__":
    unittest.main()
