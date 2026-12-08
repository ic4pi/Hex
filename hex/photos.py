"""Background photography from Pexels and Unsplash, graded into the Hexposed palette.

Keys come from the environment (never the repo):
    PEXELS_API_KEY        https://www.pexels.com/api/
    UNSPLASH_ACCESS_KEY   https://unsplash.com/developers
Either one works; with both, results are pooled. With neither, videos render with the sigil alone.
"""
import json, os, random, urllib.parse, urllib.request
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

from .style import BLACK, GOLD_HI, H, W

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "photos"
UA = "hexposed-channel/1.0"
UTM = "utm_source=hexposed&utm_medium=referral"

# Search terms per masterclass category. Moody, dark, textural: the grade does the rest.
CATEGORY_QUERIES = {
    "physics-cosmos": ["nebula deep space", "galaxy night sky", "aurora stars"],
    "hermetic-traditions": ["ancient manuscript candle", "old library books", "antique book dark"],
    "occult-history": ["old library", "ancient ruins stone", "antique parchment map"],
    "sky-cycles": ["night sky stars moon", "milky way", "solar eclipse"],
    "magick-practice": ["candle flame dark", "incense smoke dark", "crystals dark"],
    "divination-symbols": ["tarot cards", "crystal ball dark", "candlelight dark"],
    "depth-psychology": ["fog forest dark", "dark water reflection", "misty mountains"],
    "society-perception": ["city lights night", "mirror reflection dark", "crowd silhouette"],
    "mind-consciousness": ["abstract light dark", "ocean waves dark", "neurons"],
    "myth-archetype": ["ancient temple", "stone statue", "moonlit forest"],
}
DEFAULT_QUERIES = ["dark candlelight", "old library", "night sky stars"]


def queries_for(info):
    over = ROOT / "hex" / "queries.json"
    if over.exists():
        m = json.loads(over.read_text())
        if info["id"] in m:
            return m[info["id"]]
    return CATEGORY_QUERIES.get(info.get("category"), DEFAULT_QUERIES)


def _get(url, headers):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **headers})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def _pexels(q, key, per_page=15):
    url = "https://api.pexels.com/v1/search?" + urllib.parse.urlencode(
        {"query": q, "orientation": "portrait", "size": "large", "per_page": per_page})
    data = json.loads(_get(url, {"Authorization": key}))
    return [{
        "provider": "pexels", "id": str(p["id"]), "img": p["src"].get("large2x") or p["src"]["large"],
        "credit": f"Photo by {p['photographer']} on Pexels ({p['url']})",
    } for p in data.get("photos", [])]


def _unsplash(q, key, per_page=15):
    url = "https://api.unsplash.com/search/photos?" + urllib.parse.urlencode(
        {"query": q, "orientation": "portrait", "content_filter": "high", "per_page": per_page})
    data = json.loads(_get(url, {"Authorization": f"Client-ID {key}", "Accept-Version": "v1"}))
    return [{
        "provider": "unsplash", "id": p["id"], "img": p["urls"]["regular"],
        "download": p["links"].get("download_location"),
        "credit": f"Photo by {p['user']['name']} on Unsplash ({p['links']['html']}?{UTM})",
    } for p in data.get("results", [])]


def _fetch_image(item, keys):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"{item['provider']}-{item['id']}.jpg"
    if not f.exists():
        f.write_bytes(_get(item["img"], {}))
        if item["provider"] == "unsplash" and item.get("download"):
            # Unsplash API terms: ping the download endpoint when a photo is used
            try:
                _get(item["download"], {"Authorization": f"Client-ID {keys['unsplash']}"})
            except Exception:
                pass
    return f


def grade(path):
    """Photo -> dark gold duotone plate, 1.2x canvas, ready for a slow push-in."""
    im = Image.open(path).convert("RGB")
    pw, ph = int(W * 1.2), int(H * 1.2)
    im = ImageOps.fit(im, (pw, ph), Image.LANCZOS, centering=(0.5, 0.45))
    g = ImageOps.autocontrast(ImageOps.grayscale(im), cutoff=2)
    g = g.point(lambda v: int(255 * (v / 255) ** 1.25))          # deepen mids
    g = g.filter(ImageFilter.GaussianBlur(1.2))                   # hush detail so type stays king
    duo = ImageOps.colorize(g, black=(6, 3, 10), mid=(74, 44, 22), white=GOLD_HI)
    return duo.point(lambda v: int(v * 0.62))


def fetch(info, n, seed=None):
    """Return up to n graded plates [{'img': PIL, 'credit': str}], or [] if no keys / no network."""
    keys = {"pexels": os.environ.get("PEXELS_API_KEY"), "unsplash": os.environ.get("UNSPLASH_ACCESS_KEY")}
    if not any(keys.values()):
        print("  (no PEXELS_API_KEY / UNSPLASH_ACCESS_KEY set: rendering without photos)")
        return []
    pool, seen = [], set()
    for q in queries_for(info):
        for prov, fn in (("pexels", _pexels), ("unsplash", _unsplash)):
            if not keys[prov]:
                continue
            try:
                for it in fn(q, keys[prov]):
                    if (it["provider"], it["id"]) not in seen:
                        seen.add((it["provider"], it["id"]))
                        pool.append(it)
            except Exception as e:
                print(f"  {prov} '{q}': {e}")
    if not pool:
        return []
    rnd = random.Random(seed if seed is not None else info["id"])
    rnd.shuffle(pool)
    out = []
    for it in pool:
        if len(out) == n:
            break
        try:
            out.append({"img": grade(_fetch_image(it, keys)), "credit": it["credit"]})
        except Exception as e:
            print(f"  skip {it['provider']} {it['id']}: {e}")
    return out
