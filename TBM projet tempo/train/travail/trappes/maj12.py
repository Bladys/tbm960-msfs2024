# -*- coding: utf-8 -*-
import io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:140]); s=s.replace(a,b)
# texture des volumes a sections : perimetre propre a chaque section
ech("per = np.r_[0, np.cumsum(np.linalg.norm(np.roll(Q[m // 2], -1, 0) - Q[m // 2], axis=1))]","per = np.hstack([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.roll(Q, -1, 1) - Q, axis=2), axis=1)])")
ech("a, b = per[j] + dec + 60 * bloc_, per[j + 1] + dec + 60 * bloc_\n","d_ = dec + 60 * bloc_\n")
ech("UV.append([(a, lg[i] - deb), (b, lg[i] - deb), (b, lg[i + 1] - deb), (a, lg[i + 1] - deb)])","UV.append([(d_ + per[i][j], lg[i] - deb), (d_ + per[i][j + 1], lg[i] - deb), (d_ + per[i + 1][j + 1], lg[i + 1] - deb), (d_ + per[i + 1][j], lg[i + 1] - deb)])")
# ferrure : aretes interieures des bossages et bouts de la languette plus abattus, la bielle y bascule de 28 degres
ech("for x0, x1 in ((.36, .96), (-.96, -.36)): A(bloc(pied, x0, x1, c=.03, bas=.03, fin=BLANC), YZ)","for x0, x1, h, b in ((.36, .96, .03, .08), (-.96, -.36, .08, .03)): A(bloc(pied, x0, x1, c=h, bas=b, fin=BLANC), YZ)")
ech("A(bloc(rect(.46, .42, .05, .04, 0, 90), -.30, .30, c=.02, fin=BLANC, bas=.02)","A(bloc(rect(.44, .40, .05, .04, 0, 90), -.30, .30, c=.05, fin=BLANC, bas=.05)")
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ecrit",len(s))
