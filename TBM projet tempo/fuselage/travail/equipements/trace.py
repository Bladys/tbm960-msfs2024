# trace.py sortie.jpg largeur colonnes "photo:OBJ1,OBJ2[:marge en pouces][:titre][:dx,dy,da decalage d'essai]" ... : photo d'origine agrandie, et la meme avec les silhouettes du modele en vert
import sys; sys.path.insert(0, ".")
from mesure import *
from PIL import ImageOps
Z = np.load("eq_mesh.npz"); s, W, col = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); C = []; w = W // col - 6; ft = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14); SS = 3
def aretes(ph, nom, dec=(0, 0, 0)):
    V, T = Z[nom + "|V"].astype(float) + np.array(dec), Z[nom + "|T"]; k = np.round(V, 3); _, ix = np.unique(k, axis=0, return_inverse=True); ix = ix.reshape(-1); U = np.zeros((ix.max() + 1, 3)); U[ix] = V; F = ix[T]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    c = np.array(CAM[ph]["pos"]); n = np.cross(U[F[:, 1]] - U[F[:, 0]], U[F[:, 2]] - U[F[:, 0]]); f = (n * (c - U[F[:, 0]])).sum(1) > 0; E = {}
    for t, a in zip(F, f):
        for i in range(3):
            e = (min(t[i], t[(i + 1) % 3]), max(t[i], t[(i + 1) % 3])); E.setdefault(e, []).append(a)
    uv, _ = cam(ph, U); return [(uv[a], uv[b]) for (a, b), l in E.items() if len(l) == 1 or (any(l) and not all(l))], uv
for a in sys.argv[4:]:
    q = a.split(":"); ph = q[0]; L = q[1].split(","); mg = float(q[2]) if len(q) > 2 and q[2] else 1.0; dec = [float(v) for v in q[4].split(",")] if len(q) > 4 else (0, 0, 0); A = [aretes(ph, n, dec) for n in L]; uv = np.concatenate([u for _, u in A]); x0, y0 = uv.min(0); x1, y1 = uv.max(0); P = np.concatenate([Z[n + "|V"] for n in L]); g = float(np.hypot(x1 - x0, y1 - y0) / max(np.linalg.norm(np.ptp(P, 0)), .1)); m = mg * g
    b = (int(x0 - m), int(y0 - m), int(x1 + m) + 1, int(y1 + m) + 1); im = Image.fromarray(image(ph).astype(np.uint8)); k = ((w - 4) / 2) / (b[2] - b[0]); T = (int((b[2] - b[0]) * k), int((b[3] - b[1]) * k)); c0 = ImageOps.autocontrast(im.crop(b), cutoff=.3).resize(T, Image.LANCZOS); t = c0.resize((T[0] * SS, T[1] * SS)); d = ImageDraw.Draw(t)
    for E, _ in A:
        for p, r in E: d.line([((p[0] - b[0]) * k * SS, (p[1] - b[1]) * k * SS), ((r[0] - b[0]) * k * SS, (r[1] - b[1]) * k * SS)], fill=(0, 255, 60), width=SS)
    o = Image.new("RGB", (w, T[1] + 18), (30, 30, 30)); o.paste(c0, (0, 18)); o.paste(t.resize(T, Image.LANCZOS), (T[0] + 4, 18)); ImageDraw.Draw(o).text((3, 1), "%s  %s  %.1f px/po" % (ph, q[3] if len(q) > 3 else q[1][:60], g), font=ft, fill=(255, 255, 0)); C.append(o)
Y = [0] * col; P = []
for im in C: i = Y.index(min(Y)); P.append((im, i, Y[i])); Y[i] += im.height + 6
o = Image.new("RGB", (W, max(Y)), (60, 60, 60))
for im, i, y in P: o.paste(im, (i * (w + 6), y))
o.save(s, quality=92); print(s, o.size)
