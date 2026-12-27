# -*- coding: utf-8 -*-
"""Controle : places relatives des figures du manuel (norme APRES, releve du collegue) contre les places mesurees"""
import json, numpy as np, elements as EL
from plans import Pinv
D = {e["code"]: e for e in json.load(open("../../faits/faits_commandes.json", encoding="utf-8"))["elements"]}
E = {}
for d in EL.E: E.setdefault(d.get("code"), d)
def loc(d): return Pinv([d["x"], d["y"], d["a"]])[0]
def test(nom, codes, larg_h):
    P, Q = [], []
    for c in codes:
        r = D[c]["position_relative"]; p = loc(E[c]); P.append([r["x_pct"] / 100, r["y_pct"] / 100]); Q.append(larg_h(p, E[c]))
    P, Q = np.array(P), np.array(Q); out = []
    for k in (0, 1):
        A = np.stack([P[:, k], np.ones(len(P))], 1); s, *_ = np.linalg.lstsq(A, Q[:, k], rcond=None); out.append((s[0], Q[:, k] - A @ s))
    e = np.hypot(out[0][1], out[1][1]) if np.ptp(P[:, 1]) > .02 else np.abs(out[0][1]); print("%-16s echelle %.1f x %.1f mm | ecart moyen %.1f, max %.1f mm" % (nom, abs(out[0][0]), abs(out[1][0]), e.mean(), e.max()), dict(zip(codes, np.round(e, 1))))
bas = lambda p, d: (-p[0] * 25.4, -(p[1]) / np.cos(np.radians(18.25)) * 25.4)
arc = lambda p, d: (-d["arc_mm"], -d["s_mm"])
test("DE ICE", ["GAU-018", "GAU-019", "GAU-020", "GAU-021", "GAU-022", "GAU-023", "GAU-024"], bas)
test("PRESS / ECS", ["CEN-041", "CEN-043", "CEN-044", "CEN-045", "CEN-046"] if D["CEN-041"]["position_relative"] else ["CEN-040", "CEN-042", "CEN-043", "CEN-044", "CEN-045", "CEN-046"], bas)
test("EXT LIGHTS", ["SUP-002", "SUP-003", "SUP-004", "SUP-005"], arc); test("ELECTRIC POWER", ["SUP-009", "SUP-010", "SUP-012", "SUP-013"], arc); test("ENGINE / FUEL", ["SUP-016", "SUP-017", "SUP-018", "SUP-019", "SUP-020"], arc); test("INT LIGHTS", ["SUP-006", "SUP-007", "SUP-008"], arc)
gm = lambda p, d: (-p[0] * 25.4, -p[1] * 25.4)
test("GMC 711", ["CEN-%03d" % i for i in range(8, 27) if i != 25], gm)
