# -*- coding: utf-8 -*-
import sys, json; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from crop import *
R = json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/travail/contours.json"))
def zc(nom, im, b, k, g=.55, pct=(1, 99), pas=20):
    A = Image.open(FIC[im]).convert("RGB").crop(b); A = A.resize((int((b[2]-b[0])*k), int((b[3]-b[1])*k)), Image.LANCZOS); m = np.asarray(A).astype(float); l, h = np.percentile(m, pct[0]), np.percentile(m, pct[1]); m = np.clip((m-l)/(h-l), 0, 1)**g*255; c = Image.fromarray(m.astype(np.uint8)); d = ImageDraw.Draw(c); f = ImageFont.load_default(12)
    for x in range((b[0]//pas+1)*pas, b[2], pas): u = (x-b[0])*k; d.line((u, 0, u, 8), fill="yellow"); d.text((u+2, 8), str(x), fill="yellow", font=f)
    for y in range((b[1]//pas+1)*pas, b[3], pas): v = (y-b[1])*k; d.line((0, v, 8, v), fill="yellow"); d.text((10, v-6), str(y), fill="yellow", font=f)
    for s in ("+1", "-1"):
        for q in R[im+s]:
            x, y = (q[0]-b[0])*k, (q[1]-b[1])*k; d.ellipse([x-2, y-2, x+2, y+2], outline=(0, 255, 0))
    c.save(Z+nom+".png"); return c
if __name__ == "__main__":
    a = zc("z1", "D", (1380, 2120, 1660, 2280), 5); b = zc("z2", "D", (1300, 1860, 1510, 2100), 5)
    S = Image.new("RGB", (max(a.size[0], b.size[0]), a.size[1]+b.size[1]+6)); S.paste(a, (0, 0)); S.paste(b, (0, a.size[1]+6)); S.save(Z+"Z12.png"); print(S.size)
