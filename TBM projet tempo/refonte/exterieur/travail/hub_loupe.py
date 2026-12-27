"""hub_loupe.py : les quatre hublots droits a la loupe (x3), nous en haut, vrai N961PG en bas, regle tous les 10 pixels de la photo"""
from planche import *
a = Image.open(W + "p_hub_nous.png").convert("RGB"); b = Image.open(W + "p_hub_vrai.png").convert("RGB"); k = 3; X = (60, 292, 545, 805); L, Hh = 160, 190
o = Image.new("RGB", (4 * (L * k + 6), 2 * (Hh * k + 26)), "white"); f = FO(13, False); d = ImageDraw.Draw(o)
for j, x in enumerate(X):
    y0 = (66, 52, 40, 20)[j]
    for i, im in enumerate((a, b)):
        px, py = j * (L * k + 6), i * (Hh * k + 26) + 20; o.paste(im.crop((x, y0, x + L, y0 + Hh)).resize((L * k, Hh * k), Image.BICUBIC), (px, py))
        for u in range(x - x % 10 + 10, x + L, 10): d.line([(px + (u - x) * k, py - (8 if u % 50 == 0 else 4)), (px + (u - x) * k, py + (Hh * k if u % 50 == 0 else 5))], fill=(230, 0, 230) if u % 50 == 0 else (0, 0, 0)); (u % 50 == 0) and d.text((px + (u - x) * k - 10, py - 20), str(u), font=f, fill=(0, 0, 0))
        for v in range(y0 - y0 % 10 + 10, y0 + Hh, 10): d.line([(px, py + (v - y0) * k), (px + (L * k if v % 50 == 0 else 6), py + (v - y0) * k)], fill=(230, 0, 230) if v % 50 == 0 else (255, 200, 0)); (v % 50 == 0) and d.text((px + 8, py + (v - y0) * k), str(v), font=f, fill=(255, 0, 0))
o.save(W + "hub_loupe.png"); print(o.size)
