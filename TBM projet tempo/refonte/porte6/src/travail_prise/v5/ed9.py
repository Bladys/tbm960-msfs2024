import os
f="src/pieces6_prise.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:70]); s=s.replace(a,b)
r("VERSION 4 (26/12, 16 h) : coussin fondu, 17,6 mm de saillie au plus,","VERSION 5 (26/12, 17 h) : coussin fondu, 16,4 mm de saillie au plus,")
r("_v2.py, _v3.py.","_v2.py, _v3.py, _v4.py.")
i=s.index("Forme : S(x, v)"); j=s.index("Coupe type, du siege"); s=s[:i]+"Forme : S(x, v) = ebrasement ordinaire + D(x, s), ecart en mm (_ecart). Au droit du creux, D est la coupe type (coupe()) ; bout haut, silhouette e(x) (_forme) ; bout bas, plaque souple (NAPPE, _plaque).\n"+s[j:]
i=s.index("Aux deux bouts, la coupe passe"); j=s.index("Le creux reste cache"); s=s[:i]+"""Bout haut : la coupe passe peu a peu a une coupe lissee (LISSE, FOND). Bout bas : l'oeil du pilote ne voit l'ebrasement qu'a 17-21 degres d'incidence, une pente plus raide que cela le long de x passe derriere son propre contour et dessine un nez (defaut de la version 4) ; d'ou la descente longue (NAPPE) et le dos un peu bombe pres de la glace (CHARGE), qui ramene ce contour sur le bord de la glace. La longueur vraie se lit avec mesures().
"""+s[j:]
r("BAS, HAUT_, LISSE ou FOND : bl travail_prise/v4/vis.py \"[dict(L5=20.)]\".","T_BORD, NAPPE, CHARGE, HAUT_, LISSE ou FOND : $PY travail_prise/v5/run.py travail_prise/v5/vu.py \"[dict(L5=20.)]\" (creux vu ; essaie src/ de v5, ou celui de V5SRC) et v5/oeil.py <image> \"dict(...)\".")
open(f+".neuf","w",encoding="utf-8",newline="\n").write(s); os.replace(f+".neuf",f)
