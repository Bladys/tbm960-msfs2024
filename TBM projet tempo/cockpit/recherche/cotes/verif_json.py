# -*- coding: utf-8 -*-
"""Controle final de faits_cotes.json : champs, plans, doublons, bornes."""
import json, math, collections
J = json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/faits_cotes.json", encoding="utf-8"))
print("cles :", list(J)); E = J["elements"]; print(len(E), "elements ; exemple :", json.dumps(E[0], ensure_ascii=False)[:600])
print("champs :", collections.Counter(k for e in E for k in e).most_common())
for k in ("nom", "x", "y", "a", "methode", "incertitude_mm", "norme"):
    m = [e.get("id") for e in E if e.get(k) in (None, "")]; print("vide", k, len(m), m[:12])
print("norme :", collections.Counter(e["norme"] for e in E)); print("plan :", collections.Counter(str(e.get("plan")) for e in E))
P = {"ecran": (-113.18, .1078, 13.53), "bandeau": (-113.99, .1078, 19.15), "colonne": (-113.12, .1078, 13.52), "bas": (-114.58, .4537, 6.83)}
for e in E:
    p = e.get("plan")
    if p in P and None not in (e["y"], e["a"]):
        a0, k, y0 = P[p]; d = e["a"] - (a0 + k * (e["y"] - y0))
        if abs(d) > .06: print("hors plan", e["id"], p, e["nom"][:50], round(d, 3))
    if None not in (e["x"], e["y"], e["a"]) and not (-26 < e["x"] < 26 and -16 < e["y"] < 33 and -190 < e["a"] < -108): print("hors bornes", e["id"], e["nom"], e["x"], e["y"], e["a"])
c = collections.Counter(e["nom"] for e in E); print("noms en double :", [k for k, v in c.items() if v > 1][:20])
q = collections.defaultdict(list)
for e in E:
    if None not in (e["x"], e["y"], e["a"]): q[(round(e["x"], 2), round(e["y"], 2), round(e["a"], 2))].append((e["id"], e["nom"][:40], e["norme"][:5]))
print("meme place :", [v for v in q.values() if len(v) > 1][:12])
