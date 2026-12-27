# coupes du joint capot-fuselage dans des plans contenant l'axe : (a, r) ; usage : coupes.py <sortie.png> angles... ; option f=<npz de la nouvelle feuillure>
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
Z = np.load(sys.argv[1]); OUT = sys.argv[2]; ANG = [float(x) for x in sys.argv[3].split(",")]; NOUV = np.load(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != "-" else None
A0, A1, H, E = -75.6, -71.4, 1.9, 230; W, HH = int((A1 - A0) * E), int(H * E)
noms = [k[:-2] for k in Z.files if k.endswith("|0|v")]
COL = {"JOINT_ROUGE": (210, 20, 30), "CADRE_PORTES": (90, 140, 90), "PEAU_FEUILLURE": (0, 0, 0), "PORTE_G": (40, 90, 220), "PORTE_D": (40, 90, 220), "PORTE_G_INT": (110, 160, 240), "PORTE_D_INT": (110, 160, 240), "CAPOT_INF": (200, 120, 0), "CAPOT_INF_INT": (230, 170, 60)}
def coupe(v, t, th):
    # plan contenant l'axe (0, yc) et l'angle th (0 = haut, vers la gauche) ; rend les segments (a, r)
    yc = -4.0; d = np.array([math.sin(th), math.cos(th)]); n = np.array([d[1], -d[0]]); P = np.stack([v[:, 0], v[:, 1] - yc], 1); s = P @ n; r = P @ d; S = s[t]; m = (S.min(1) < 0) & (S.max(1) >= 0) & (r[t].max(1) > 0); L = []
    for q in t[m]:
        p = []
        for i in range(3):
            a, b = q[i], q[(i + 1) % 3]
            if (s[a] < 0) != (s[b] < 0): k = s[a] / (s[a] - s[b]); p.append((v[a, 2] + k * (v[b, 2] - v[a, 2]), r[a] + k * (r[b] - r[a])))
        if len(p) == 2: L.append(p)
    return L
ims = []
f = ImageFont.truetype("arial.ttf", 20)
for an in ANG:
    th = math.radians(an); S = {n[:-2] if n.endswith("|0") else n: coupe(Z[n + "|v"], Z[n + "|t"], th) for n in noms}
    S = {k: v for k, v in S.items() if v}
    peau = [p for k, v in S.items() if k.startswith("PEAU_AV") for s in v for p in s if -76 < p[0] < -72]
    if not peau: print(an, "pas de peau"); continue
    r1 = max(p[1] for p in peau); im = Image.new("RGB", (W, HH + 30), (255, 255, 255)); dr = ImageDraw.Draw(im); X = lambda p: ((A1 - p[0]) * E, (r1 + .15 - p[1]) * E + 30)
    for g in np.arange(-75.5, -71.4, .5): dr.line([X((g, r1 + .2)), X((g, r1 - 2))], fill=(230, 230, 230)); dr.text((X((g, 0))[0] + 2, HH + 8), "%.1f" % g, fill=(120, 120, 120))
    for g in np.arange(0, 2, .1): dr.line([X((A0, r1 - g)), X((A1, r1 - g))], fill=(240, 240, 240))
    vus = set()
    for k, v in sorted(S.items()):
        c = COL.get(k, (200, 0, 200) if k.startswith("PEAU_AV") else (150, 150, 150)); 
        for s in v:
            if max(s[0][1], s[1][1]) < r1 - 2 or max(s[0][0], s[1][0]) < A0 or min(s[0][0], s[1][0]) > A1: continue
            dr.line([X(s[0]), X(s[1])], fill=c, width=3 if k in COL else 2)
            if k not in vus and k not in COL and not k.startswith("PEAU_AV"): p = X(((s[0][0] + s[1][0]) / 2, (s[0][1] + s[1][1]) / 2)); dr.text(p, k, fill=(90, 90, 90))
            vus.add(k)
    if NOUV is not None:
        for s in coupe(NOUV["v"], NOUV["t"], th): dr.line([X(s[0]), X(s[1])], fill=(0, 170, 0), width=4)
    th_ = "angle %.0f  y %.1f  (r peau %.2f)" % (an, -4 + r1 * math.cos(th), r1); dr.text((6, 4), th_, fill=(0, 0, 0), font=f); ims.append(im); print(th_, sorted(vus))
n = 2; w, h = ims[0].size; pl = Image.new("RGB", (n * w + 10 * (n - 1), (len(ims) + n - 1) // n * (h + 10)), (60, 60, 60))
for i, im in enumerate(ims): pl.paste(im, ((i % n) * (w + 10), (i // n) * (h + 10)))
pl.save(OUT); print(pl.size)
