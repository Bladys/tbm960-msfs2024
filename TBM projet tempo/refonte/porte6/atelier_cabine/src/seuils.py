# -*- coding: utf-8 -*-
"""Seuils d'affichage (minSize) des quatre modeles du fuselage, au plancher que le jeu tire du nombre de sommets, pas plus haut. A relancer apres chaque etape qui ajoute des sommets ; sans effet si rien n'a change.
On ecrit le plancher du reglage Ultra : aux reglages High et Medium, le jeu releve lui-meme le seuil d'apres le nombre de sommets.   python seuils.py <dossier des modeles>"""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import decoupe as DC


def sommets(f):
    """(sommets, triangles) d'un niveau, tels que le jeu les compte : un sommet par ligne des tableaux de chaque maillage pose dans la scene"""
    g = json.load(open(f, encoding="utf-8")); A = g["accessors"]; L = [p for n in g["nodes"] if "mesh" in n for p in g["meshes"][n["mesh"]]["primitives"]]; return sum(A[p["attributes"]["POSITION"]]["count"] for p in L), sum(A[p["indices"]]["count"] for p in L) // 3


def ecrit(dossier, modele):
    """met a jour le fichier xml ; rend [(fichier, sommets, triangles, seuil)]"""
    p = os.path.join(dossier, modele + ".xml"); x = t = open(p, encoding="utf-8").read(); L = re.findall(r'<LOD minSize="([\d.]+)" ModelFile="([^"]+)"', x); R = []
    for i, (_, f) in enumerate(L):
        n, k = sommets(os.path.join(dossier, f)); s = 0 if i == len(L) - 1 else math.ceil(10 * DC.plancher(n)) / 10; R.append((f, n, k, s)); t = re.sub(r'minSize="[\d.]+" ModelFile="%s"' % re.escape(f), 'minSize="%g" ModelFile="%s"' % (s, f), t)
    assert all(a[3] > b[3] for a, b in zip(R, R[1:])), ("seuils non decroissants", R)
    if t != x: open(p, "w", encoding="utf-8", newline="\n").write(t)
    return R


def tout(dossier):
    L = []
    for m in DC.MODELES:
        if os.path.exists(os.path.join(dossier, m + ".xml")): L.append("seuils %s : %s" % (m, ", ".join("%g %% (%d sommets)" % (s, n) for _, n, _, s in ecrit(dossier, m))))
    return L


if __name__ == "__main__":
    for l in tout(sys.argv[1]): print(l)
