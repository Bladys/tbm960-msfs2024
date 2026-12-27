import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau")
from sup_riat import *
np.set_printoptions(suppress=True, precision=2, linewidth=170)
ext = lambda u, v: np.array([1950 + u / 1.7, 1400 + v / 1.7]); inn = lambda u, v: np.array([2150 + u / 1.7, 2150 + v / 1.7])
x = np.linspace(29.6, 239, 20001)
def sur(f, q, nom):
    a = f(x); X = np.stack([x, G.y_bas(x, a), a], 1); d = np.linalg.norm(proj(X) - q, axis=1); i = int(np.argmin(d)); print("%-58s x %.2f a %.2f  (distance %.2f px)" % (nom, x[i], a[i], d[i])); return x[i]
print("plans communs a la levre : ", {k: round(float(G.x_plan(G.PLANS[k], G.y_bas(np.array([G.PLANS[k][0].x]), np.array([G.LEVRE_B(G.PLANS[k][0].x)]))[0], float(G.LEVRE_B(G.PLANS[k][0].x)))), 2) for k in G.PLANS})
print("rails x", G.RAIL_I.x, G.RAIL_C.x if hasattr(G, "RAIL_C") else "", G.RAIL_E.x, "carenages t (mm)", {k: G.CARENAGES[k]["t"] for k in G.CARENAGES})
sur(G.LEVRE_B, ext(665, 645), "fente du volet / carenage E, cote fuselage"); sur(G.LEVRE_B, ext(1141, 1436), "fente du volet / carenage C, cote bout"); sur(G.LEVRE_B, inn(800, 160), "  idem, autre vue"); sur(G.LEVRE_B, inn(847, 236), "fente du volet / carenage C, cote fuselage"); sur(G.LEVRE_B, inn(1258, 922), "fente du volet / carenage I, cote bout")
sur(G.AILERON_B0, ext(551, 590), "fente de l'aileron / carenage E, cote bout"); sur(G.AILERON_B0, ext(316, 188), "fente de l'aileron / joint du bout d'aile")
for k in ("I", "C", "E"):
    R_ = G.RAILS[k]
    for t in G.CARENAGES[k]["t"]: P0 = np.array([R_.pt(s, 0, t) for s in (-220, -100, -10)]); print("carenage", k, "t", t, "x a la levre", round(float(R_.x + t / 25.4), 2))
# ecart en travers des grandes lignes : profil de gris le long de la normale image
im = np.asarray(Image.open(P).convert("L"), float)
def profil(f, xs, cible, nom, L=14):
    R = []
    for x0 in xs:
        a = float(f(x0)); X = np.array([[x0, float(G.y_bas(x0, a)), a], [x0, float(G.y_bas(x0, a - .5)), a - .5]]); q = proj(X); d = (q[1] - q[0]); n = d / np.linalg.norm(d); s = np.linspace(-L, L, 8 * L + 1); u = q[0] + s[:, None] * n; i, j = u[:, 1].astype(int), u[:, 0].astype(int); w, z = u[:, 1] - i, u[:, 0] - j; g = im[i, j] * (1 - w) * (1 - z) + im[i, j + 1] * (1 - w) * z + im[i + 1, j] * w * (1 - z) + im[i + 1, j + 1] * w * z
        dg = np.convolve(np.gradient(g), np.ones(5) / 5, "same"); k = int(np.argmin(dg) if cible < 0 else np.argmax(dg)); R.append((x0, s[k] / (np.linalg.norm(d) / .5)))      # + : vers l'arriere, en pouces
    R = np.array(R); print("%-40s ecart median %.2f in  (p10 %.2f, p90 %.2f)  n %d" % (nom, np.median(R[:, 1]), np.percentile(R[:, 1], 10), np.percentile(R[:, 1], 90), len(R))); return R
r = profil(G.LEVRE_B, np.r_[np.arange(40, 105, 2.5), np.arange(118, 190, 2.5)], -1, "bord arriere de l'intrados (volet)"); print(r[::6])
r = profil(G.AILERON_B0, np.arange(204, 234, 2.0), -1, "bord de la fente d'aileron"); print(r[::4])
r = profil(G.BOUDIN_B, np.r_[np.arange(36, 105, 2.5), np.arange(116, 165, 2.5), np.arange(192, 214, 2.5)], 1, "bord d'intrados des boudins (noir vers l'avant)"); print(r[::6])
