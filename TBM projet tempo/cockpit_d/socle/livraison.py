# -*- coding: utf-8 -*-
"""livraison.py : ce qu'une zone doit rendre, verifie d'un coup (noms, matieres, budget, cartes, mouvements, voyants, gravures).

blender -b --factory-startup -t 4 --python livraison.py -- <zone> [zone...]      ou   livraison.defauts(zone, objets)
Ecrit socle/assemblage/livraison_<zone>.json et affiche une ligne par defaut. Ne corrige rien."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import *
import grains as GR
PNG = lambda f: tuple(int.from_bytes(open(f, "rb").read(24)[i:i + 4], "big") for i in (16, 20))


def _json(z, n):
    f = os.path.join(D, "zones", z, "sortie", n)
    if not os.path.exists(f): return None, "%s absent" % n
    try: return json.load(open(f, encoding="utf-8")), None
    except Exception as e: return None, "%s illisible : %s" % (n, e)


def defauts(z, O):
    """O : objets de la zone (formes basses). Rend une liste de phrases."""
    L = []; noms = {o.name for o in O}; mat = ZONES[z]; s = os.path.join(D, "zones", z, "sortie"); T = sum(tris(o) for o in O)
    if T > BUDGET[z]: L.append("%d triangles pour %d prevus" % (T, BUDGET[z]))
    m = sorted(n for n in noms if re.search(r"[^A-Za-z0-9_]", n));
    if m: L.append("noms avec un caractere interdit : %s" % m[:8])
    m = sorted({x.name for o in O for x in o.data.materials if x} - {mat, *COMMUNES} - {mat + "__" + g for g in GR.FORCES})
    if m: L.append("matieres encore provisoires ou d'une autre zone : %s" % m[:12])
    m = sorted(o.name for o in O if not o.data.materials or None in list(o.data.materials))
    if m: L.append("faces sans matiere : %s" % m[:8])
    m = sorted(o.name for o in O if len(o.data.uv_layers) != 1)
    if m: L.append("il faut une seule couche de coordonnees de texture : %s" % m[:8])
    m = sorted(o.name for o in O if o.modifiers)
    if m: L.append("modificateurs non appliques : %s" % m[:8])
    m = sorted("%s (%d %%)" % (o.name, 100 * p) for o in O if len(o.data.polygons) for p in [float((ecarts_normales(o.data)[0] < 0).mean())] if p > .02)
    if m: L.append("normales opposees a leur face (la piece sortira noire ; repasser ponderees, ou retourner les faces) : %s" % m[:14])
    m = sorted(o.name for o in O if abs(o.matrix_world.determinant() - 1) > 1e-3)
    if m: L.append("echelle non appliquee ou objet retourne : %s" % m[:8])
    for suf in ("ALBD", "COMP", "NORM"):
        f = os.path.join(s, "texture", "%s_%s.png" % (mat, suf))
        if not os.path.exists(f): L.append("carte %s_%s.png absente" % (mat, suf))
        elif PNG(f) != (4096, 4096): L.append("carte %s_%s.png en %d x %d au lieu de 4096" % ((mat, suf) + PNG(f)))
    M, e = _json(z, "mouvements.json")
    if e: L.append(e)
    else:
        k = set()
        for x in M:
            n = x.get("noeud")
            if n not in noms: L.append("mouvement sans piece : %s" % n)
            if x.get("genre") not in ("rotation", "translation"): L.append("genre inconnu pour %s : %s" % (n, x.get("genre")))
            a = x.get("axe") or [0, 0, 0]
            if abs(sum(v * v for v in a) - 1) > .02: L.append("axe non unitaire : %s %s" % (n, a))
            if not x.get("positions"): L.append("aucune position pour %s" % n)
            elif min(abs(float(v)) for v in x["positions"].values()) > 1e-6: L.append("aucune position ne vaut 0 (la forme livree doit etre une des positions) : %s %s" % (n, x["positions"]))
            if (n, x.get("genre"), tuple(a)) in k: L.append("mouvement en double : %s" % n)
            k.add((n, x.get("genre"), tuple(a)))
            p = x.get("pivot"); o = next((o for o in O if o.name == n), None)
            if o is not None and p is not None and x.get("genre") == "rotation":
                d = (R.blender_vers_h(np.array(o.matrix_world.translation)) - np.array(p, float)); a = np.array(a, float); r = float(np.linalg.norm(d - a * (d @ a)) * 25.4)
                if r > .3: L.append("l'origine de %s est a %.1f mm de son axe" % (n, r))
        for o in O:
            p = o.get("attache")
            if p and p not in noms: L.append("%s est attache a %s, absent" % (o.name, p))
    for n in ("gravures.json", "voyants.json"):
        e = _json(z, n)[1]
        if e: L.append(e)
    return L


if __name__ == "__main__":
    import assemble as AS
    vide(); Z, D_ = AS.reunit(sys.argv[sys.argv.index("--") + 1:] or None)
    for z, O in Z.items():
        L = [t for k, t in D_ if k == z] + defauts(z, O); print("== %s : %d defaut(s)" % (z, len(L))); [print("   -", t) for t in L]; os.makedirs(AS.SORTIE, exist_ok=True); ecrit_json(os.path.join(AS.SORTIE, "livraison_%s.json" % z), L)
