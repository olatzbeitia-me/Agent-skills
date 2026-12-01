"""Caption cues and chapter lists for a rendered lecture.

Used by mux.py. Pure Python with no third-party packages, so it can be tested
without the render toolchain. The rules and their sources are in
references/learning-design.md, section 5.

Captions: each beat's narration becomes a series of short cues instead of one
block. A cue holds 1 or 2 lines of at most MAX_CHARS characters, starts a new
sentence where it can, and breaks long sentences at punctuation or a clause
boundary rather than after "the", "of" or "and". The voice API returns no word
timings, so each cue gets a share of its beat's spoken duration in proportion
to its length in characters.

Chapters: one chapter per scene (introduction, each section, quick check,
recap), embedded in the MP4 and written as a timestamp list that follows
YouTube's documented rules for chapters in a video description.
"""
import re

MAX_CHARS = 37    # characters per caption line (BBC Subtitle Guidelines: 37)
MAX_LINES = 2     # lines per caption for landscape 16:9 video (BBC: 2)
MIN_GAP = 1.0     # seconds; shorter gaps between captions are closed (BBC: shorter gaps look jerky)
YT_MIN_CHAPTER = 10.0   # seconds (YouTube: minimum chapter length)
YT_MIN_COUNT = 3        # YouTube: at least 3 timestamps

# A line or cue should not end on these: it would split an article from its
# noun, a preposition or conjunction from its phrase, a subject pronoun from its
# verb, or the parts of a verb.
WEAK_END = set("""
a an the of to in on at by for from with into onto about over under as than
and but or nor so if because while when where which who whom whose that
whether although though unless until since before after
i you he she it we they there is are was were be been being am
has have had will would can could should shall may might must do does did not
my your his her its our their this these those very
""".split())

# Words that usually open a clause: a break just before them is a good one.
CLAUSE_START = set("""
and but or so because which who when while where if then although though
unless until since whether before after
""".split())

_SENTENCE_END = re.compile(r"[.!?][\"'”’)\]]*$")
_CLAUSE_PUNCT = re.compile(r"[,;:–—][\"'”’)\]]*$")
_DASHES = {"-", "–", "—"}


def _norm(word):
    return re.sub(r"[^a-z']", "", word.lower()).strip("'")


def _break_score(words, i):
    """How good it is to break after words[i]: 3 punctuation, 2 clause start, 1 neutral, 0 weak."""
    w, nxt = words[i], words[i + 1] if i + 1 < len(words) else ""
    if _SENTENCE_END.search(w) or _CLAUSE_PUNCT.search(w) or w in _DASHES or nxt in _DASHES:
        return 3
    if _norm(w) in WEAK_END:
        return 0
    if _norm(nxt) in CLAUSE_START:
        return 2
    return 1


def _wrap(words, max_chars):
    """(lines, score) for one cue; lines is None if it does not fit in 2 lines.

    A single line scores 4; otherwise the score of the line break. Prefers the
    best linguistic break, then the most even line lengths.
    """
    text = " ".join(words)
    if len(text) <= max_chars:
        return [text], 4
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        if len(a) <= max_chars and len(b) <= max_chars:
            key = (_break_score(words, i - 1), -abs(len(a) - len(b)))
            if best is None or key > best[0]:
                best = (key, [a, b])
    return (best[1], best[0][0]) if best else (None, -1)


def wrap(words, max_chars=MAX_CHARS):
    """Lay out one cue as 1 or 2 lines, or return None if it does not fit."""
    return _wrap(words, max_chars)[0]


def _split_sentence(words, max_chars):
    """Split one sentence into chunks that each fit in a cue."""
    chunks, s, n = [], 0, len(words)
    cap = max_chars * MAX_LINES
    while s < n:
        cands = []
        for e in range(s + 1, n + 1):
            size = len(" ".join(words[s:e]))
            if size > cap:
                break
            lines, line_score = _wrap(words[s:e], max_chars)
            if lines:
                rest = len(" ".join(words[e:]))
                end = 3 if e == n else _break_score(words, e - 1)
                # Where there is a choice, avoid a tiny cue or a tiny leftover.
                roomy = e == n or (size >= max_chars * 0.5 and rest >= 15)
                cands.append((e, roomy, end, line_score > 0))
        if not cands:            # one word longer than a line: give it a cue of its own
            chunks.append(words[s:s + 1])
            s += 1
            continue
        # Take the best place to end the cue, then a cue whose line break is not
        # weak, then the longest cue (so a sentence that fits well stays whole).
        good = [c for c in cands if c[1]] or cands
        e = max(good, key=lambda c: (c[2], c[3], c[0]))[0]
        chunks.append(words[s:e])
        s = e
    return chunks


def _sentences(text):
    words = text.split()
    out, cur = [], []
    for w in words:
        cur.append(w)
        if _SENTENCE_END.search(w):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def cue_texts(text, max_chars=MAX_CHARS):
    """Split narration into caption cues, each a list of 1 or 2 lines."""
    chunks = []
    for sent in _sentences(text):
        chunks += _split_sentence(sent, max_chars)
    cues, i = [], 0
    while i < len(chunks):
        words = chunks[i]
        # A cue of 1 or 2 words ("Why?", "To recap.") would flash past on its own:
        # share a cue with the next chunk, or else the previous one, if it still fits.
        if len(words) <= 2:
            if i + 1 < len(chunks) and wrap(words + chunks[i + 1], max_chars):
                cues.append(words + chunks[i + 1])
                i += 2
                continue
            if cues and wrap(cues[-1] + words, max_chars):
                cues[-1] = cues[-1] + words
                i += 1
                continue
        cues.append(words)
        i += 1
    return [wrap(c, max_chars) or [" ".join(c)] for c in cues]


def beat_cues(text, start, dur, max_chars=MAX_CHARS):
    """Timed cues for one beat: [(start, end, [lines])], sharing the beat by character count."""
    texts = cue_texts(text, max_chars)
    if not texts:
        return []
    weights = [len(" ".join(lines)) + 1 for lines in texts]
    total, acc, out = float(sum(weights)), 0, []
    for lines, w in zip(texts, weights):
        a = start + dur * acc / total
        acc += w
        out.append((a, start + dur * acc / total, lines))
    return out


def close_gaps(cues, min_gap=MIN_GAP):
    """Extend a cue to the next one when the gap between them is shorter than min_gap."""
    cues = sorted(cues, key=lambda c: c[0])
    out = []
    for i, (a, b, lines) in enumerate(cues):
        if i + 1 < len(cues) and 0 < cues[i + 1][0] - b < min_gap:
            b = cues[i + 1][0]
        out.append((a, b, lines))
    return out


def _clock(x, sep):
    ms = int(round(x * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d%s%03d" % (h, m, s, sep, ms)


def srt(cues):
    return "".join("%d\n%s --> %s\n%s\n\n" % (i + 1, _clock(a, ","), _clock(b, ","), "\n".join(lines))
                   for i, (a, b, lines) in enumerate(cues))


def vtt(cues):
    esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return "WEBVTT\n\n" + "".join("%s --> %s\n%s\n\n" % (_clock(a, "."), _clock(b, "."), "\n".join(esc(l) for l in lines))
                                  for a, b, lines in cues)


def scene_title(scene_id):
    """Fallback chapter title from a scene id: 'S02_Gateway' -> 'Gateway'."""
    return re.sub(r"^S\d+_", "", scene_id).replace("_", " ").strip() or scene_id


def chapters(scene_starts, total, titles=None):
    """[(start, end, title)] from [(scene_id, start)], merging neighbours with the same title."""
    titles = titles or {}
    out = []
    for k, (sc, a) in enumerate(scene_starts):
        b = scene_starts[k + 1][1] if k + 1 < len(scene_starts) else total
        t = titles.get(sc) or scene_title(sc)
        if out and out[-1][2] == t:
            out[-1] = (out[-1][0], b, t)
        else:
            out.append((a, b, t))
    return out


def ffmetadata(chs):
    """Chapters as an FFmpeg metadata file, for embedding in the MP4."""
    esc = lambda s: re.sub(r"([=;#\\\n])", r"\\\1", s)
    lines = [";FFMETADATA1"]
    for a, b, t in chs:
        lines += ["[CHAPTER]", "TIMEBASE=1/1000", "START=%d" % round(a * 1000),
                  "END=%d" % round(b * 1000), "title=" + esc(t)]
    return "\n".join(lines) + "\n"


def _join(a, b):
    b = b[0].lower() + b[1:] if b[1:2].islower() else b
    return "%s and %s" % (a, b)


def youtube_chapters(chs, min_len=YT_MIN_CHAPTER, min_count=YT_MIN_COUNT):
    """Timestamp list for a YouTube description, plus any warnings.

    YouTube's rules: the first timestamp is 00:00, timestamps ascend, there are
    at least 3, and each chapter lasts at least 10 seconds. A chapter that is
    too short is merged into the next one (or the previous one, if it is last).
    """
    chs = [list(c) for c in chs]
    if chs:
        chs[0][0] = 0.0
    while len(chs) > 1:
        short = [k for k, (a, b, _) in enumerate(chs) if b - a < min_len]
        if not short:
            break
        k = short[0]
        j = k + 1 if k + 1 < len(chs) else k - 1
        lo, hi = min(k, j), max(k, j)
        chs[lo:hi + 1] = [[chs[lo][0], chs[hi][1], _join(chs[lo][2], chs[hi][2])]]
    warnings = []
    if len(chs) < min_count:
        warnings.append("CHAPTERS: only %d chapter(s); YouTube needs at least %d, so it will not show them."
                        % (len(chs), min_count))

    def stamp(x):
        x = int(x)
        h, m, s = x // 3600, x % 3600 // 60, x % 60
        return "%d:%02d:%02d" % (h, m, s) if h else "%02d:%02d" % (m, s)

    return "".join("%s %s\n" % (stamp(a), t) for a, _, t in chs), warnings
