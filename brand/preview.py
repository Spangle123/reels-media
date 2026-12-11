#!/usr/bin/env python3
"""Mock of the profile page (header, bio, highlights, 3:4 grid) from the rendered assets, to judge the brand at real size."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
W = 1080; im = Image.new("RGB", (W, 1700), (0, 0, 0)); d = ImageDraw.Draw(im)
F = lambda s, w="Bold": ImageFont.truetype(f"/usr/share/fonts/truetype/google-fonts/Poppins-{w}.ttf", s)
def circ(img, size, xy):
    img = img.resize((size, size)); m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size-1, size-1), fill=255); im.paste(img, xy, m)
circ(Image.open(f"{A}/profile_picture.png").convert("RGB"), 220, (50, 60))
for i, (n, l) in enumerate([("3", "posts"), ("0", "followers"), ("0", "following")]):
    d.text((370+i*230, 110), n, font=F(48), fill="white"); d.text((370+i*230, 170), l, font=F(34, "Regular"), fill="white")
y = 310
for t, f, c in [("Billion-Dollar Mistakes", F(38), "white"), ("Education", F(32, "Regular"), (160, 160, 160)),
                ("One billion-dollar business mistake a day.", F(34, "Regular"), "white"),
                ("Learn it in 40 seconds, not 40 years.", F(34, "Regular"), "white"),
                ("Free: 10 Billion-Dollar Lessons", F(34, "Regular"), "white"), ("link in bio", F(34, "Medium"), (130, 180, 255))]:
    d.text((50, y), t, font=f, fill=c); y += 52
for i, n in enumerate(["start_here", "blunders", "genius_moves", "free_playbook"]):
    circ(Image.open(f"{A}/highlight_{n}.jpg").convert("RGB").crop((0, 420, 1080, 1500)), 150, (50+i*200, y+30))
    d.text((50+i*200, y+190), n.replace("_", " ").title(), font=F(24, "Regular"), fill="white")
y += 260; cw = (W-6)//3; ch = int(cw*4/3)
covers = sorted([f for f in os.listdir(A) if f.startswith("cover_")], reverse=True)[:3]
for i, s in enumerate(covers):
    c = Image.open(f"{A}/{s}").convert("RGB"); top = 240; im.paste(c.crop((0, top, 1080, top+1440)).resize((cw, ch)), (i*(cw+3), y))
im.crop((0, 0, W, y+ch)).save(f"{A}/profile_preview.jpg", quality=90); print(f"{A}/profile_preview.jpg")
