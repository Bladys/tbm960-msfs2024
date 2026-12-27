from rendu import *
from cam import base, proj
p = np.load(W + "cam2b.npy"); S = Scene(["HELICE"], FERME, q=512)
for k, q in enumerate(S.pieces):
    g = S.M == k; print(q["noeud"], q["mat"], g.sum(), S.P[g].reshape(-1, 3).min(0).round(3), S.P[g].reshape(-1, 3).max(0).round(3))
g = np.array([("DETAIL" in q["noeud"]) for q in S.pieces])[S.M]; X = S.P[g]; c = S.P[g].reshape(-1, 3); r = np.hypot(c[:, 0], c[:, 1]); print("rayon max", r.max(), "z des bouts", c[r > r.max() - .02][:, 2].min(), c[r > r.max() - .02][:, 2].max()); a = np.degrees(np.arctan2(c[r > r.max() - .01][:, 1], c[r > r.max() - .01][:, 0])); print("azimuts des bouts", np.unique(a.round(0)))
from PIL import ImageDraw
U = Image.open(REF + "user_2.png").convert("RGB"); poly = np.array([(164, 238.5), (170, 231), (179, 223), (192, 221), (215, 223), (240, 227), (280, 235), (315, 246), (335, 252.4), (316, 259), (298, 266)], float); masq = Image.new("L", U.size); ImageDraw.Draw(masq).polygon([tuple(q) for q in poly], fill=1); M0 = np.asarray(masq) > 0
# zone utile : au-dessus de la casquette seulement
def casquette():  # bord haut de la casquette dans l'image (x -> y)
    x = np.array([0, 40, 80, 130, 180, 230, 280, 320, 350, 400, 450, 500, 560, 618]); y = np.array([355, 330, 316, 306, 298, 286, 272, 259, 248, 228, 205, 186, 168, 150]); return np.interp(np.arange(U.size[0]), x, y)
B = casquette(); yy, xx = np.mgrid[:U.size[1], :U.size[0]]; vis = yy < B[None, :]
best = []
for t in np.arange(-36, 36, 1.):
    ca, sa = np.cos(np.radians(t)), np.sin(np.radians(t)); Y = X.reshape(-1, 3).copy(); Y[:, 0], Y[:, 1] = ca * Y[:, 0] - sa * Y[:, 1], sa * Y[:, 0] + ca * Y[:, 1]; u = proj(p, Y).reshape(-1, 3, 2); im = Image.new("L", U.size); d = ImageDraw.Draw(im)
    for q in u: d.polygon([tuple(e) for e in q], fill=1)
    m = (np.asarray(im) > 0) & vis; best.append(((m & M0).sum() / max(1, (m | M0).sum()), t, m))
best.sort(key=lambda e: -e[0])
for b in best[:5]: print("recouvrement %.3f  azimut %+.0f" % b[:2])
o = U.copy(); a = np.asarray(o).copy(); m = best[0][2]; e = m ^ (np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1) & m); a[e] = (255, 0, 0); Image.fromarray(a).crop((0, 120, 620, 420)).resize((1240, 600), Image.LANCZOS).save(W + "z_pale2.png")
