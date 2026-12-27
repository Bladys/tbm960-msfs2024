# -*- coding: utf-8 -*-
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_caisse.py"; t=open(F,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:100]); t=t.replace(a,b)
# poche des lames : parois et fond noirs
r("def solide(bm, fin, b=.06, sg=1, seuil=9.0):","def solide(bm, fin, b=.06, sg=1, seuil=9.0, poche=None):")
r("UV à plat, une île par direction de face. sg = -1 : le même solide du côté droit.\"\"\"","UV à plat, une île par direction de face. sg = -1 : le même solide du côté droit. poche = (s0, s1, demi-largeur, z) : les faces situées dans cette poche, sous z, sont noires.\"\"\"")
r("    V = np.array([v.co[:] for v in bm.verts]); F, N, UV = [], [], []\n","    V = np.array([v.co[:] for v in bm.verts]); F, N, UV, Mt = [], [], [], []\n")
r("        F.append(tuple(i)); UV += a; N += q\n    S = np.array([sg, 1.0, 1.0]); bm.free(); return T._objet(\"x\", V * S, F, np.array(N) * S, np.array(UV), [fin] * len(F))",'''        c = V[i].mean(0) / m; F.append(tuple(i)); UV += a; N += q; Mt.append(FOND if poche and poche[0] - 1 < -c[2] < poche[1] + 1 and abs(c[0]) < poche[2] + 1 and c[1] < poche[3] - 2 else fin)
    S = np.array([sg, 1.0, 1.0]); bm.free(); return T._objet("x", V * S, F, np.array(N) * S, np.array(UV), Mt)''')
r("pl_), LS, LO, zc1, LF), BLANC, .06)","pl_), LS, LO, zc1, LF), BLANC, .06, poche=(*LS, LO, zc1))")
r("    la += [solide(bloc((LS[0] + .5, LS[1] - .5), (zc1 - LF - 1, zc1 - LF + .7), (-LO + .5, LO - .5)), FOND, 0), dalle(CC,","    la += [dalle(CC,")
# coin arriere : le bas rejoint le biseau blanc
r("[(D - .51, Z_SOUS - 3), (D - 11, Z_SOUS + 21), (D - 11, Z_CAR + 6),","[(D - .75, Z_SOUS - 3), (D - 8, Z_SOUS + 21), (D - 8, Z_CAR + 6),"); r("(Z_AR1 + 21, 11), (Z(1534), 11)","(Z_AR1 + 21, 8), (Z(1534), 8)")
r("        P = [plan3((0, zr, l1), (900, zr, l1), (0, z1, lt), I), plan3((s0, z1, 0), (s0 + 23, z0, 0), (s0, z1, 50), I),","        P = [plan3((0, zr, l1), (900, zr, l1), (0, z1, lt), I), plan3((0, zr, l1), (900, zr, l1), (0, z0, l1 - 5.5), I), plan3((s0, z1, 0), (s0 + 23, z0, 0), (s0, z1, 50), I),")
open(F,"w",encoding="utf-8",newline="\n").write(t); print("ok")
