F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
# jours des bouts aussi hauts que ceux des noeuds (video 1820 : bas de tous les jours sur une meme ligne, 0,14 de haut sous les noeuds)
ech("(a1 + .12, .155, a1 + .19, 1, 0), (a1 + .03, .155, a1, 1, 0)","(a1 + .12, .30, a1 + .19, 1, 0), (a1 + .03, .30, a1, 1, 0)")
ech("(a2 - .03, .155, a2, 1, 0), (a2 - .12, .155, a2 - .19, 1, 0)","(a2 - .03, .30, a2, 1, 0), (a2 - .12, .30, a2 - .19, 1, 0)")
ech("# encoche de la charniere ; deux crans plus etroits laissent passer les bouts de l'axe [V]","# encoche de la charniere ; deux crans, aussi hauts que les jours entre les noeuds, laissent passer les bouts de l'axe [V]")
ech("        q = [(.40, .02), (.40, .14)] + cercle(0, 0, r, 10,","        q = [(.36, .02), (.36, .14)] + cercle(0, 0, r, 10,")
ech("extrusion([(.36, .005), (.79 - p, .005), (.955 - p, -.16), (.955 - p, .16 - l), (.79 - p, -l - .005), (.36, -l - .005)], .012, .15, fin=BLANC), lambda x, y, z: z < .14 and x > .37, NOIR)","extrusion([(.32, .005), (.79 - p, .005), (.955 - p, -.16), (.955 - p, .16 - l), (.79 - p, -l - .005), (.32, -l - .005)], .012, .15, fin=BLANC), lambda x, y, z: z < .14 and x > .33, NOIR)")
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
