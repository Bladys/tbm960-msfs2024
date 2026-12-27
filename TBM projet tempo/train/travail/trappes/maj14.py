# -*- coding: utf-8 -*-
"""Plateau de la trappe gauche : il descend en pente douce de la crete du nez jusqu'au creux du phare (la photo 3l95vt ne le montre pas derriere la crete, et l'image kf8zad montre un plan qui s'assombrit sans marche). Trappe droite : crete du nez un peu plus basse que le plateau. Crete plus vive."""
import io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:140]); s=s.replace(a,b)
ech("h = np.interp(-a, [76.55, 76.85], [.69, .63]) if c < 0 else np.interp(-a, [50.95, 51.30, 60.70, 61.70], [.64, .40, .40, .62])       # marche en travers du plateau : devant le phare a gauche, sur l'arriere a droite [V]",
    "h = np.interp(-a, [47.22, 51.0, 76.55, 76.85], [.62, .69, .69, .63]) if c < 0 else np.interp(-a, [47.22, 49.35, 51.30, 60.70, 61.70], [.64, .52, .40, .40, .62])       # a gauche, le plateau descend de la crete du nez jusqu'au creux du phare, puis remonte ; a droite, petite marche sur l'arriere [P] [V]")
ech("(b(2.03), .21, None, .936, 1), (b(2.17), .21, None, 1, 1)","(b(2.11), .21, None, .968, 1), (b(2.17), .21, None, 1, 1)")
ech("((-50.95, -51.30, -60.70, -61.70) if c > 0 else (-56.90,))","((-49.35, -51.30, -60.70, -61.70) if c > 0 else (-51.0, -57.0))")
ech("ile = lambda a: int(np.searchsorted([51.35, 61.75, 71.85, 80.75], -a))","ile = lambda a: int(np.searchsorted([51.35 if c > 0 else 57.05, 61.75, 71.85, 80.75], -a))")
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ecrit",len(s))
