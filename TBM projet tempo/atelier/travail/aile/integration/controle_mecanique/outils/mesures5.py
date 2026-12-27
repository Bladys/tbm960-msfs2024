import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(precision=3, suppress=True)
P = lit(A[0], "g", etiquettes=True); pose(P); N_ = {p["nom"]: p for p in P}
def boite(n): c = N_[n]["c"]; return c.min(0).round(3), c.max(0).round(3)
print("porte basse panneau", *boite("PORTE_BASSE_PANNEAU")); c = N_["PORTE_BASSE_PANNEAU"]["c"]; k = c[c[:, 2] > c[:, 2].max() - 1.2]; print("   coin avant bas y", k[:, 1].min().round(3))
print("fourche", *boite("JAMBE_FOURCHE")); print("winglet", *boite("SAUMON_WINGLET")); print("sommet", *boite("SAUMON_SOMMET")); print("roue pneu", *boite("ROUEP_PNEU"))
j = N_["JAMBE_FOURCHE"]; n, a = normales(j["c"], j["tri"])
# epaule de la fourche : pente du dessus entre le fut et le bras, dans le plan (x,y), cote exterieur
L = []
for x in np.arange(76.5, 81.0, .15):
    h = arbre(j).ray_cast(Vector((x, -30, -160.9)), Vector((0, -1, 0)), 20)
    if h[0] is not None: L.append((x, h[0].y))
L = np.array(L); print("epaule (x, y dessus) :", [(round(float(x), 2), round(float(y), 2)) for x, y in L]); 
if len(L) > 6: d = np.degrees(np.arctan2(-np.gradient(L[:, 1]), np.gradient(L[:, 0]))); print("   pente deg", d.round(0))
# jeux : aileron / bout d'aile, aileron / aile (ouverture d'extrados), tab
def jeu(noms_a, noms_b, boite_, pas=1):
    B = [arbre(N_[x]) for x in noms_b if x in N_]; R = []
    for m in noms_a:
        if m not in N_: continue
        c = N_[m]["c"]; k = ((c > boite_[0]) & (c < boite_[1])).all(1)
        for v in c[k][::pas]: R.append((min(b.find_nearest(Vector(v))[3] for b in B), v))
    R.sort(key=lambda r: r[0]); return R
ail = [x for x in N_ if x.startswith("AILERON_CORPS")]; print("corps d'aileron", ail)
R = jeu(ail, ["SAUMON_WINGLET", "SAUMON_NERVURE"], ((236, -9, -181), (241, 9, -160))); print("aileron / bout d'aile : min %.3f en %s, mediane des 40 plus proches %.3f" % (R[0][0], R[0][1].round(2), np.median([r[0] for r in R[:40]])))
R = jeu(["TAB_CORPS"], ail, ((200, -9, -185), (240, 9, -160))); print("tab / aileron : min %.4f en %s" % (R[0][0], R[0][1].round(2)))
# ouvertures : largeur de la fente porte de jambe / intrados train rentre
pose(P, train=1); T, I, L_, V, F = reunit(P); print("porte basse train rentre", *boite("PORTE_BASSE_PANNEAU"))
def fente(p0, d, l=.6, pas=.002):
    S = []; prec = None
    for s in np.arange(-l, l, pas):
        q = np.array(p0) + s * np.array(d); h, k, i, t = T.ray_cast(Vector((q[0], -40, q[1])), Vector((0, 1, 0)), 40); nom = "CIEL" if h is None else P[I[i]]["nom"]
        if nom != prec: S.append([nom, 0.0]); prec = nom
        S[-1][1] += pas
    return " | ".join("%s %.3f" % (a, b) for a, b in S)
for lib, p0, d in (("porte de jambe, bord avant x 65", (65, -147.6), (0, 1)), ("bord arriere x 65", (65, -166.35), (0, 1)), ("entre les deux portes a -158", (50.4, -158), (1, 0)), ("porte basse, bord avant x 45", (45, -150.8), (0, 1)), ("bord interieur a -158", (35.5, -158), (1, 0))): print("fente", lib, ":", fente(p0, d, 1.6))
pose(P, train=0)
# hauteur des portes par rapport a la peau, train rentre
pose(P, train=1); intr = arbre(N_["AILE_INTRADOS"])
for nom in ("PORTE_JAMBE_PANNEAU", "PORTE_BASSE_PANNEAU"):
    p = N_[nom]; n, a = normales(p["c"], p["tri"]); f = [i for i, m in enumerate(p["fin"]) if m == "fuselage_ext"]; v = np.unique(p["tri"][np.isin(p["mat"], f) & (n[:, 1] < -.5)]); c = p["c"][v]
    y = np.array([float(np.ravel(G.y_bas(q[0], np.array([q[2]])))[0]) for q in c]); e = y - c[:, 1]; print(nom, "ecart a la peau theorique, positif = dehors : min %.3f, median %.3f, max %.3f (%d sommets)" % (e.min(), np.median(e), e.max(), len(e)))
