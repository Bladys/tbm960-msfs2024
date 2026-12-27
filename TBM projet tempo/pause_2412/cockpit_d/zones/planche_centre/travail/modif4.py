import os
S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src/"
def change(f, L):
    t = open(S + f, encoding="utf-8").read()
    for a, b in L:
        assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, b)
    open(S + f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(S + f + ".neuf", S + f); print(f, len(L), "changements")
change("ecrans.py", [
('CELL_GDU = [(-146.0, 91.9, 2.9), (142.9, -90.4, 3.2)]\n', 'CELL_GDU = [(-146.0, 91.9, 2.9), (142.9, -90.2, 2.95)]; R_COIN = 3.0      # rayon des coins bas de la fenetre : la cellule de droite s\'y loge\n'),
# forme haute : coins bas plus ronds
('n = (k + 1) * 2 + len(B) + len(D) + k + 1; h = slice(n, n + len(X)); C[h, 1] = bosse(C[h, 0]) + d; return C, h',
 'n = (k + 1) * 2 + len(B) + len(D) + k + 1; h = slice(n, n + len(X)); C[h, 1] = bosse(C[h, 0]) + d; q = R_COIN + d; a = np.radians(180 + 90 * np.arange(k + 1) / k); C[:k + 1] = np.stack([-x0 + q + q * np.cos(a), y0 + q + q * np.sin(a)], 1); a = a + math.pi / 2; m = k + 1 + len(B); C[m:m + k + 1] = np.stack([x0 - q + q * np.cos(a), y0 + q + q * np.sin(a)], 1); return C, h'),
# forme basse : memes coins
('if box is None: x0, y0, y1, r = 141.7 + d, -87.9 - d, float(arche(141.7)) + d, 1.6 + d; k = 1.0; h = lambda x: float(bosse(x)) + d\n        else: x0, y0, y1, r = box; k = x0 / 141.7; h = lambda x: y1',
 'if box is None: x0, y0, y1, r = 141.7 + d, -87.9 - d, float(arche(141.7)) + d, 1.6 + d; k = 1.0; h = lambda x: float(bosse(x)) + d; rb = R_COIN + d\n        else: x0, y0, y1, r = box; k = x0 / 141.7; h = lambda x: y1; rb = r'),
('+ arc(-x0 + r, y0 + r, r, Q); g += g[-1:]', '+ arc(-x0 + rb, y0 + rb, rb, Q); g += g[-1:]'),
('cel = [rond(x, y, r + .25, 48) for x, y, r in CELL_GDU]', 'cel = [rond(x, y, r + .18, 48) for x, y, r in CELL_GDU]'),
('en3(rond(x, y, r + .12, 48), z - .22), en3(rond(x, y, r, 48), z - .22), en3(rond(x, y, r, 48), z + .05), en3(rond(x, y, r - .15, 48), z + .12)], ["fond_joint", "fond_joint", "cellule", "cellule"]); p.region([rond(x, y, r - .15, 48)], float(z.max()) + .12, "cellule", 0, (0, 900))',
 'en3(rond(x, y, r + .10, 48), z - .22), en3(rond(x, y, r, 48), z - .22), en3(rond(x, y, r, 48), z + .05), en3(rond(x, y, r - .15, 48), z + .12)], ["fond_joint", "fond_joint", "cellule", "cellule"]); zc = float(z.max()) + .12; co = rond(x, y, 1.45, 48); p.region([rond(x, y, r - .15, 48), co], zc, "cellule", 0, (0, 900)); p.trou(co, zc, zc - .15, "cellule_coeur")'),
])
change("construit.py", [('MA.ajoute("cellule_rouge"', 'MA.ajoute("cellule_coeur", (112, 110, 112), .34, 0, .02, .03, ((112, 110, 112), 0), .05, None, "milieu de la cellule photoelectrique")\nMA.ajoute("cellule_rouge"')])
t = open(S + "construit.py", encoding="utf-8").read(); a = '"cellule", "cellule_rouge", "lettre_garmin"'; assert t.count(a) == 1; t = t.replace(a, '"cellule", "cellule_coeur", "cellule_rouge", "lettre_garmin"'); open(S + "construit.py.neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(S + "construit.py.neuf", S + "construit.py")
change("bandeau.py", [
('    n = (240 if hdg else 240 if alt else 112) if H else (60 if hdg else 40 if alt else 32); return P.tour([(a, z) for a, z, _ in q], n, F, a0=math.pi / 2 * 0 if hdg or alt else None, rayon=ray)\n',
 '''    n = (240 if hdg else 240 if alt else 112) if H else (60 if hdg else 40 if alt else 32); p = P.tour([(a, z) for a, z, _ in q], n, F, a0=0 if hdg or alt else None, rayon=ray)
    if hdg:                                            # les colonnes de sommets a 30 degres du milieu de chaque gouge suivent son arete : arete nette, sans dents
        k = math.pi / 3
        for i, (r, z, x) in enumerate(q):
            zc = min(z, h); e = fond(zc) - x; c = e + 4.2; r0 = q[-2][0] if r < 3 else r; e_ = fond(h) - q[-2][2] if r < 3 else e; c = e_ + 4.2; cs = (r0 * r0 + c * c - 4.2 ** 2) / (2 * r0 * c); dc = math.acos(min(1.0, cs)) if e_ < r0 else 0.0; dc = max(dc, math.radians(12)) if z > 2 else math.pi / 6
            for s in range(n):
                t = 2 * math.pi * s / n; d = (t - math.pi / 2 + k) % (2 * k) - k; a = abs(d); w = a * dc / (k / 2) if a <= k / 2 else dc + (a - k / 2) * (k - dc) / (k / 2); t2 = t + math.copysign(w, d) - d; r2 = ray(t2, i, r); p.v[i * n + s] = (r2 * math.cos(t2), r2 * math.sin(t2), z)
    return p
'''),
('doux_=.5 if H else 0.0)', 'doux_=.35 if H else 0.0)'),
])
