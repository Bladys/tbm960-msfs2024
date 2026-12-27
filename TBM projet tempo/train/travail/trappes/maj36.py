# -*- coding: utf-8 -*-
"""La crete avant est droite mais un peu de biais (b 1,97 cote charniere, 1,72 cote bord libre) au lieu d'un coin avance."""
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=open(F,encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r('''            if i in (3, 4) and k in (9, 10): ak += AVANCE[k - 9]; coin_[k - 9] = uk
''','''            if i in (3, 4) and 5 <= k <= 10: ak += biais(uk)
''')
r('''sommets, G, gl, coin_ = [], {}, {}, [0, 0]                # G[(file, colonne)]''','''sommets, G, gl = [], {}, {}                # G[(file, colonne)]''')
r('''    av_ = lambda x, y: x / sl * float(np.interp(y, [3.65] + coin_, [0, *AVANCE]))                       # la rampe suit la crete, qui avance pres du coin bas
    base''','''    base''')
r('''a2 - x * pente[1] + av_(x, y), v2''','''a2 - x * pente[1] + x / sl * biais(y), v2''')
r('''AVANCE = (.24, .28)                                                             # le coin bas de la crete avant avance vers le nez, sur les deux portes [P]
''','''biais = lambda u: .15 - .25 * (4.6 - u) / 2.9                                 # la crete avant est un peu de biais : a 1,97 du bord avant cote charniere, a 1,72 cote bord libre (moyenne des deux portes) [P]
''')
open(F,"w",encoding="utf-8",newline="\n").write(s); print(len(s))
