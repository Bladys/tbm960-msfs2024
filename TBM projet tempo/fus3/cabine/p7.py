# -*- coding: utf-8 -*-
import sys
S_="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src/"
A=S_+"pieces_fus_cabine.py"
t=open(A,encoding="utf-8",newline="").read(); n0=len(t)
def r(a,b,k=1):
    global t
    c=t.count(a)
    if c!=k: print("ECHEC",c,repr(a[:110])); sys.exit(1)
    t=t.replace(a,b)
r("for a, b in ((1.2, 7.3), (7.55, 13.6)):","for a, b in ((1.2, 8.2), (8.45, 15.4)):")
r("for y in (17.1, 10.1, 3.1, -3.9): l = min(hw(y), 19.6); p +=","for y in (17.1, 10.1, 3.1, -3.9): l = hw(y); p +=")
r("[(-15.6, -238.0), (-13, -238.0), (-11, -238.2),","[(-15.6, -238.15), (-13, -238.15), (-11, -238.2),")
r('''        else: t = [ouverture(k, "vitre_droite")]
''','''        else: q = ouverture(k, "vitre_droite"); q[:, 0] -= _voisin("pieces_fus_vitrage", "HAUT_DROITE", 0.0) * np.clip((k.point(q)[:, 1] - 25.0) / 2.0, 0, 1); t = [q]          # bord haut releve, comme la collerette du voisin, de HAUT_DROITE le long de la paroi [M] F-HAHF, N330KT, N961PG
''')
open(A,"w",encoding="utf-8",newline="").write(t); print("ok",n0,len(t))
