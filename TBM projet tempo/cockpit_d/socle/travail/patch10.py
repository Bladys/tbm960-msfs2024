B = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/"
def change(f, L):
    s = open(B + f, encoding="utf-8").read()
    for a, b in L:
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    import ast, os; ast.parse(s); open(B + f + ".neuf", "w", encoding="utf-8", newline="\n").write(s); os.replace(B + f + ".neuf", B + f); print(f, "ok")
change("jeu.py", [('''def grille(p): return np.round(np.asarray(p, float) * 4096) / 4096''', '''def grille(p): return np.round(np.asarray(p, float) * 32768) / 32768      # 0,03 mm : exact en simple precision, l'axe reste au centre des boutons'''),
('''        if ch in k: cible =''', '''        if ch == "rotation" and "rotation" not in k and m.get("pivot"): a = np.asarray(m["axe"], float); a = a / np.linalg.norm(a); e = X[n].pivot - np.asarray(m["pivot"], float) * PO; X[n].pivot = grille(X[n].pivot - (e - a * (e @ a)))      # l'origine du noeud vient sur l'axe
        if ch in k: cible ='''),
('''c = Noeud(cible, X[n].pivot, X[n].parent)''', '''c = Noeud(cible, np.asarray(m["pivot"], float) * PO if m.get("pivot") else X[n].pivot, X[n].parent)'''),
('''G = np.zeros((na, nt, 3)); 
    for i, a in enumerate(A):
        for k, h in enumerate(H): G[i, k] = np.asarray(SF.point(h, a, d), float).reshape(-1)[:3]
    V = G.reshape(-1, 3) * PO''', '''aa, hh = np.meshgrid(A, H, indexing="ij"); V = np.asarray(SF.point(hh.ravel(), aa.ravel(), d), float).reshape(-1, 3) * PO'''),
('''def reduite(nom, n=512):''', '''@functools.lru_cache(maxsize=None)
def reduite(nom, n=512):'''),
('''import json, math, os, shutil, sys, time
''', '''import functools, json, math, os, shutil, sys, time
'''),
('''repos=round(100 * (0 - lo) / (hi - lo), 3)''', '''repos=round(100 * (0 - lo) / (hi - lo), 3) + 0.0'''), ('''{q: round(100 * (v - lo) / (hi - lo), 3) for q, v in vals.items()}''', '''{q: round(100 * (v - lo) / (hi - lo), 3) + 0.0 for q, v in vals.items()}''')])
