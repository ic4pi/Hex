"""One-of-a-kind geometric sigil per masterclass, seeded by its id. Pure linework, no stock art."""
import hashlib, math, random
from PIL import Image, ImageDraw

def _poly(cx, cy, r, n, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * i / n - math.pi / 2),
             cy + r * math.sin(rot + 2 * math.pi * i / n - math.pi / 2)) for i in range(n)]

def _star(d, cx, cy, r, n, k, rot, w, fill=255):
    pts = _poly(cx, cy, r, n, rot)
    i = 0
    seen = 0
    # gcd handling: draw each cycle of the {n/k} star
    from math import gcd
    g = gcd(n, k)
    for start in range(g):
        cyc = [pts[(start + j * k) % n] for j in range(n // g)]
        d.line(cyc + [cyc[0]], fill=fill, width=w, joint="curve")

def params(topic_id):
    h = int(hashlib.sha256(topic_id.encode()).hexdigest(), 16)
    rnd = random.Random(h)
    n = rnd.choice([5, 6, 7, 8, 9, 10, 12])
    ks = [k for k in range(2, n // 2 + 1) if math.gcd(n, k) == 1 or n % k == 0] or [2]
    return {"n": n, "k": rnd.choice(ks), "n2": rnd.choice([3, 4, 6, 8]), "ticks": rnd.choice([36, 48, 60, 72]),
            "rings": rnd.choice([2, 3]), "dots": rnd.random() < 0.6, "seed": h % 10**6}

def build(topic_id, size=1240, ss=2):
    """Returns (static_mask, spin_a, spin_b): L-mode masks, size x size."""
    p = params(topic_id)
    S = size * ss
    c = S // 2
    w = max(2, ss * 2)
    # static: outer rings + ticks
    st = Image.new("L", (S, S), 0); d = ImageDraw.Draw(st)
    R = S * 0.485
    for i in range(p["rings"]):
        r = R - i * S * 0.014
        d.ellipse([c - r, c - r, c + r, c + r], outline=255 if i == 0 else 150, width=w if i == 0 else max(1, w // 2))
    r1, r2 = R - S * 0.045, R - S * 0.065
    for i in range(p["ticks"]):
        a = 2 * math.pi * i / p["ticks"]
        L = r1 if i % 6 else r1 + S * 0.01
        d.line([(c + r2 * math.cos(a), c + r2 * math.sin(a)), (c + L * math.cos(a), c + L * math.sin(a))], fill=170, width=max(1, w // 2))
    rin = R - S * 0.09
    d.ellipse([c - rin, c - rin, c + rin, c + rin], outline=120, width=max(1, w // 2))
    # spin A: star polygon {n/k} + its polygon + inscribed circle
    a = Image.new("L", (S, S), 0); d = ImageDraw.Draw(a)
    rs = S * 0.385
    _star(d, c, c, rs, p["n"], p["k"], 0, w)
    d.line(_poly(c, c, rs, p["n"]) + [_poly(c, c, rs, p["n"])[0]], fill=110, width=max(1, w // 2))
    ri = rs * math.cos(math.pi * p["k"] / p["n"])
    d.ellipse([c - ri, c - ri, c + ri, c + ri], outline=190, width=max(1, w // 2))
    if p["dots"]:
        for x, y in _poly(c, c, rs, p["n"]):
            q = S * 0.009
            d.ellipse([x - q, y - q, x + q, y + q], fill=255)
    # spin B: inner counter-rotating figure
    b = Image.new("L", (S, S), 0); d = ImageDraw.Draw(b)
    r3 = ri * 0.80
    n2 = p["n2"]
    pts = _poly(c, c, r3, n2, math.pi / n2)
    d.line(pts + [pts[0]], fill=230, width=w, joint="curve")
    _star(d, c, c, r3, n2 if n2 >= 5 else n2 * 2, 2 if n2 >= 5 else 3 if n2 == 3 else 2, math.pi / n2, max(1, w // 2), fill=140) if n2 >= 5 else None
    r4 = r3 * 0.42
    d.ellipse([c - r4, c - r4, c + r4, c + r4], outline=200, width=max(1, w // 2))
    q = S * 0.006
    d.ellipse([c - q, c - q, c + q, c + q], fill=255)
    down = lambda im: im.resize((size, size), Image.LANCZOS)
    return down(st), down(a), down(b)
