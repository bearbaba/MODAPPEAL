"""MODAPPEAL logo: scales-of-justice mark on deep navy, PIL only."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = 1024
BG = (13, 20, 38)
GOLD = (255, 220, 120)
ACC = (140, 200, 255)
FG = (232, 238, 252)

img = Image.new("RGB", (S, S), BG)
d = ImageDraw.Draw(img)

# Scales: central pillar, beam, two pans.
cx = S // 2
d.line([(cx, 200), (cx, 640)], fill=GOLD, width=22)
d.line([(cx - 300, 250), (cx + 300, 250)], fill=GOLD, width=22)
d.ellipse([cx - 26, 170, cx + 26, 222], fill=GOLD)
d.line([(cx - 160, 700), (cx + 160, 700)], fill=GOLD, width=26)
d.line([(cx, 640), (cx, 700)], fill=GOLD, width=22)

for px in (cx - 300, cx + 300):
    d.line([(px, 250), (px - 90, 430)], fill=ACC, width=12)
    d.line([(px, 250), (px + 90, 430)], fill=ACC, width=12)
    d.line([(px, 250), (px, 430)], fill=ACC, width=12)
    d.chord([px - 120, 380, px + 120, 540], start=0, end=180, fill=ACC)

font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 118)
text = "MODAPPEAL"
w = d.textlength(text, font=font)
d.text(((S - w) / 2, 770), text, font=font, fill=FG)
font2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 52)
sub = "Consensus Moderation Appeals"
w2 = d.textlength(sub, font=font2)
d.text(((S - w2) / 2, 910), sub, font=font2, fill=ACC)

out = os.path.join(ROOT, "modappeal-logo.png")
img.save(out)
print("saved", out)
