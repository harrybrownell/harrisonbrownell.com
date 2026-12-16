# Builds the Playground card art: every image/loop in play_items.json, centre-cropped
# to the card's art window (about 0.65:1) at 600x920, plus the card back.
import json, os, subprocess, sys
from PIL import Image, ImageSequence
SRC = "/home/claude/gh/harrisonbrownell-site"
OUT = "/home/claude/cards"
W, H = 680, 960   # card window (~0.65:1) plus bleed on every side for the hover parallax
items = json.load(open("/home/claude/play_items.json"))
names = []
def crop(im):
    im = im.convert("RGB")
    r = W / H; iw, ih = im.size
    if iw / ih > r: nw = int(ih * r); im = im.crop(((iw - nw) // 2, 0, (iw - nw) // 2 + nw, ih))
    else: nh = int(iw / r); im = im.crop((0, (ih - nh) // 2, iw, (ih - nh) // 2 + nh))
    return im.resize((W, H), Image.LANCZOS)
for it in items:
    if it["k"] == "e": continue
    f = it.get("f") or it.get("t")
    p = os.path.join(SRC, f.replace("../", ""))
    stem = os.path.splitext(os.path.basename(p))[0].split("_", 1)[-1] if len(os.path.basename(p)) > 25 and os.path.basename(p)[24] == "_" else os.path.splitext(os.path.basename(p))[0]
    if p.endswith(".mp4"):
        tmp = "/tmp/card_frame.png"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "1", "-i", p, "-frames:v", "1", tmp], check=True)
        im = Image.open(tmp)
    else:
        im = Image.open(p)
        if getattr(im, "is_animated", False): im.seek(0)
    if min(im.size) < 300: print("small:", stem, im.size)
    crop(im).save(os.path.join(OUT, stem + ".webp"), quality=82, method=6)
    names.append(stem + ".webp")
back = Image.open("/mnt/user-data/uploads/704eae75-image.png").convert("RGB").resize((800, 1200), Image.LANCZOS)
back.save(os.path.join(OUT, "_back.webp"), quality=86, method=6)
json.dump(sorted(set(names)), open("/home/claude/cards.json", "w"))
print(len(set(names)), "cards")
