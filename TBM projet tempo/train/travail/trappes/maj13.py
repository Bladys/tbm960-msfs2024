# -*- coding: utf-8 -*-
"""La ferrure, le relief sous elle et le levier droit suivent les cotes communes (hauteur et ecart de l'accroche, abscisse du levier), sans rien changer aux cotes actuelles."""
import io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:140]); s=s.replace(a,b)
ech("return f1, r1, float(h), float(h + (1.08 - h) * s)","return f1, r1, float(h), float(h + (max(h, K.BIELLE_PORTE[c][\"v\"] - .72) - h) * s)      # le relief sous la ferrure depend de la hauteur de l'accroche dans les cotes communes")
i=s.index("def ferrure(c):"); j=s.index("def bielle(c):"); s=s[:i]+'''def ferrure(c):
    """Base en U a quatre boulons noyes dans le mastic, deux bossages carres, axe acier avec tete, rondelle, ecrou et goupille [C]."""
    q = K.accroche(c); M = cadre(c, q[2], "DUV"); U, V = K.BIELLE_PORTE[c]["u"], K.BIELLE_PORTE[c]["v"]; s = np.linalg.solve(M, np.r_[q, 1.0])[:3] - (0, U, V); P = []; A = lambda p, T=np.eye(4): P.append(p.T(T)); z = profil_porte(c, q[2])[3] + .04           # axe de la chape en (0 ; U ; V) ; z : dessus de la base, posee sur le plateau
    A(bloc(adouci([(-1.02, U - .90), (-.345, U - .90), (-.345, U + .23), (.345, U + .23), (.345, U - .90), (1.02, U - .90), (1.02, U + .85), (-1.02, U + .85)], [.33, .33, 0, 0, .33, .33, .28, .28], 30), z - .12, z, c=.02, fin=BLANC))
    YZ = np.array([[0, 0, 1, 0], [1, 0, 0, U], [0, 1, 0, 0], [0, 0, 0, 1.0]]); pied = [(-.33, z - .015), (-.24, z + .05), (-.20, z + .19), (-.20, V + .17), (.20, V + .17), (.20, z + .19), (.24, z + .05), (.33, z - .015)]          # bossages sur leur pied evase
    for x0, x1, h, b in ((.36, .96, .03, .045), (-.96, -.36, .045, .03)): A(bloc(pied, x0, x1, c=h, bas=b, fin=BLANC), YZ)
    for x in (.68, -.68):
        for y in (U - .56, U + .52): A(mastic(.25, .05) + hexa(.36, .14, 0, "acier_phosphate") + revolution([(.11, 0), (.11, .10), (.17, .10), (.17, 0)], 6, "acier_phosphate"), tra(x, y, z))
    X = repere((0, U, V), (1, 0, 0), (0, 0, 1)); A(revolution([(-1.03, 0), (-1.03, .13), (-1.01, .17), (-.955, .17), (-.955, .135), (.99, .135), (.99, .10), (1.33, .10), (1.33, 0)], 12, "acier_nu") + revolution([(.95, 0), (.95, .215), (1.03, .215), (1.03, 0)], 12, "visserie") + hexa(.34, .16, 1.02, "acier_nu"), X)
    A(goupille((1.23, U - .22, V), (0, 1, 0), .44, "acier_nu"))
    return somme(P).T(ouvre(c) @ M @ tra(*s))


'''+s[j:]
ech("traversant(-1.05, 0, .50, \"train_blanc\", \"visserie\"), traversant(-1.37, 90, .50)","traversant(X_LEV + .50, 0, .50, \"train_blanc\", \"visserie\"), traversant(X_LEV + .18, 90, .50)")
ech("x0, x1, xw = X_LEV - .06, -.85, X_LEV + .06","x0, x1, xw = X_LEV - .06, X_LEV + .70, X_LEV + .06")
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ecrit",len(s))
