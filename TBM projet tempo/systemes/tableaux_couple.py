# -*- coding: utf-8 -*-
"""Lit les tableaux de couple maximal du manuel (section 5.8) avec la position des nombres dans la page. Case vide a gauche = 100 %."""
import re, json, collections
import pymupdf
R = "H:/TBM 980/TBM 960/TBM projet tempo/"; doc = pymupdf.open(R + "refs/pim960/pim960.pdf")
T = collections.defaultdict(dict); pages = collections.defaultdict(list); lignes = collections.defaultdict(lambda: collections.defaultdict(dict))
for p in range(424, 520):
    pg = doc[p]; mots = pg.get_text("words"); txt = pg.get_text()
    m = re.search(r"Table 5\.8\.(\d+) - (MX\w+) Power \(FL ([<>]) 200\)([^\n]*)", txt)
    if not m or "References" in m.group(0): continue
    n = int(m.group(1)); titre = m.group(2) + " " + m.group(4).strip(" –") ; pages[n].append(p + 1)
    # entetes de colonnes : les niveaux de vol, tous a la meme hauteur
    W = [(w[0], w[1], w[2], w[3], w[4]) for w in mots]; H = collections.defaultdict(list)
    for x0, y0, x1, y1, t in W:
        if re.fullmatch(r"\d{1,3}", t): H[round((y0 + y1) / 2)].append(((x0 + x1) / 2, int(t)))
    ent = None
    for y in sorted(H):
        L = sorted(H[y]); v = [a[1] for a in L]
        if len(v) >= 6 and all(b - a == v[1] - v[0] for a, b in zip(v, v[1:])) and v[1] - v[0] in (10, 20) and v[0] >= 0 and v[-1] <= 310: ent = (y, L); break
    if not ent: print("pas d'entete page", p + 1, n); continue
    col = ent[1]; pas = col[1][0] - col[0][0]
    G = collections.defaultdict(list)
    for x0, y0, x1, y1, t in W:
        if (y0 + y1) / 2 > ent[0] + 3 and re.fullmatch(r"-?\d{1,3}", t): G[round((y0 + y1) / 2 / 2.5)].append(((x0 + x1) / 2, int(t)))
    for y, L in G.items():
        L.sort()
        if L[0][0] > col[0][0] - pas * .4: continue
        oat = L[0][1]
        if oat % 2 or not -80 <= oat <= 60: continue
        for x, v in L[1:]:
            c = min(col, key=lambda c: abs(c[0] - x))
            if abs(c[0] - x) < pas * .45 and 20 <= v <= 100: lignes[n][oat][c[1]] = v
    T[n] = dict(titre=titre, niveaux=sorted(set(T[n].get("niveaux", [])) | {c[1] for c in col}))
for n in sorted(T):
    k = sum(len(v) for v in lignes[n].values()); print(n, T[n]["titre"], "pages", pages[n], "niveaux", T[n]["niveaux"][0], "a", T[n]["niveaux"][-1], len(lignes[n]), "temperatures", k, "valeurs", min([x for v in lignes[n].values() for x in v.values()] or [0]))
json.dump({str(n): dict(T[n], pages=pages[n], valeurs={str(o): {str(f): v for f, v in sorted(d.items())} for o, d in sorted(lignes[n].items())}) for n in T}, open(R + "systemes/faits/couple_max.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
