# -*- coding: utf-8 -*-
"""Preuve comptee qu'aucun noeud ni aucune face n'est oublie par l'outil de livree. Lecture seule.
1. tous les .gltf du dossier des modeles (niveau 0, puis les autres) : quels noeuds portent une planche de livree, et leur module est-il lu par l'outil ?
2. pour chaque planche : triangles du fichier contre triangles vus par l'outil (avion.complet).
3. planches du decor (flancs) : tous les triangles sont-ils dans le lot de peintre.py ?
4. avec « ancien=<dossier> » : couples noeud / planche des modeles d'avant, chacun retrouve dans les nouveaux.
compte_noeuds.py [ancien=<dossier de modeles>] [bref] [partiel : dossier de modeles incomplet] ; code de sortie 1 si quelque chose manque."""
import collections, glob, os, re, sys
import avion as A, peintre as P

LIVREE = sorted({"TBM960_FUSELAGE_MI_ALBD", "TBM960_PUITS_PRINCIPAL_ALBD"} | {f[:-4] for f in os.listdir(A.TEXTURES + ".NOIR_INTEGRAL") if f.endswith("_ALBD.png") and "APERCU" not in f and "ETIQUETTES" not in f and "HUBLOTS" not in f})
CONNUS = {"TBM960_HELICE_INTERNE": "mecanisme du moyeu : porte la planche HELICE, repeinte par pales.py texel par texel, sans avoir besoin de ce module"}      # modules hors de l'outil, vus et acceptes
nu = lambda s: s[:-3] if len(s) > 3 and s[-3:-1] == "_L" else s


def lit(dossier, niv):
    """{(module, noeud, matiere, planche): triangles} lu directement dans les .gltf"""
    o = collections.Counter()
    for f in sorted(glob.glob(os.path.join(dossier, "*_LOD%d.gltf" % niv))):
        mod = os.path.basename(f)[:-len("_LOD0.gltf")]; m = A.Modele(f)
        for n in m.j["nodes"]:
            if "mesh" not in n: continue
            for p in m.j["meshes"][n["mesh"]]["primitives"]:
                mat = m.j["materials"][p["material"]] if "material" in p else {}; nm = mat.get("name", ""); alb = A.image(m, mat.get("pbrMetallicRoughness", {}).get("baseColorTexture"), nm, "ALBD")
                o[(mod, nu(n["name"]), nm, (alb or "-")[:-4] if alb else "-")] += m.j["accessors"][p["indices"]]["count"] // 3
    return o


def main():
    faute = 0; bref = "bref" in sys.argv; anc = next((a[7:] for a in sys.argv[1:] if a.startswith("ancien=")), None)
    niveaux = sorted({int(re.search(r"_LOD(\d)\.gltf$", f).group(1)) for f in glob.glob(A.MODELES + "/*_LOD?.gltf")}); print("modeles :", A.MODELES, "; niveaux", niveaux); print("planches de livree :", ", ".join(p[7:-5] for p in LIVREE))
    for niv in niveaux:
        D = lit(A.MODELES, niv); dehors = {k: n for k, n in D.items() if k[3] in LIVREE and k[0] not in A.MODULES}
        for k, n in dehors.items(): print("niveau %d, %s non lu, admis (%s) : %d triangles" % (niv, k[0], CONNUS[k[0]], n)) if k[0] in CONNUS else print("NIVEAU %d, MODULE NON LU par l'outil : %s, noeud %s, planche %s, %d triangles" % (niv, k[0], k[1], k[3], n)); faute += niv == 0 and k[0] not in CONNUS
        if niv: print("niveau %d : %d triangles sur les planches de livree, %d hors des modules lus" % (niv, sum(n for k, n in D.items() if k[3] in LIVREE), sum(dehors.values()))); continue
        ici = [m for m in A.MODULES if os.path.exists(A.MODELES + "/%s_LOD0.gltf" % m)]; abs_ = [m for m in A.MODULES if m not in ici]; print("modules absents de ce dossier :", abs_) if abs_ else None; faute += len(abs_) if "partiel" not in sys.argv else 0; L = A.complet(sans=(), modules=ici); vu = collections.Counter()
        for g in L.groupes: vu[(g["module"], g["noeud"], g["mat"], (g["alb"] or "-")[:-4] if g["alb"] else "-")] += g["n"]
        tot = collections.Counter()
        for k in sorted(D):
            if k[0] not in A.MODULES: continue
            if D[k] != vu[k]: print("ECART", k, "fichier", D[k], "outil", vu[k]); faute += 1
            if k[3] in LIVREE: tot[k[3]] += 1
        print("niveau 0 : %d triangles dans les fichiers lus, %d vus par l'outil" % (sum(n for k, n in D.items() if k[0] in A.MODULES), len(L.P)))
        for p in LIVREE:
            K = [k for k in sorted(D) if k[3] == p]; print("  %-24s %3d couples noeud/matiere, %7d triangles, vus %7d%s" % (p[7:-5], len(K), sum(D[k] for k in K), sum(vu[k] for k in K), "" if K else "   (aucune face dans ces modeles)"))
            if not bref:
                N = collections.Counter()
                for k in K: N[(k[0], k[1])] += D[k]
                for (m, n), q in sorted(N.items()): print("        %-14s %-30s %7d" % (m[7:], n, q))
        lot = P.lot() if not abs_ else A.complet(modules=ici, garde=lambda a, b, c, d: d in P.FLANCS)
        for p in P.FLANCS:
            q = sum(g["n"] for g in lot.groupes if g["alb"] == p); r = sum(n for k, n in D.items() if k[3] == p[:-4] and not k[1].startswith("PROP_ROTATION"))
            if q != r: print("DECOR, ECART", p, "fichiers", r, "peintre", q); faute += 1
        print("decor : %d triangles dans le lot de peintre.py" % len(lot.P))
        if anc:
            V = lit(anc, 0); V = {k: n for k, n in V.items() if k[3] in LIVREE}; cle = lambda k: ("PIECES FIXES" if k[1] in A.FIXES else k[1], k[3]); X, Y = collections.Counter(), collections.Counter()
            for k, n in V.items(): X[cle(k)] += n
            for k, n in D.items():
                if k[3] in LIVREE: Y[cle(k)] += n
            print("contre l'ancien modele (%s) : %d couples noeud/planche avant, %d apres" % (anc, len(X), len(Y)))
            for k in sorted(set(X) - set(Y)): print("  DISPARU", k, X[k], "triangles"); faute += 1
            for k in sorted(set(Y) - set(X)): print("  nouveau", k, Y[k], "triangles")
            for k in sorted(set(X) & set(Y)):
                if X[k] != Y[k]: print("  nombre change  %-30s %-28s %7d -> %7d" % (k[0], k[1][7:-5], X[k], Y[k]))
    print("RIEN D'OUBLIE" if not faute else "%d OUBLIS OU ECARTS" % faute); return faute


if __name__ == "__main__": sys.exit(1 if main() else 0)
