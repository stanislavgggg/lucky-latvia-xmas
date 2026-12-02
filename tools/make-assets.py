# Builds web assets from the supplied Snegurochka art (tools/snegurochka-src.png, 1254x1254 RGBA).
import numpy as np
from PIL import Image
src = Image.open("tools/snegurochka-src.png").convert("RGBA")
bbox = src.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox()
full = src.crop(bbox)
full.thumbnail((800, 800), Image.LANCZOS)
q = 80
while True:
    full.save("assets/character.webp", quality=q, method=6)
    import os
    if os.path.getsize("assets/character.webp") < 200_000 or q <= 60: break
    q -= 6
print("full", full.size, q, os.path.getsize("assets/character.webp"))
av = src.crop((380, 0, 840, 460)).resize((176, 176), Image.LANCZOS)
av.save("assets/character-avatar.webp", quality=88, method=6)
