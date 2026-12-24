"""Shared helpers: load the verified database, look up and search entries.

Text always comes from data/*.jsonl.gz. Nothing in the pipeline may write
hadith or verse text by hand; only these helpers return it.
"""
import gzip
import json
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
HISTORY = ROOT / "history" / "posted.jsonl"


@lru_cache(maxsize=None)
def _load(kind):
    with gzip.open(DATA / f"{kind}.jsonl.gz", "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


@lru_cache(maxsize=None)
def _index():
    return {r["id"]: r for kind in ("hadith", "quran") for r in _load(kind)}


# At most 5 verses per item. Exceptions only with the owner's explicit approval, one by one.
RANGE_EXCEPTIONS = {
    "quran:114:1-6",   # Surah An-Nas, whole surah (owner, 2026-11-03)
}


def get(entry_id):
    """Return one entry. Quran ranges like quran:94:5-6 are joined verse by verse."""
    m = re.fullmatch(r"quran:(\d+):(\d+)-(\d+)", entry_id)
    if m:
        s, a, b = map(int, m.groups())
        if b < a or (b - a > 4 and entry_id not in RANGE_EXCEPTIONS):
            raise KeyError(f"bad range {entry_id}")
        verses = [_index()[f"quran:{s}:{v}"] for v in range(a, b + 1)]
        first = verses[0]
        return {
            **first,
            "id": entry_id,
            "verse": f"{a}-{b}",
            "arabic": " ".join(f"{v['arabic']} ﴿{_arabic_num(v['verse'])}﴾" for v in verses),
            "arabic_display": " ".join(v["arabic_display"] for v in verses),
            "english": _join_verses([v["english"] for v in verses]),
            "length": sum(v["length"] for v in verses),
            "reference": f"Surah {first['surah_name']} {s}:{a}-{b}",
        }
    return _index()[entry_id]


@lru_cache(maxsize=None)
def _surah_quotes(s):
    """Pair every closing double quote of a surah's translation with its opening one, verse by
    verse. Returns (pairs, unmatched_closes): pairs are (opening verse, closing verse); an opening
    the source never closes is ignored, a closing nothing opens is listed by verse."""
    verses = sorted((r for r in _load("quran") if r["surah"] == s), key=lambda r: r["verse"])
    stack, pairs, lone = [], [], []
    for r in verses:
        for ch in r["english"]:
            if ch == "\u201c":
                stack.append(r["verse"])
            elif ch == "\u201d":
                if stack:
                    pairs.append((stack.pop(), r["verse"]))
                else:
                    lone.append(r["verse"])
    return tuple(pairs), tuple(lone)


def quote_context(entry):
    """For a verse or range: does it start inside a quotation, and does the source close a
    quotation it never opened?

    Returns (starts_inside_quote, dangling_closes).
    starts_inside_quote: a quotation opened in an earlier verse closes in or after the first verse,
      so the excerpt begins in the middle of someone's words (integrity rejects it: start earlier).
    dangling_closes: closing marks in the excerpt that nothing opens. The source left out the
      opening mark (e.g. 112:1 "Say: He is Allah..."), so the card leaves out the lone closing mark
      too. Only punctuation; no word changes."""
    if entry.get("type") != "quran":
        return False, 0
    s = int(entry["surah"])
    a, _, b = str(entry["verse"]).partition("-")
    a, b = int(a), int(b or a)
    pairs, lone = _surah_quotes(s)
    inside = any(o < a <= c for o, c in pairs)
    dangling = sum(1 for v in lone if a <= v <= b)
    return inside, dangling


def drop_dangling_closes(text, n):
    """Remove the last n closing double quotes that nothing opened (see quote_context)."""
    for _ in range(n):
        i = text.rfind("\u201d")
        if i < 0:
            break
        text = text[:i] + text[i + 1:]
    return text


_Q_AUX = {"do", "does", "did", "is", "are", "was", "were", "has", "have", "had", "will", "would",
          "shall", "should", "can", "could", "am"}   # not "may": "May Allah forgive you" is a prayer
_Q_SUBJ = {"you", "they", "we", "he", "she", "it", "i", "people", "the", "those", "these", "there",
           "man", "mankind", "humankind", "this", "that", "your", "their", "our", "his",
           "its", "my", "anyone", "any", "none", "allah"}
_Q_WH = {"What", "Which", "Why", "How"}   # not "Who": the source writes "Who" for Allah in statements


def _negative_question(sentence):
    """"Have We not reassured your heart ...; and relieved you ...; and raised high your fame": one
    question over several verses joined with semicolons. Every later part must lean on the first
    ("and relieved", "that weighed", "and the sky, how ..."); a new statement ends the question."""
    parts = [p.strip(" \"“‘'([") for p in sentence.split(";")]
    head = re.findall(r"[A-Za-z’']+", parts[0])[:3]
    if len(parts) < 2 or len(head) < 3 or not head[0][0].isupper() or head[0].lower() not in _Q_AUX \
            or head[1].lower() not in _Q_SUBJ or head[2].lower() != "not":
        return False
    return all(re.match(r"(?:that|which) [a-z]+ed\b|and [a-z]+ed\b|and the \w+, how ", p) for p in parts[1:])


def end_mark(text):
    """Punctuation for a text the source leaves without a final mark (punctuation only, never words).
    The source translation often drops the question mark at a verse end ("Do people think ... the
    test"), so: '?' when the last sentence is plainly a question (auxiliary + subject: "Do people",
    "Did He not", "Will you"), '' (leave it as the source has it) when it may be a question
    ("How can you ...", "What message ...", "Had I been near ..."), otherwise '.'."""
    if _negative_question(re.split(r"(?<=[.!?:])[\"”’']*\s+", text.strip())[-1]):
        return "?"
    last = re.split(r"(?<=[.!?;:])[\"”’']*\s+", text.strip())[-1].lstrip("\"“‘'([")
    called = re.match(r"O\b[^,]*, (?=(?:why|do|does|did|will|are|have) )", last)   # "O you who believe, why do you ..."
    if called:
        last = last[called.end()].upper() + last[called.end() + 1:]
    words = re.findall(r"[A-Za-z’']+", last)
    if len(words) >= 2:
        w0, w1 = words[0].lower(), words[1].lower()
        if w0 in _Q_AUX and words[0][0].isupper() and w1 in _Q_SUBJ and (w0, w1) != ("would", "that"):
            if w0 == "do" and w1 in ("it", "this", "that"):
                return "."  # an instruction ("Do that in all of your prayers")
            if w0 in ("had", "were", "should") and (w0 != "should" or "," in last):
                # Often a condition ("Had they believed, We would have ...", "Were it not for ..."):
                # a full stop when the main clause is plain, otherwise leave it as the source has it.
                return "." if re.search(r",\s+(?:then|We|we|I|they|he|it|Allah|you)\b", last) else ""
            return "?"
        if w0 == "why" and words[0] == "Why" and w1 in _Q_AUX:
            return "?"
        if words[0] in _Q_WH and not (w0 == "what" and w1 in ("a", "an")):
            return ""
    return "."


def _join_verses(parts):
    """Join consecutive verses, adding only punctuation between them."""
    out = parts[0].rstrip()
    for nxt in parts[1:]:
        nxt = nxt.strip()
        # A verse that ends in a word, or in a translator's bracket ("[to Him]"), gets the same
        # joining punctuation; one that already ends in punctuation is left as it is.
        if out and (out[-1].isalnum() or out[-1] in ")]"):
            out += ";" if nxt[:1].islower() else ("?" if end_mark(out) == "?" else ".")
        elif len(out) > 1 and out[-1] in "”\"’" and out[-2].isalnum():
            # The verse ends on a quotation closed without punctuation ("...done wrong”"): a full stop
            # goes inside the closing mark, a semicolon after it when the next verse goes on.
            out = out + ";" if nxt[:1].islower() else \
                out[:-1] + ("?" if end_mark(out[:-1]) == "?" else ".") + out[-1]
        out += " " + nxt
    return out


def _arabic_num(n):
    return str(n).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


def verse_set(ids):
    """Every single item behind some ids, for repeat checks: a verse range counts as each of its
    verses ("quran:62:9-10" -> quran:62:9, quran:62:10), a carousel's joined ids are split."""
    out = set()
    for i in ids:
        for part in str(i or "").split(","):
            part = part.strip()
            m = re.fullmatch(r"quran:(\d+):(\d+)-(\d+)", part)
            if m:
                s, x, y = map(int, m.groups())
                out |= {f"quran:{s}:{v}" for v in range(x, y + 1)}
            elif part:
                out.add(part)
    return out


def used_ids(days=None):
    """IDs already posted (optionally only within the last `days`)."""
    if not HISTORY.exists():
        return set()
    import datetime as dt
    cutoff = None
    if days:
        cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    ids = set()
    for line in HISTORY.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if cutoff and dt.datetime.fromisoformat(row["posted_at"]) < cutoff:
            continue
        for i in row.get("entry_ids") or [row["entry_id"]]:
            ids.add(i)
    return ids


def search(kind, query, max_len=None, min_len=25, collections=None, limit=25, exclude=()):
    """Keyword search. `query` is a regex matched case-insensitively against
    the English text (and chapter/book name)."""
    pat = re.compile(query, re.I)
    out = []
    for r in _load(kind):
        if r["id"] in exclude:
            continue
        if max_len and r["length"] > max_len:
            continue
        if r["length"] < min_len:
            continue
        if collections and r.get("collection") not in collections:
            continue
        if any(isinstance(v, str) and "\ufffd" in v for v in r.values()):
            continue   # broken character in the source (see integrity.py); never offered
        hay = r["english"] + " " + r.get("book", "") + " " + r.get("surah_english", "")
        if pat.search(hay):
            out.append(r)
    # Prefer the most authoritative and the shortest (they read best on an image).
    # Prefer the two Sahih collections, then lengths that read well on one image.
    rank = {"bukhari": 0, "muslim": 0}
    out.sort(key=lambda r: (rank.get(r.get("collection"), 1), abs(r["length"] - 200)))
    return out[:limit]


def display_text(text):
    """Typographic cleanup only — never changes words."""
    t = re.sub(r"([:,;])(?=[\"“‘'A-Za-z(])", r"\1 ", text)
    t = re.sub(r"\s+", " ", t).strip()
    t = t.replace(" ,", ",")
    # Close an unbalanced quote left open by the source.
    if t.count('"') % 2 == 1:
        t += '"'
    if t.count("“") > t.count("”"):
        t += "”"
    # End with a full stop (or a question mark, see end_mark) if the source stops mid-air.
    if t and t[-1].isalnum():
        t += end_mark(t)
    elif len(t) > 1 and t[-1] in "\"”" and t[-2].isalnum():
        t = t[:-1] + end_mark(t[:-1]) + t[-1]
    elif len(t) > 1 and t[-1] in ")]" and t[-2].isalnum():
        # A translator's bracket at the very end ("... cut off [from all goodness]"): the mark goes after it.
        t += end_mark(t)
    return smart_quotes(t)


def smart_quotes(t):
    out, open_, single_open = [], True, False
    for i, ch in enumerate(t):
        if ch == '"':
            out.append("“" if open_ else "”")
            open_ = not open_
        elif ch == "`":
            out.append("‘")  # transliteration mark for ʿayn (`Aisha), not a quote
        elif ch == "'":
            prev = t[i - 1] if i else " "
            nxt = t[i + 1] if i + 1 < len(t) else " "
            if prev.isalnum() or prev in ".,!?":
                out.append("’")
                if not nxt.isalnum():
                    single_open = False  # a closing quote, not an apostrophe
            else:
                out.append("‘")
                # Only a quote after "said, " / ": " opens a quotation; a mark before
                # a name ('Umar, 'Abdullah) is a transliterated ʿayn.
                if i >= 2 and t[i - 2] in ",:;":
                    single_open = True
        else:
            out.append(ch)
    if single_open and len(out) > 2:
        # The source left a single quotation open. It is nested inside the double one,
        # so it closes first: …running.’” and not …running.”’
        if out[-1] == "”":
            out.insert(len(out) - 1, "’")
        else:
            out.append("’")
    return "".join(out)


def split_narrator(text):
    """'Narrated Abu Huraira: ...' -> ('Narrated Abu Huraira', '...'). Layout only."""
    m = re.match(r"^(Narrated [^:]{2,70}):\s*(.+)$", text)
    if not m:
        return None, text
    narrator, body = m.group(1), m.group(2)
    # "(the wife of the Prophet) Allah's Messenger said..." -> the aside belongs to the narrator.
    p = re.match(r"^(\([^)]{2,60}\))\s*(.+)$", body)
    if p:
        narrator, body = f"{narrator} {p.group(1)}", p.group(2)
    return narrator, body


def reel_story_on(cfg, item):
    """Does this Reel also go out as a Story? From config reels.stories_from: a UTC time
    (e.g. 2026-10-29T21:00:00Z, compared with the Reel's publish time) or a plain date."""
    start = str((cfg.get("reels") or {}).get("stories_from") or "")
    if not start:
        return False
    if "T" in start:
        import datetime as _dt
        p = lambda s: _dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        return p(item["publish_at"]) >= p(start)
    return str(item.get("slot", ""))[:10] >= start
