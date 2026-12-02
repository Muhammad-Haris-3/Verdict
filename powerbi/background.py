"""Draw the page background (sidebar, KPI frames, tile titles) for the Power BI dashboard.
Visuals sit on top with transparent backgrounds. Run: python powerbi/background.py
Layout in 1280x720 canvas units, drawn at 2x. Use the @2x file in an Image visual (Fit).
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2
BG, SIDE, CARD, LINE = "#F7F6FB", "#1E1B4B", "#FFFFFF", "#E6E4F0"
TEXT, MUTED, BLUE, RED = "#1E1B4B", "#6B6880", "#4F46E5", "#DC2626"
FONT, BOLD, EMOJI = "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/seguiemj.ttf"
f = lambda path, size: ImageFont.truetype(path, size * S)

KPI_X = [216, 428, 640, 852, 1064]            # 5 cards, 200 wide, y 80-168; value at (x+60, 110, 132, 48)
KPIS = [("🎯", "#4F46E5", "Error rate promised"), ("✅", "#16A34A", "Look once, at the end"),
        ("👀", "#DC2626", "Look every day"), ("✖", "#C98A0B", "Times more false wins"),
        ("🛠", "#1E1B4B", "Fixed threshold, 4 looks")]
TILES = {"A": (216, 180, 340, 524), "C": (568, 180, 360, 524),
         "B": (940, 180, 324, 256), "D": (940, 448, 324, 256)}
TITLES = {"A": "False wins by how often you look · line = 5%",
          "C": "Daily looks: false wins pile up (20k re-run)",
          "B": "The fix, measured vs published",
          "D": "Day the false win first appeared"}


def box(d, x, y, w, h, fill=CARD, r=12, outline=LINE):
    d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], r * S, fill=fill, outline=outline, width=S)


def tint(color, k=0.15):
    c = Image.new("RGB", (1, 1), color).getpixel((0, 0))
    return "#%02x%02x%02x" % tuple(int(a * k + 255 * (1 - k)) for a in c)


im = Image.new("RGB", (1280 * S, 720 * S), BG)
glow = Image.new("RGB", im.size, BG)
ImageDraw.Draw(glow).ellipse([860 * S, -300 * S, 1460 * S, 220 * S], fill="#E0DEFA")
im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(120 * S)), 0.9)
d = ImageDraw.Draw(im)

# Sidebar: brand, nav, finding card, footer.
d.rectangle([0, 0, 196 * S, 720 * S], fill=SIDE)
box(d, 20, 22, 36, 36, fill=BLUE, r=10, outline=None)
d.text((38 * S, 40 * S), "🔬", font=f(EMOJI, 17), embedded_color=True, anchor="mm")
d.text((66 * S, 24 * S), "Verdict", font=f(BOLD, 17), fill="#FFFFFF")
d.text((66 * S, 45 * S), "A/B test peeking", font=f(FONT, 10), fill="#A5A3C9")
d.text((20 * S, 96 * S), "DASHBOARD", font=f(BOLD, 9), fill="#A5A3C9")
box(d, 12, 116, 172, 36, fill="#2E2A6B", r=10, outline=None)
d.rectangle([12 * S, 124 * S, 15 * S, 144 * S], fill=BLUE)
d.text((36 * S, 134 * S), "🧪", font=f(EMOJI, 13), embedded_color=True, anchor="mm")
d.text((54 * S, 134 * S), "The Cost of Peeking", font=f(BOLD, 12), fill="#FFFFFF", anchor="lm")
box(d, 12, 444, 172, 260, fill="#2A2660", r=12, outline="#3B3680")
d.text((24 * S, 458 * S), "THE FINDING", font=f(BOLD, 9), fill="#C4B5FD")
d.text((24 * S, 476 * S), "An A/B test promises a 5%\nfalse-win rate. That only\nholds if you look once.\nChecking every day for\nfour weeks makes 28.6% of\ntests with no real\ndifference look like\nwinners.",
       font=f(FONT, 10), fill="#FFFFFF", spacing=4 * S)
d.text((24 * S, 628 * S), "Two-proportion z-test\n4,000 simulated tests, seed 42\nFix: Pocock-style threshold\nBuilt by Muhammad Haris",
       font=f(FONT, 9), fill="#A5A3C9", spacing=3 * S)

# Header.
d.text((216 * S, 16 * S), "What Does Peeking at an A/B Test Cost?", font=f(BOLD, 20), fill=TEXT)
d.text((216 * S, 44 * S), "Simulated A/A tests: both arms identical, so every winner is false · 10% conversion, 400 visitors a day per arm, 28 days",
       font=f(FONT, 11), fill=MUTED)

for x, (icon, color, label) in zip(KPI_X, KPIS):
    box(d, x, 80, 200, 88)
    box(d, x + 12, 104, 38, 38, fill=tint(color), r=10, outline=color)
    d.rounded_rectangle([(x + 12) * S, 162 * S, (x + 188) * S, 164 * S], S, fill=color)
    d.text(((x + 31) * S, 123 * S), icon, font=f(EMOJI, 17), embedded_color=True, anchor="mm")
    d.text(((x + 60) * S, 92 * S), label, font=f(FONT, 10), fill=MUTED)

for key, (x, y, w, h) in TILES.items():
    box(d, x, y, w, h)
    d.text(((x + 16) * S, (y + 12) * S), TITLES[key], font=f(BOLD, 12), fill=TEXT)

im.save("powerbi/bg_verdict@2x.png", dpi=(192, 192))
im.resize((1280, 720), Image.LANCZOS).save("powerbi/bg_verdict.png", dpi=(96, 96))
print("ok")
