"""Pull short-form material out of a published masterclass page in hexpo."""
import html, json, re
from pathlib import Path

def clean(s):
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(re.sub(r"\s+", " ", s)).strip()

ABBREV = ("c.", "ca.", "e.g.", "i.e.", "vs.", "dr.", "st.", "mr.", "mrs.", "no.", "fig.", "approx.", "b.c.", "a.d.")
BAD_LABELS = re.compile(r"read next|where to|sources|how to use|about this|credits|journal|further reading|serious student|glossary|exercise|quiz|references|get wrong|gets wrong|reflection|summary|next steps", re.I)
UI_WORDS = re.compile(r"\b(in the text|this course|this page|this masterclass|click|tap|drag|slider|swipe|scroll|toggle|hover|node lights|reach it|below|quiz|neither is therapy|not medical advice)\b", re.I)

def split_sentences(t):
    raw = re.split(r"(?<=[.!?])\s+(?=[A-Z\u201c\"'])", t)
    out = []
    for r in raw:
        if out and (out[-1].lower().endswith(ABBREV) or re.search(r"\b[A-Z]\.$", out[-1])):
            out[-1] += " " + r
        else:
            out.append(r)
    return out

def first_sentences(t, max_chars):
    """Whole sentences up to max_chars; never cuts mid-sentence."""
    parts = split_sentences(t)
    out = ""
    for p in parts:
        if len(out) + len(p) + 1 > max_chars:
            break
        out = (out + " " + p).strip()
    return out

def load_topics(hexpo):
    d = json.load(open(Path(hexpo) / "masterclasses" / "topics.json"))
    return {t["id"]: t for t in d["topics"]}

def extract(hexpo, topic_id, max_cards=3, max_chars=160):
    topics = load_topics(hexpo)
    t = topics[topic_id]
    page = (Path(hexpo) / "masterclasses" / t["file"]).read_text(encoding="utf-8")
    body = re.sub(r"<(script|style)[\s\S]*?</\1>", "", page)
    # Each part: its h2 and the first deck/emph/p that follows
    cards = []
    for m in re.finditer(r"<h2[^>]*>([\s\S]*?)</h2>([\s\S]*?)(?=<h2|$)", body):
        label = clean(m.group(1))
        chunk = m.group(2)
        pm = (re.search(r'<p[^>]*class="[^"]*deck[^"]*"[^>]*>([\s\S]*?)</p>', chunk)
              or re.search(r"<p[^>]*>([\s\S]*?)</p>", chunk))
        if not pm:
            continue
        txt = first_sentences(clean(pm.group(1)), max_chars)
        if len(txt) >= 70 and label and len(label) < 60 and not UI_WORDS.search(txt) and not BAD_LABELS.search(label):
            cards.append({"label": label, "text": txt})
    # Standout lines: .emph paragraphs, short and punchy
    emph = [clean(x) for x in re.findall(r'<p[^>]*class="[^"]*emph[^"]*"[^>]*>([\s\S]*?)</p>', body)]
    emph = [e for e in emph if 40 <= len(e) <= max_chars]
    h1 = re.search(r"<h1[^>]*>([\s\S]*?)</h1>", body)
    kicker = re.sub(r"^\s*[\d.]+\s*[·|-]\s*", "", t.get("kicker", ""))
    return {
        "id": topic_id,
        "title": t["title"],
        "kicker": kicker,
        "blurb": t.get("blurb", ""),
        "category": t.get("category"),
        "url_path": f"/masterclasses/{t['file']}",
        "cards": cards[:max_cards],
        "lines": emph,
    }
