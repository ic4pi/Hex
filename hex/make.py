"""Make a faceless Short from a published masterclass in hexpo.

  python3 -m hex.make --hexpo ../hexpo --id boundary-reality
  python3 -m hex.make --hexpo ../hexpo --all
"""
import argparse, os, sys, tempfile
from pathlib import Path

from . import audio, photos, render
from .extract import extract, load_topics
from .style import SITE

HASHTAGS = {
    "physics-cosmos": "#physics #cosmology #quantum",
    "hermetic-traditions": "#hermeticism #hermetica #esotericism",
    "occult-history": "#occulthistory #esoteric #history",
    "sky-cycles": "#astrology #astronomy #cycles",
    "magick-practice": "#magick #ritual #occult",
    "divination-symbols": "#tarot #divination #symbolism",
    "depth-psychology": "#jung #psychology #shadowwork",
    "society-perception": "#perception #philosophy #society",
    "mind-consciousness": "#consciousness #mind #philosophy",
    "myth-archetype": "#mythology #archetypes #jung",
}


def description(info, credits=()):
    url = f"https://{SITE}{info['url_path']}"
    tags = HASHTAGS.get(info["category"], "#esoteric #occult")
    lines = [f"{info['title']} — {info['blurb']}".strip(" —"), "",
             f"Read the full masterclass: {url}", "",
             f"{tags} #library #esoteric #shorts"]
    if credits:
        lines += ["", *sorted(set(credits))]
    return "\n".join(lines)


def make_one(hexpo, topic_id, out_dir, use_photos=True):
    info = extract(hexpo, topic_id)
    if len(info["cards"]) < 2:
        raise SystemExit(f"{topic_id}: not enough usable sections ({len(info['cards'])})")
    out_dir.mkdir(parents=True, exist_ok=True)
    total, strikes = render.plan(info)
    plates = photos.fetch(info, n=len(info["cards"]) + 1) if use_photos else []
    mp4, png, txt = out_dir / f"{topic_id}.mp4", out_dir / f"{topic_id}.png", out_dir / f"{topic_id}.txt"
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "bed.wav"
        audio.make(topic_id, total, strikes, wav)
        render.render(info, mp4, wav, thumb_path=png, plates=plates)
    txt.write_text(f"TITLE: {info['title']} | Hexposed\n\n{description(info, [p['credit'] for p in plates])}\n", encoding="utf-8")
    print(f"\n{topic_id}: {total:.0f}s -> {mp4}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hexpo", default=os.environ.get("HEXPO_PATH", "../hexpo"))
    ap.add_argument("--id")
    ap.add_argument("--all", action="store_true", help="every published masterclass")
    ap.add_argument("--out", default="out")
    ap.add_argument("--no-photos", action="store_true", help="sigil only, skip Pexels/Unsplash")
    a = ap.parse_args()
    topics = load_topics(a.hexpo)
    ids = [i for i, t in topics.items() if t["status"] == "published"] if a.all else [a.id]
    if not ids or ids == [None]:
        ap.error("give --id <topic id> or --all")
    for i in ids:
        make_one(a.hexpo, i, Path(a.out), use_photos=not a.no_photos)


if __name__ == "__main__":
    main()
