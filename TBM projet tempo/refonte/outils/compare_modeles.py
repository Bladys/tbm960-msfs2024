# -*- coding: utf-8 -*-
"""Compare un modele refait a celui qu'il remplace : rien de ce dont le simulateur a besoin ne doit avoir disparu.
    python compare_modeles.py <dossier de reference> <dossier du modele refait> MODELE [MODELE...] [boites=1] [tol=1.0] [libres=NOEUD,NOEUD : leur trajet a ete change expres, il est affiche sans compter comme un echec]
MODELE : TBM960_FUSELAGE, TBM960_MOTEUR... Pour chaque niveau de detail : noeuds, animations (noms, noeuds vises, durees, positions aux instants 0, 1/4, 1/2, 3/4, 1), matieres, images, triangles par noeud.
ECHEC : un nom de noeud ou d'animation manque, ou un mouvement a change de plus de <tol> mm ou de 0,5 degre. Le reste est affiche pour information. Code de sortie 1 s'il y a un echec."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "avion", "src"))
from gltf_np import Modele
A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); REF, NEUF, NOMS = A[0], A[1], A[2:]; TOL = float(O.get("tol", 1.0)); ECHECS = 0; LIBRES = {x for x in O.get("libres", "").split(",") if x}


def dit(ok, t):
    global ECHECS
    ECHECS += not ok; print(("ok    " if ok else "ECHEC ") + t)


def court(L, n=14): L = sorted(L); return ", ".join(L[:n]) + (" ... (%d en tout)" % len(L) if len(L) > n else "")


def anims(m):
    d = {}
    for a in m.j.get("animations", []):
        T = [m.lit(s["input"]).astype(float) for s in a["samplers"]]; d[a["name"]] = (max(float(t[-1]) for t in T), {m.N[c["target"]["node"]]["name"] for c in a["channels"]})
    return d


def tri(m):
    d = {}
    for n in m.N:
        if "mesh" in n: d[n["name"]] = d.get(n["name"], 0) + sum(m.j["accessors"][p["indices"]]["count"] // 3 for p in m.j["meshes"][n["mesh"]]["primitives"])
    return d


def images(m): return {os.path.basename(i["uri"]) for i in m.j.get("images", [])}


for nom in NOMS:
    for q in range(5):
        fa, fb = (os.path.join(d, "%s_LOD%d.gltf" % (nom, q)) for d in (REF, NEUF))
        if not os.path.exists(fa): continue
        if not os.path.exists(fb): dit(False, "%s niveau %d : fichier absent" % (nom, q)); continue
        a, b = Modele(fa), Modele(fb); na, nb = ({n["name"] for n in m.N} for m in (a, b)); ta, tb = tri(a), tri(b); print("== %s niveau %d : %d -> %d triangles, %d -> %d noeuds" % (nom, q, sum(ta.values()), sum(tb.values()), len(na), len(nb)))
        dit(not na - nb, "noeuds manquants : " + (court(na - nb) or "aucun"))
        if nb - na: print("      noeuds nouveaux : " + court(nb - na))
        aa, ab = anims(a), anims(b); dit(not set(aa) - set(ab), "animations manquantes : " + (court(set(aa) - set(ab)) or "aucune"))
        if set(ab) - set(aa): print("      animations nouvelles : " + court(set(ab) - set(aa)))
        for n in sorted(set(aa) & set(ab)):
            (da, va), (db, vb) = aa[n], ab[n]
            if va - vb: dit(False, "animation %s : ne bouge plus %s" % (n, court(va - vb)))
            if abs(da - db) > .02: dit(False, "animation %s : duree %.3f -> %.3f s" % (n, da, db)); continue
            if q > 1: continue
            pire = (0, 0, "", 0); libre = {}
            for f in (0, .25, .5, .75, 1):
                Wa, Wb = a.mondes({n: da * f}), b.mondes({n: db * f}); ia = {x["name"]: i for i, x in enumerate(a.N)}; ib = {x["name"]: i for i, x in enumerate(b.N)}
                for x in (va & vb):
                    Ma, Mb = Wa[ia[x]], Wb[ib[x]]; e = float(np.linalg.norm(Ma[:3, 3] - Mb[:3, 3])) * 1000; g = float(np.degrees(np.arccos(np.clip((np.trace(Ma[:3, :3].T @ Mb[:3, :3]) - 1) / 2, -1, 1))))
                    if x in LIBRES: libre[x] = max(libre.get(x, (0, 0, 0)), (e, g, f)); continue
                    if max(e / TOL, g / .5) > max(pire[0] / TOL, pire[1] / .5): pire = (e, g, x, f)
            for x, (e, g, f) in sorted(libre.items()): print("      trajet change expres : %s, %.1f mm et %.1f degres au plus, a %.2f" % (x, e, g, f))
            if pire[0] > TOL or pire[1] > .5: dit(False, "animation %s : %s s'ecarte de %.2f mm et %.2f degres a %.2f" % (n, pire[2], pire[0], pire[1], pire[3]))
        ma, mb = ({x["name"] for x in m.j.get("materials", [])} for m in (a, b)); print("      matieres : %d -> %d ; perdues : %s ; nouvelles : %s" % (len(ma), len(mb), court(ma - mb) or "aucune", court(mb - ma) or "aucune")); i1, i2 = images(a), images(b)
        if i1 != i2: print("      images perdues : %s ; nouvelles : %s" % (court(i1 - i2) or "aucune", court(i2 - i1) or "aucune"))
        if q == 0:
            for n in sorted(set(ta) | set(tb), key=lambda n: -abs(tb.get(n, 0) - ta.get(n, 0)))[:30]:
                if ta.get(n, 0) != tb.get(n, 0): print("      %-34s %7d -> %7d" % (n, ta.get(n, 0), tb.get(n, 0)))
        if O.get("boites") and q == 0:
            def boites(m):
                d = {}
                for n, _, _, X, _ in m.morceaux(): lo, hi = X.min(0), X.max(0); d[n] = (np.minimum(lo, d[n][0]), np.maximum(hi, d[n][1])) if n in d else (lo, hi)
                return d
            Ba, Bb = boites(a), boites(b)
            for n in sorted(set(Ba) & set(Bb)):
                e = max(np.abs(Ba[n][0] - Bb[n][0]).max(), np.abs(Ba[n][1] - Bb[n][1]).max()) * 1000
                if e > 3: print("      boite de %-28s change de %.1f mm au plus" % (n, e))
print("RESULTAT : %d echec(s)" % ECHECS); sys.exit(1 if ECHECS else 0)
