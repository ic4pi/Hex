"""Brand: lifted from hexpo's masterclass pages (near-black, aged gold, violet glow, Cinzel / Cormorant)."""
from pathlib import Path
from PIL import ImageFont

W, H, FPS = 1080, 1920, 30
BLACK = (5, 3, 2)
DEEP = (12, 7, 4)
GOLD = (201, 147, 46)
GOLD_HI = (232, 190, 104)
VIOLET = (91, 58, 143)
MUTED = (138, 120, 96)
TEXT = (214, 201, 176)
CREAM = (242, 232, 213)

SITE = "hexposed.com"
FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"

def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / f"{name}.ttf"), size)

CINZEL = lambda s: font("Cinzel-SemiBold", s)
CINZEL_R = lambda s: font("Cinzel-Regular", s)
SERIF_I = lambda s: font("Cormorant-MediumItalic", s)
SERIF = lambda s: font("Cormorant-Medium", s)
MONO = lambda s: font("Mono-Regular", s)
