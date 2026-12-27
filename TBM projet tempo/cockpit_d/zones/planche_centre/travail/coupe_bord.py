# -*- coding: utf-8 -*-
"""coupe_bord.py : coupes perpendiculaires au bord haut du bandeau : ma tole et son retour (bleu), la casquette de coque (brun). Axes en mm : vers le nez (droite), vers l'exterieur du bord (haut)."""
import sys, json, numpy as np
A_ = sys.argv[1:]; sys.argv = ["x"]; exec(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/travail/jour.py", encoding="utf-8").read().split('if __name__ == "__main__":')[0])
from PIL import Image, ImageDraw
XS = [float(a) for a in A_] or [17.8, 16.9, 16.0, 15.2, 13.0, 8.0, 0.0, -13.0, -15.6, -16.9]; W, H, e = 640, 420, 9.0; im = Image.new("RGB", (W * 3, H * ((len(XS) + 2) // 3)), (250, 250, 250)); D = ImageDraw.Draw(im); cas = np.char.startswith(N.astype(str), "COQ")
for k, x in enumerate(XS):
    i = np.abs(P[:, 0] - x).argmin(); p, nn, tt = P[i], n[i], t[i]; Q = (T - p) * 25.4; s = Q @ tt; ox, oy = W * (k % 3) + 200, H * (k // 3) + 230; D.rectangle([W * (k % 3), H * (k // 3), W * (k % 3) + W - 2, H * (k // 3) + H - 2], outline=(180, 180, 180)); D.text((W * (k % 3) + 8, H * (k // 3) + 6), "x %.1f" % p[0], fill=(0, 0, 0)); prof = []
    for q in range(-5, 11): D.line([ox + q * 5 * e, oy - 3, ox + q * 5 * e, oy + 3], fill=(200, 200, 200))
    for j in np.flatnonzero((s.min(1) < 0) & (s.max(1) >= 0)):
        pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            if (s[j, a] < 0) != (s[j, b] < 0): r = s[j, a] / (s[j, a] - s[j, b]); w = Q[j, a] + r * (Q[j, b] - Q[j, a]); pts.append((w[2], w @ nn))
        if len(pts) == 2 and max(abs(c) for w in pts for c in w) < 60:
            D.line([ox + pts[0][0] * e, oy - pts[0][1] * e, ox + pts[1][0] * e, oy - pts[1][1] * e], fill=(150, 80, 20) if cas[j] else (20, 60, 200) if N[j] == "PLANCHE_BANDEAU" else (20, 150, 60), width=2)
            if cas[j]: prof += pts
    q = np.array(prof) if prof else np.zeros((0, 2)); g = q[(np.abs(q[:, 1]) < 6) & (q[:, 0] > -12)] if len(q) else q; print("x %6.1f : casquette pres du bord, vers le nez de %s a %s mm ; au plus bas %s mm au-dessus du bord" % (p[0], *((g[:, 0].min().round(1), g[:, 0].max().round(1), g[:, 1].min().round(2)) if len(g) else ("-", "-", "-"))))
im.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/travail/images/coupe_bord.png")
