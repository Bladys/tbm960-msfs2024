# point f : AILERON_JOINT_NOIR et SPOILER_JOINT_NOIR, de -20 a +15 par .5, croisements et depassement de la peau
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
A = sys.argv[sys.argv.index("--") + 1:]
for cote in ("g", "d"):
    P = lit(A[0], cote); N_ = {p["nom"]: p for p in P}; J = [p for p in P if p["nom"] in ("AILERON_JOINT_NOIR", "SPOILER_JOINT_NOIR")]
    print("=== cote", cote, [(p["nom"], p["os"], len(p["tri"])) for p in J]); vu = {}; hors = {p["nom"]: [] for p in J}; jeu = {p["nom"]: [] for p in J}
    for k in range(71):
        al = -20 + k * .5; pose(P, aileron=al, tab=max(-14, min(14, -al * .6)))
        for p in J:
            B = arbre(p)
            for q in P:
                if q is p or q["nom"].startswith("ETIQ"): continue
                if (q["c"].max(0) < p["c"].min(0) - .02).any() or (q["c"].min(0) > p["c"].max(0) + .02).any(): continue
                o = B.overlap(arbre(q))
                if o: vu.setdefault((p["nom"], q["nom"]), []).append((al, len(o)))
            # depassement : pour chaque sommet, rayon vers le haut puis le bas ; dehors si la peau est sous lui (haut) ou au-dessus de lui (bas)
            c = p["c"]; peau = [N_[n] for n in ("AILE_EXTRADOS", "AILE_INTRADOS", "SPOILER_PLAQUE", "AILE_LEVRE_SPOILER") if n in N_]
            m = -9; ou = None
            for v in c:
                for q in peau:
                    if q["nom"] == "AILE_INTRADOS": h = arbre(q).ray_cast(Vector((v[0], v[1] - 5, v[2])), Vector((0, 1, 0)), 12); d = (h[0].y - v[1]) if h[0] else None
                    else: h = arbre(q).ray_cast(Vector((v[0], v[1] + 5, v[2])), Vector((0, -1, 0)), 12); d = (v[1] - h[0].y) if h[0] else None
                    if d is not None and d > m and d < 3: m = d; ou = (q["nom"], v.round(2).tolist())
            hors[p["nom"]].append((al, m, ou))
            d = min((min(arbre(q).find_nearest(Vector(v))[3] for v in c), q["nom"]) for q in P if q is not p and q["nom"] in ("AILERON_CORPS_G", "AILERON_CORPS", "AILE_LONGERON_AR", "AILE_BORD_AILERON", "AILE_LOGEMENT", "SPOILER_PLAQUE", "AILE_LEVRE_SPOILER", "AILE_FOND_SPOILER", "AILE_EXTRADOS", "AILERON_JOINT_NOIR", "VOLET_CORPS")); jeu[p["nom"]].append((d[0], al, d[1]))
    print("croisements :"); [print("  ", a, "x", b, "%d etats, max %d couples, de %s a %s" % (len(v), max(x[1] for x in v), v[0][0], v[-1][0])) for (a, b), v in sorted(vu.items())] or print("   aucun")
    for n, v in hors.items(): w = max(v, key=lambda x: x[1]); print("  ", n, "depassement maximal de la peau (positif = dehors) %.4f a %s deg, %s" % (w[1], w[0], w[2])); z = min(jeu[n]); print("      plus petit jeu aux sommets %.4f a %s deg avec %s" % z)
