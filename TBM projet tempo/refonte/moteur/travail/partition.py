# -*- coding: utf-8 -*-
"""Partage des triangles du module MOTEUR sans double compte : piece par piece et noeud par noeud ; verifie la somme (325 361)."""
import pickle, collections
D = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"; Z = pickle.load(open(D + "rattache.pkl", "rb")); NOM = Z["nom"]; T = collections.defaultdict(collections.Counter)
for nd, l in Z["r"].items():
    for r in l:
        for p, c in collections.Counter(int(x) for x in r["pc"]).items(): T[nd][NOM[p] if p >= 0 else "(Blender)"] += c
tot = 0
for nd in sorted(T): n = sum(T[nd].values()); tot += n; print("%-26s %6d" % (nd, n))
print("total", tot)
G = {"PUITS": lambda n: n.startswith("MOTEUR_PUITS"), "OUVERTURES": lambda n: n == "MOTEUR_OUVERTURES"}
A = collections.Counter(); ou = collections.defaultdict(set)
for nd in T:
    if nd.startswith("MOTEUR_PUITS") or nd == "MOTEUR_OUVERTURES": continue
    for p, c in T[nd].items(): A[p if p != "(Blender)" else "(Blender) " + nd] += c; ou[p if p != "(Blender)" else "(Blender) " + nd].add(nd)
for p, c in A.most_common(): print("  %-34s %6d  %s" % (p, c, ", ".join(sorted(ou[p]))))
pickle.dump((dict(A), {k: dict(v) for k, v in T.items()}), open(D + "partition.pkl", "wb"))
