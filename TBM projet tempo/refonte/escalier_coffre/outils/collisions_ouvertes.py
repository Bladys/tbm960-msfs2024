"""collisions_fus.py, avec un second juge valable sur les coques ouvertes (faces jamais vues retirees).
Le controle commun dit "dedans" quand un seul rayon coupe un nombre impair de faces ; sur une coque sans dos, ce nombre ne veut rien dire.
Ici chaque point retenu par ce test est rejuge par l'indice d'enroulement (somme des angles solides / 4 pi) : 1 au fond d'un volume, 0 dehors ; dedans si > seuil (.5).
bl collisions_ouvertes.py -- <blend> sf=<dossier fuselage> [module=] [min=] [etats=] [seuil=.5]"""
import sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; Q0 = dict(a.split("=", 1) for a in A[1:]); SF = Q0["sf"]; SEUIL = float(Q0.get("seuil", .5)); sys.path.insert(0, SF)
src = open(SF + "/collisions_fus.py", encoding="utf-8").read()
JUGES = {}
def enroule(b, v):
    if "tri3" not in b: b["tri3"] = b["co"][b["tri"]]
    t = b["tri3"] - np.asarray(v, float); a, c, d = t[:, 0], t[:, 1], t[:, 2]; la, lc, ld = (np.linalg.norm(x, axis=1) for x in (a, c, d))
    num = np.einsum("ij,ij->i", a, np.cross(c, d)); den = la * lc * ld + np.einsum("ij,ij->i", a, c) * ld + np.einsum("ij,ij->i", c, d) * la + np.einsum("ij,ij->i", d, a) * lc
    return float(np.arctan2(num, den).sum() / (2 * np.pi))
def dedans(a, b, v, d, nom):
    w = enroule(b, v); k = tuple(sorted((a["nom"], b["nom"]))); JUGES.setdefault(k, []).append((round(w, 2), round(-d, 2), nom)); return w > SEUIL
vieux = "if n % 2: pire = -d;"
assert src.count(vieux) == 1, "collisions_fus.py a change : relire"
src = src.replace(vieux, "if n % 2 and dedans(a, b, v, d, nom): pire = -d;")
G_ = dict(__name__="__main__", __file__=SF + "/collisions_fus.py", dedans=dedans); exec(compile(src, "collisions_fus.py", "exec"), G_)
gardes = {tuple(sorted(k)) for k in G_["vus"]}
print("ECARTES par l'indice d'enroulement (coque ouverte, point dehors) :")
for k, L in sorted(JUGES.items()):
    if k in gardes: continue
    w = max(L); print("ECARTE  %-28s %-28s indice au plus %.2f sur %d point(s), %.2f in annonces" % (k[0], k[1], w[0], len(L), max(x[1] for x in L)))
