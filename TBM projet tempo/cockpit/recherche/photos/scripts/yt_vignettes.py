# Planches de vignettes publiques d'une vidéo YouTube (celles de la barre de lecture), assemblées avec l'heure
# usage : yt_vignettes.py page.html id dossier_sortie [pas_en_s]
import re, sys, json, subprocess, os, io
from PIL import Image, ImageDraw
f, vid, out = sys.argv[1:4]
pas = float(sys.argv[4]) if len(sys.argv) > 4 else 0
s = open(f, encoding="utf-8", errors="replace").read()
m = re.search(r'"playerStoryboardSpecRenderer":\{"spec":"([^"]+)"', s)
spec = json.loads('"' + m.group(1) + '"')
base, *levels = spec.split("|")
L = len(levels) - 1
w, h, n, c, r, dt, nm, sig = levels[L].split("#")
w, h, n, c, r, dt = map(int, (w, h, n, c, r, dt))
print("niveau", L, "vignette", w, "x", h, "nombre", n, "grille", c, r, "pas ms", dt)
os.makedirs(out, exist_ok=True)
tiles = []
for k in range((n + c*r - 1)//(c*r)):
    u = base.replace("$L", str(L)).replace("$N", nm.replace("$M", str(k))) + "&sigh=" + sig
    p = os.path.join(out, "%s_sb%02d.jpg" % (vid, k))
    if not os.path.exists(p):
        subprocess.run(["curl", "-sL", "--max-time", "60", "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "-o", p, u], stdin=subprocess.DEVNULL)
    try: im = Image.open(p).convert("RGB")
    except Exception as e: print("illisible", p, e); continue
    for j in range(c*r):
        i = k*c*r + j
        if i >= n: break
        x, y = (j % c)*w, (j // c)*h
        if x + w <= im.width + 2 and y + h <= im.height + 2: tiles.append((i*dt/1000, im.crop((x, y, x+w, y+h))))
if pas:
    sel, nxt = [], -1
    for t, im in tiles:
        if t >= nxt: sel.append((t, im)); nxt = t + pas
    tiles = sel
cols = 10 if w >= 160 else 16
per = cols * 12
for q in range(0, len(tiles), per):
    part = tiles[q:q+per]; rows = (len(part) + cols - 1)//cols
    S = Image.new("RGB", (cols*w, rows*(h+11)), (20, 20, 20)); d = ImageDraw.Draw(S)
    for i, (t, im) in enumerate(part):
        X, Y = (i % cols)*w, (i // cols)*(h+11)
        S.paste(im, (X, Y+11)); d.text((X+2, Y), "%d:%02d (%d s)" % (t//60, t % 60, t), fill=(255, 230, 90))
    p = os.path.join(out, "%s_planche%02d.jpg" % (vid, q//per)); S.save(p, quality=88); print(p, S.size)
