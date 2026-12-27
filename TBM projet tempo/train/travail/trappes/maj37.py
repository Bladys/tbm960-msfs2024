# -*- coding: utf-8 -*-
"""Coordonnees planes du nid d'abeilles prises avant le biais de la crete."""
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=open(F,encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r('''(_, a2, v2), (_, a3, v3) = sommets[G[(ia, 7)]], sommets[G[(ia + 1, 7)]]; sl''','''a2, a3 = L[ia][0], L[ia + 1][0]; v2, v3 = sommets[G[(ia, 7)]][2], sommets[G[(ia + 1, 7)]][2]; sl''')
r('''    C2 = np.array([((a2 - sommets[j][1]) / (a2 - a3) * sl, sommets[j][0]) for j in tour]); C2 = C2 if aire(C2) > 0 else C2[::-1]; tour = tour if aire([((a2 - sommets[j][1]), sommets[j][0]) for j in tour]) > 0 else tour[::-1]; E2''','''    C2 = np.array([(sl * (n > 7), sommets[j][0]) for n, j in enumerate(tour)]); tour, C2 = (tour, C2) if aire(C2) > 0 else (tour[::-1], C2[::-1]); E2''')
open(F,"w",encoding="utf-8",newline="\n").write(s); print(len(s))
