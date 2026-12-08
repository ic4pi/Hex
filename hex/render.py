"""Frame renderer: slow, still, typographic. Text fades in line by line over a drifting sigil and embers."""
import math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

from . import sigil
from .style import *

SAFE_W = 820                 # text column; Shorts UI crowds the right and bottom edges
CX, CY = W // 2, 930          # sigil centre

ROMAN = ["I", "II", "III", "IV", "V", "VI"]


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def wrap(text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    # avoid a one-word widow on the last line
    if len(lines) > 1 and len(lines[-1].split()) == 1 and len(lines[-2].split()) > 2:
        prev = lines[-2].split()
        lines[-2] = " ".join(prev[:-1])
        lines[-1] = prev[-1] + " " + lines[-1]
    return lines


def tracked(txt, fnt, color, track=0, glow=0):
    """Letter-spaced line -> RGBA crop."""
    widths = [fnt.getlength(c) + track for c in txt]
    w = int(sum(widths)) + 20
    h = int(fnt.size * 1.6)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 10
    for c, cw in zip(txt, widths):
        d.text((x, h * 0.18), c, font=fnt, fill=color + (255,))
        x += cw
    return im


def line_img(txt, fnt, color, track=0, glow=0):
    im = tracked(txt, fnt, color, track)
    if glow:
        pad = glow * 3
        big = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
        big.paste(im, (pad, pad))
        g = big.filter(ImageFilter.GaussianBlur(glow))
        a = g.getchannel("A").point(lambda v: min(255, int(v * 0.9)))
        g = Image.new("RGBA", big.size, GOLD + (0,))
        g.putalpha(a)
        im = Image.alpha_composite(g, big)
    return im


class Element:
    """A pre-rendered crop positioned by its centre x and top y, with timed fade-in."""
    def __init__(self, img, cx, y, delay=0.0, fade=1.1, drift=16):
        self.img, self.cx, self.y, self.delay, self.fade, self.drift = img, cx, y, delay, fade, drift
        self.arr_a = np.asarray(img.getchannel("A"), dtype=np.float32)

    def draw(self, base, t_local, scene_dur, out=0.9):
        k = smooth((t_local - self.delay) / self.fade) * (1 - smooth((t_local - (scene_dur - out)) / out))
        if k <= 0.003:
            return
        a = Image.fromarray((self.arr_a * k).astype(np.uint8), "L")
        y = self.y + (1 - smooth((t_local - self.delay) / self.fade)) * self.drift
        base.paste(self.img.convert("RGB"), (int(self.cx - self.img.width / 2), int(y)), a)


def block(lines, fnt, color, cx, y, gap, delay0=0.0, step=0.55, track=0, glow=0):
    """Stack of lines revealing one after another. Returns elements and bottom y."""
    els = []
    for i, l in enumerate(lines):
        im = line_img(l, fnt, color, track, glow)
        els.append(Element(im, cx, y, delay0 + i * step))
        y += gap
    return els, y


def rule(cx, y, width=300, delay=0.0):
    im = Image.new("RGBA", (width + 40, 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    m = im.height // 2
    d.line([(20, m), (20 + width // 2 - 18, m)], fill=GOLD + (200,), width=2)
    d.line([(20 + width // 2 + 18, m), (20 + width, m)], fill=GOLD + (200,), width=2)
    c = 20 + width // 2
    d.polygon([(c, m - 9), (c + 9, m), (c, m + 9), (c - 9, m)], outline=GOLD_HI + (255,), width=2)
    return Element(im, cx, y, delay, drift=0)


def dots(cx, y, n, active):
    im = Image.new("RGBA", (n * 44 + 20, 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(n):
        x, m = 22 + i * 44, 20
        pts = [(x, m - 9), (x + 9, m), (x, m + 9), (x - 9, m)]
        if i == active:
            d.polygon(pts, fill=GOLD_HI + (255,))
        else:
            d.polygon(pts, outline=MUTED + (200,), width=2)
    return Element(im, cx, y, 0.6, drift=0)


class Scene:
    def __init__(self, dur, elements, sigil_glow):
        self.dur, self.elements, self.sigil_glow = dur, elements, sigil_glow
        self.start = 0.0


def reading_time(text, lo=5.5):
    return max(lo, 2.6 + len(text.split()) / 3.3)


def build_scenes(info):
    scenes = []
    # ── title
    els = []
    kick = info["kicker"].upper() if info["kicker"] else info["category"].replace("-", " ").upper()
    ky = 640
    els.append(Element(line_img(kick, MONO(30), GOLD, track=5), CX, ky, 0.9))
    tl = wrap(info["title"], CINZEL(96), SAFE_W)
    tl_els, y = block(tl, CINZEL(96), CREAM, CX, ky + 80, 122, delay0=1.5, step=0.45, track=2, glow=14)
    els += tl_els
    els.append(rule(CX, y + 26, 340, 2.6))
    bl = info["blurb"]
    if len(bl) >= 60 and bl.strip().lower() != info["title"].strip().lower():
        from .extract import first_sentences
        bl = first_sentences(bl, 140) or bl[:140]
        b_els, y = block(wrap(bl, SERIF_I(46), SAFE_W), SERIF_I(46), TEXT, CX, y + 96, 62, delay0=3.0, step=0.6)
        els += b_els
    scenes.append(Scene(max(6.2, 3.0 + 0.6 * 4 + 1.8), els, 1.0))
    # ── cards
    n = len(info["cards"])
    for i, c in enumerate(info["cards"]):
        els = []
        els.append(Element(line_img(ROMAN[i], CINZEL(44), GOLD_HI, glow=10), CX, 560, 0.2))
        ll = wrap(c["label"].upper(), CINZEL_R(38), SAFE_W)
        l_els, y = block(ll, CINZEL_R(38), GOLD, CX, 650, 56, delay0=0.6, step=0.0, track=3)
        els += l_els
        els.append(rule(CX, y + 14, 220, 1.0))
        body = wrap(c["text"], SERIF_I(60), SAFE_W)
        b_els, y = block(body, SERIF_I(60), CREAM, CX, y + 80, 80, delay0=1.6, step=0.6)
        els += b_els
        els.append(dots(CX, 1560, n, i))
        d = max(6.5, 1.6 + 0.6 * len(body) + max(2.6, len(c["text"].split()) / 5.5))
        scenes.append(Scene(d, els, 0.32))
    # ── end card
    els = []
    els.append(Element(line_img("THE FULL MASTERCLASS", MONO(30), GOLD, track=5), CX, 700, 0.5))
    tl = wrap(info["title"], CINZEL(72), SAFE_W)
    tl_els, y = block(tl, CINZEL(72), CREAM, CX, 780, 92, delay0=1.0, step=0.4, track=2, glow=12)
    els += tl_els
    els.append(rule(CX, y + 22, 300, 2.0))
    els.append(Element(line_img(f"{SITE}/masterclasses", CINZEL_R(44), GOLD_HI, track=2), CX, y + 90, 2.6))
    els.append(Element(line_img("HEXPOSED · THE LIBRARY", MONO(26), MUTED, track=6), CX, y + 190, 3.4))
    scenes.append(Scene(7.0, els, 0.8))
    t = 0.0
    for s in scenes:
        s.start = t
        t += s.dur
    return scenes, t


def make_background():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - CX) / (W * 0.75)) ** 2 + ((yy - CY) / (H * 0.55)) ** 2)
    glow = np.clip(1 - d, 0, 1) ** 2.0
    top = np.clip(1 - np.sqrt(((xx - W * 0.5) / (W * 0.9)) ** 2 + ((yy - H * 0.12) / (H * 0.35)) ** 2), 0, 1) ** 2
    img = np.zeros((H, W, 3), np.float32)
    for c in range(3):
        img[..., c] = BLACK[c] + (DEEP[c] - BLACK[c] + 10) * glow * 1.6 + VIOLET[c] * 0.16 * top
    vig = np.clip(1.15 - 0.55 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2), 0.25, 1)
    img *= vig[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def make_scrim():
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse([-60, 470, W + 60, 1400], fill=170)
    return m.filter(ImageFilter.GaussianBlur(130))


def embers(seed, n=70):
    rnd = random.Random(seed)
    return [dict(x=rnd.uniform(0, W), y=rnd.uniform(0, H), v=rnd.uniform(10, 34), sway=rnd.uniform(8, 40),
                 ph=rnd.uniform(0, 6.28), r=rnd.choice([1, 1, 1.5, 2, 2.5]), tw=rnd.uniform(0.4, 1.4)) for _ in range(n)]


def plate_crop(plate, prog, seed):
    """Slow push-in and drift across a graded plate (1.2x canvas)."""
    pw, ph = plate.size
    z = 1.0 + 0.08 * prog
    bw, bh = W * 1.14 / z, H * 1.14 / z
    dx = (seed % 2 * 2 - 1) * 26 * (prog - 0.5)
    x0 = (pw - bw) / 2 + dx
    y0 = (ph - bh) / 2 - 18 * (prog - 0.5)
    return plate.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh))


def scene_plate(idx, nscenes, nplates):
    """Title and end card share plate 0 so the video bookends; each card gets its own."""
    if idx == 0 or idx == nscenes - 1:
        return 0
    return idx % nplates


def render(info, out_path, audio_path, thumb_path=None, progress=True, max_seconds=None, plates=None):
    scenes, total = build_scenes(info)
    total += 1.2  # tail
    if max_seconds:
        total = min(total, max_seconds)
    nframes = int(total * FPS)
    bg = make_background()
    st, sa, sb = sigil.build(info["id"])
    sa_m, sb_m, st_m = sa, sb, st
    em = embers(sigil.params(info["id"])["seed"])
    rng = np.random.default_rng(3)
    grain = rng.normal(0, 1, (H + 64, W + 64)).astype(np.float32)
    scrim = make_scrim()
    scrim_title = scrim.point(lambda v: int(v * 0.74))
    scrim_body = scrim.point(lambda v: int(v * 0.80))

    plates = [p["img"] if isinstance(p, dict) else p for p in (plates or [])]
    PHOTO_OP = 0.58

    brand = Element(line_img("H E X P O S E D", CINZEL_R(30), MUTED), CX, 235, 0.3, fade=1.5, drift=0)

    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", str(audio_path), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "fast", "-crf", "23",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out_path)],
        stdin=subprocess.PIPE)
    thumb_t = scenes[0].start + 5.6
    for f in range(nframes):
        t = f / FPS
        # which scene, and sigil brightness crossfaded between scenes
        sc = next((s for s in scenes if s.start <= t < s.start + s.dur), scenes[-1])
        idx = scenes.index(sc)
        tl = t - sc.start
        prev_g = scenes[idx - 1].sigil_glow if idx else sc.sigil_glow
        g = prev_g + (sc.sigil_glow - prev_g) * smooth(tl / 1.6)
        # slow push-in over the entire video
        zoom = 1.0 + 0.045 * (t / total)
        base = bg.copy() if zoom == 1.0 else bg.resize((int(W * zoom), int(H * zoom)), Image.BILINEAR).crop(
            ((int(W * zoom) - W) // 2, (int(H * zoom) - H) // 2, (int(W * zoom) - W) // 2 + W, (int(H * zoom) - H) // 2 + H))
        # photography: one graded plate per scene, crossfaded, under everything else
        if plates:
            def layer(i, local):
                pi = scene_plate(i, len(scenes), len(plates))
                return plate_crop(plates[pi], min(1.0, local / scenes[i].dur), pi)
            cur = layer(idx, tl)
            if idx and tl < 1.6:
                cur = Image.blend(layer(idx - 1, scenes[idx - 1].dur), cur, smooth(tl / 1.6))
            base = Image.blend(base, cur, PHOTO_OP * min(1.0, t / 1.5))
        # sigil: rings fade up first, then the stars wake
        open_k = smooth(t / 2.2)
        sc_k = 0.94 + 0.06 * open_k
        def put(mask, fill, op, rot):
            m = mask.rotate(rot, resample=Image.BICUBIC) if rot else mask
            if abs(sc_k - 1) > 1e-3:
                m = m.resize((int(m.width * sc_k),) * 2, Image.BILINEAR)
            m = m.point(lambda v: int(v * op))
            base.paste(fill, (CX - m.width // 2, CY - m.height // 2), m)
        put(st_m, GOLD, 0.85 * g * open_k, t * -0.6)
        put(sa_m, GOLD, 0.95 * g * smooth((t - 0.6) / 2.0), t * 1.8)
        put(sb_m, GOLD_HI, 0.95 * g * smooth((t - 1.0) / 2.0), t * -2.6)
        # darken behind the type so linework never fights the words
        base.paste((0, 0, 0), (0, 0), scrim_body if sc is not scenes[0] else scrim_title)
        # embers
        d = ImageDraw.Draw(base)
        for e in em:
            x = (e["x"] + math.sin(t * 0.5 + e["ph"]) * e["sway"]) % W
            y = (e["y"] - e["v"] * t) % H
            a = (0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * e["tw"] * 2 + e["ph"]))) * 0.75
            col = tuple(int(c * a) for c in GOLD_HI)
            d.ellipse([x - e["r"], y - e["r"], x + e["r"], y + e["r"]], fill=col)
        # text
        brand.draw(base, t, total + 1, out=1.2)
        for s in scenes:
            if s.start - 0.01 <= t < s.start + s.dur + 0.01:
                for el in s.elements:
                    el.draw(base, t - s.start, s.dur)
        if thumb_path and f == int(thumb_t * FPS):
            base.save(thumb_path)
        arr = np.asarray(base, dtype=np.float32)
        ox_, oy_ = rng.integers(0, 64, 2)
        arr = arr + grain[oy_:oy_ + H, ox_:ox_ + W, None] * 1.2
        fade = min(1.0, t / 0.8) * min(1.0, (total - t) / 1.0)
        arr = np.clip(arr * fade, 0, 255).astype(np.uint8)
        ff.stdin.write(arr.tobytes())
        if progress and f % 90 == 0:
            print(f"  {f}/{nframes}", end="\r", flush=True)
    ff.stdin.close()
    ff.wait()
    return total


def plan(info):
    """(total_seconds, strike_times) without rendering, so audio can be built to fit."""
    scenes, total = build_scenes(info)
    return total + 1.2, [s.start + 0.15 for s in scenes]
