import numpy as np, sys
from PIL import Image, ImageDraw
O = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/queue/"; D = dict(np.load(O + "outils/coins.npz")); B = D.pop("__bord")
if len(sys.argv) > 2: D["PEAU_FEUILLURE.001"] = np.load(sys.argv[2])["q"]
COL = {"PEAU_FEUILLURE.001": (255, 255, 255), "JOINT_ROUGE": (255, 60, 60), "CADRE_PORTES": (80, 230, 120), "PORTE_G": (90, 160, 255), "PORTE_G_INT": (60, 110, 200), "BANDE_CENTRALE": (255, 200, 0), "BANDE_CENTRALE_INT": (200, 150, 0), "CAPOT_INF": (255, 120, 255), "CAPOT_INF_INT": (190, 80, 190), "POUTRE_CENTRALE": (0, 255, 255), "PEAU_AV_G": (150, 150, 150)}
def coupe(q, axe, v):
    s = q[:, :, axe] - v; m = (s.min(1) < 0) & (s.max(1) > 0); R = []
    for t, d in zip(q[m], s[m]):
        P = [t[i] + (t[(i + 1) % 3] - t[i]) * d[i] / (d[i] - d[(i + 1) % 3]) for i in range(3) if d[i] * d[(i + 1) % 3] < 0]
        if len(P) == 2: R.append(P)
    return R
def dessine(axe, v, haut, e=560):      # haut : coupe x = v (abscisse a, ordonnee profondeur sous la peau) ; sinon coupe y = v
    m = B[:, 2] > 0 if haut else B[:, 1] > 20; i = np.where(m)[0][np.argmin(abs(B[m, 1 if haut else 2] - v))]; a0 = B[i, 3]; s0 = B[i, 2 if haut else 1]; x0, x1, y0, y1 = -.15, .55, -.05, .95; im = Image.new("RGB", (int((x1 - x0) * e), int((y1 - y0) * e)), (18, 18, 22)); d = ImageDraw.Draw(im); L = []
    for k, q in D.items():
        c = COL.get(k, (200, 120, 40)); n = 0
        for a, b in coupe(q.astype(float), axe, v):
            p = [((z[2] - a0 - x0) * e, (s0 - z[1 if haut else 0] - y0) * e) for z in (a, b)]
            if max(p[0][0], p[1][0]) < 0 or min(p[0][0], p[1][0]) > im.size[0] or max(p[0][1], p[1][1]) < 0 or min(p[0][1], p[1][1]) > im.size[1]: continue
            d.line(p, fill=c, width=2); n += 1
        if n: L.append((k, c))
    d.text((6, 4), "%s = %.2f   a_s %.3f" % ("x" if haut else "y", v, a0), fill=(255, 255, 0))
    for i, (k, c) in enumerate(L): d.text((250, 4 + 12 * i), k, fill=c)
    for i in range(-1, 6): d.line([((i / 10 - x0) * e, im.size[1] - 8), ((i / 10 - x0) * e, im.size[1])], fill=(255, 255, 0)); d.text(((i / 10 - x0) * e + 2, im.size[1] - 20), "%.1f" % (i / 10), fill=(255, 255, 0))
    for i in range(0, 10): d.line([(0, (i / 10 - y0) * e), (8, (i / 10 - y0) * e)], fill=(255, 255, 0)); d.text((10, (i / 10 - y0) * e - 6), ".%d" % i, fill=(255, 255, 0))
    return im
I = [dessine(0, 2.95, True), dessine(0, 3.02, True), dessine(1, -5.5, False), dessine(1, -6.2, False), dessine(1, -6.6, False), dessine(1, -6.88, False), dessine(1, -7.05, False), dessine(1, -7.96, False)]
w, h = I[0].size; P = Image.new("RGB", (4 * (w + 6), 2 * (h + 6)), (60, 60, 60))
for i, m in enumerate(I): P.paste(m, ((i % 4) * (w + 6), (i // 4) * (h + 6)))
P.save(O + "img/" + sys.argv[1]); print(P.size)
for k in ("POUTRE_CENTRALE", "BANDE_CENTRALE_INT", "CADRE_PORTES", "JOINT_ROUGE"):
    if k in D: q = D[k]; m = q[:, :, 1].max(1) > 15; print(k, "haut : a min", q[m][:, :, 2].min() if m.any() else None, "x min", abs(q[m][:, :, 0]).min() if m.any() else None)
