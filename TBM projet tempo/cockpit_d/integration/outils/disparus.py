# -*- coding: utf-8 -*-
"""disparus.py : aucun noeud, aucun mouvement ne disparait en silence d'un export a l'autre (demande du coordinateur, 25/12).
connus.json garde tout ce qui a deja ete exporte une fois ; disparus.json donne, nom par nom ou par debut de nom (avec *), la raison d'une disparition voulue. controle.py echoue sur tout nom sans raison.
  retient(jeu)     ajoute l'export brut a la memoire
  compare(modele)  (disparus justifies {nom: raison}, disparus sans raison, raisons devenues inutiles)"""
import fnmatch, glob, json, os, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path[:0] = [ICI, ICI + "/../../socle"]
C, R = ICI + "/connus.json", ICI + "/disparus.json"


def noms(gltf):
    j = json.load(open(gltf, encoding="utf-8")); return {n["name"] for n in j["nodes"]} | {"mouvement " + a["name"] for a in j.get("animations", [])}


def lit(f): return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}


def retient(jeu, quand=None):
    K = lit(C); f = jeu + "/model/TBM960_COCKPIT_LOD0.gltf"; quand = quand or time.strftime("%d/%m %H:%M", time.localtime(os.path.getmtime(f))); avant = set(K); N = noms(f)
    for n in N: K[n] = quand
    open(C + ".neuf", "w", encoding="utf-8", newline="\n").write(json.dumps(dict(sorted(K.items())), ensure_ascii=False, indent=1)); os.replace(C + ".neuf", C); return sorted(N - avant), sorted(avant - N)


def compare(gltf):
    K, J, N = lit(C), lit(R), noms(gltf); ok, sans, sert = {}, [], set()
    for n in sorted(set(K) - N):
        r = next((m for m in J if fnmatch.fnmatchcase(n.replace("mouvement ", ""), m)), None)
        if r is None: sans.append("%s (vu le %s)" % (n, K[n]))
        else: ok[n] = J[r]; sert.add(r)
    return ok, sans, sorted(set(J) - sert)


if __name__ == "__main__":
    for a in sys.argv[1:]: print(a, *[len(x) for x in retient(a)])
