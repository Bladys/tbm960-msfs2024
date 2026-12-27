import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src"); sys.dont_write_bytecode = True
from redresse import *
from PIL import ImageDraw
import essai, bandeau as BA
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/travail/ref/"
COUL = {0.8: (255, 60, 60), 2.0: (255, 220, 0), 3.0: (0, 255, 90), 4.0: (0, 200, 255)}
noms = [n for n in BA.TOUCHES][:16]; print(list(BA.TOUCHES.items())[:16]); L = [n for n in noms if BA.TOUCHES[n][0] in ("HDG", "APR", "NAV", "AP", "VS", "FLC", "BC", "VNV")]
o = Image.new("RGB", (8 * 236, 4 * 236), (90, 0, 0)); c = 230
for j, k in enumerate("EADN"):
    for i, n in enumerate(L):
        s, x, y = BA.TOUCHES[n]; u, v = BA.X_(x), BA.V_(y); q0 = proj(CAM[k], H2P(pt("bandeau", -u / 25.4, v, BA.ZG + 2)))[0]; ech = np.linalg.norm(proj(CAM[k], H2P(pt("bandeau", -(u + 5) / 25.4, v, 0)))[0] - proj(CAM[k], H2P(pt("bandeau", -(u - 5) / 25.4, v, 0)))[0]) / 10; d = int(round(17 * max(ech, 1.5)))
        a = photo(k); x0, y0 = np.round(q0).astype(int) - d // 2
        if x0 < 0 or y0 < 0 or x0 + d > a.shape[1] or y0 + d > a.shape[0]: continue
        m = a[y0:y0 + d, x0:x0 + d]; lo, hi = np.percentile(m, 1), np.percentile(m, 98); im = Image.fromarray((255 * np.clip((m - lo) / max(hi - lo, 1), 0, 1) ** .8).astype(np.uint8)).resize((c, c), Image.BICUBIC); g = ImageDraw.Draw(im)
        for h, co in COUL.items():
            P_ = [(u + a_ * (BA.LG / 2 - .7), v + b_ * (BA.HG / 2 - .7)) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; q = [tuple((proj(CAM[k], H2P(pt("bandeau", -a_ / 25.4, b_, BA.ZG + h)))[0] - (x0, y0)) * c / d) for a_, b_ in P_]; g.line(q, fill=co, width=1)
        g.text((4, 4), "%s %s" % (k, s), fill=(255, 0, 255)); o.paste(im, (i * 236, j * 236))
o.save(Z + "haut_touches.png"); print(o.size, BA.LG, BA.HG)
