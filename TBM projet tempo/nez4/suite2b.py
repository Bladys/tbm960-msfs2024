"""Raccords entre les lots reunis, 2e partie (nez3/reuni/src) : axe de l'helice incline, ligne basse du capot, boitier d'allumage devant la cloison, petites retouches. Une seule fois."""
import io, ast, sys
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/reuni/src/"
class F:
    def __init__(s,n): s.f=D+n; s.t=io.open(s.f,encoding="utf-8").read().replace("\r\n","\n"); s.k=0; s.n=n
    def r(s,a,b,k=1):
        c=s.t.count(a); assert c==k,(s.n,c,a[:140]); s.t=s.t.replace(a,b); s.k+=1; return s
    def w(s):
        if s.n.endswith(".py"): ast.parse(s.t)
        io.open(s.f,"w",encoding="utf-8",newline="\n").write(s.t); print(s.n,s.k)
R=[]
# ---- boitier d'allumage : contre la face avant de la cloison, cote droit ; le calculateur passe dans le coffre avant (fuselage)
f=F("pieces_moteur.py"); i=f.t.index("def boitier_allumage():"); j=f.t.index("\n\n\n",i)
f.t=f.t[:i]+'''BOITIER_A = (-14.2, -5.75)            # [E] place du boitier d'allumage sur la face avant de la cloison, cote droit, entre le puits du train et le condenseur


def boitier_allumage():
    """Boitier d'allumage haute energie sur quatre plots, contre la face avant de la cloison pare-feu : deux sorties vers les allumeurs, une prise d'alimentation."""
    x, y = BOITIER_A; M = repere(pe(x, y, 71.19), (0, 0, 1), (1, 0, 0)); p = bloc(rect(7.0, 3.1, .30), .34, .46, .02, "alu_brut").T(M) + bloc(rect(5.6, 3.3, .18), .46, 3.45, .10, "noir_satin").T(M) + bloc(rect(5.75, 3.45, .20), 2.72, 2.84, .02, "noir_satin").T(M)
    p = p + aux(revolution([(0, .34), (.02, .36), (.30, .36), (.34, .33)], 14, "gaine_noire") + ecrou(.19, .12).T(tra(0, 0, .46)), [(a * 3.16, b * 1.12) for a in (-1, 1) for b in (-1, 1)], 0).T(M) + aux(chc(.12), [(a * 2.5, b * 1.38) for a in (-1, 1) for b in (-1, 1)], 3.45).T(M)
    for dy in (.78, -.78):
        p = p + (six_pans(.75, .40, fin="inox") + revolution([(.40, .28), (1.2, .28), (1.2, 0)], 14, "inox") + revolution([(1.15, .24), (1.9, .2), (1.9, 0)], 12, "gaine_noire")).T(repere(pe(x + 2.80, y + dy, 69.2), (1, 0, 0)))
    return p + connecteur(.42, 1.05, "nickel", "gaine_noire", 16, .6).T(repere(pe(x - 1.5, y - 1.65, 69.2), (0, -1, 0)))'''+f.t[j:]; f.k+=1
g="P(224.6, 12.15, 60.0), P(224.2, 12.16, 66.0), P(224.2, 12.15, 71.5)], .17, (.4595, .63, .7813))"
f.r(g,"P(224.6, 12.15, 60.0), pe(-8.55, -8.2, 63.6), pe(-8.45, -7.4, 66.4), pe(-8.6, -6.75, 68.2), pe(-9.1, -6.53, 69.05), pe(-9.75, -6.53, 69.2)], .17, @R@)")
f.r("P(-43, 12.1, 53.4), P(-41.5, 12.3, 60.0), P(-39.2, 12.65, 66.0), P(-38.7, 12.8, 71.5)], .175, (.509, .6694, .8174))","P(-43, 12.1, 53.4), P(-41.5, 12.3, 60.0), pe(8.75, -7.7, 63.2), pe(6.9, -7.05, 65.7), pe(3.2, -6.8, 66.8), pe(-2.0, -6.7, 66.9), pe(-6.2, -5.9, 67.4), pe(-8.2, -5.15, 68.5), pe(-9.1, -4.97, 69.1), pe(-9.75, -4.97, 69.2)], .175, @L@)")
f.r("    # cables des capteurs avant\n","    # alimentation du boitier d'allumage : de sa prise au passage de la cloison\n    fil([pe(-15.7, -8.75, 69.2), pe(-15.45, -9.35, 69.1), pe(-14.2, -9.55, 68.9), pe(-11.4, -9.15, 68.95), pe(-9.5, -8.65, 69.6), pe(-8.75, -8.45, 70.7), pe(-8.7, -8.45, 71.7)], .13, (.45,), fin=\"gaine_noire\")\n    # cables des capteurs avant\n"); T=f.t
# longueurs avant et apres, pour garder les colliers a leur place
import types; from unittest.mock import MagicMock
for m in ("bpy","bmesh","mathutils","mathutils.bvhtree","mathutils.kdtree","mathutils.geometry"): sys.modules[m]=MagicMock()
sys.path.insert(0,D); sys.dont_write_bytecode=True
from formes import *; import cotes_moteur as K; P=lambda th,R,e: pol(R,th,e)
def L(pts): return longueur(allege(souple(pts,.40),5.5))[-1]
import re
def liste(txt,debut):
    i=txt.index(debut); j=txt.index("], .17",i); return eval(txt[i:j]+"]")
V0=io.open(D+"pieces_moteur.py",encoding="utf-8").read(); d1="[P(219, 11.0, 28.75)"; d2="[P(-14, 10.6, 28.05)"
for cle,d,fr in (("@R@",d1,(.4595,.63,.7813)),("@L@",d2,(.509,.6694,.8174))):
    a,b=L(liste(V0,d)),L(liste(T,d)); n=tuple(round(x*a/b,4) for x in fr); print("cable",cle,"%.2f -> %.2f"%(a,b),n); T=T.replace(cle,repr(n))
f.t=T; assert "@R@" not in T and "@L@" not in T; f.w()
f=F("pieces_alentour.py"); f.r("PASSAGES_HARNAIS = ((8.55, -8.45), (10.0, -8.0), (-8.7, -8.45))","PASSAGES_HARNAIS = ((8.55, -8.45), (-8.7, -8.45))")
a=f.t.index("    for c in (-1, 1):\n        g = [(-.42, .40)"); b=f.t.index("def degivrage_levre():"); 
f.t=f.t[:a]+'''    for c, xp, yp, xs, ys in ((-1, -8.25, -14.85, -6.65, -16.0), (1, 7.45, -15.55, 5.10, -16.75)):                             # pattes et sondes : places relevees sur trois photos (0,4 in pres) [P]
        g = [(-.42, .40), (.42, .40), (.42, -.10), (.26, -.52), (0, -.68), (-.26, -.52), (-.42, -.10)]; M = X(xp, yp, 14.4); p = p + bloc(adouci(g, .12), -.04, .04, .015, f).T(M) + aux(bombee(.10, "visserie"), [(-.18, .12), (.18, .12), (0, -.28)], .04).T(M)
        l = 8.75 - abs(xs); p = p + tige(0, l - .30, .11, 10, "anodise_noir").T(repere(ps(c * 8.75, ys, 15.2), (-c, 0, 0))) + revolution([(0, .15), (0, .20), (.34, .20), (.42, .14), (.42, .07), (.2, .06)], 14, "cable_blanc").T(repere(ps(xs + c * .30, ys, 15.2), (-c, 0, 0)))      # embout blanc creme
        for s, y in ((11.6, -16.62), (12.6, -16.72), (14.2, -16.95), (16.4, -17.1)):
            p = p + rivet(.13, "visserie").T(repere(ps(c * float(np.interp(s, [10.3, 13, 16, 23], [9.10, 8.90, 8.60, 8.0])), y, s), (-c, 0, 0)))
    a, b = np.array(ps(-8.2, -14.98, 14.4)), np.array(ps(7.4, -15.68, 14.4)); return p + tige(0, float(np.linalg.norm(b - a)), .045, 6, "visserie").T(repere(a, b - a))


'''+f.t[b:]; f.k+=1; f.w()
f=F("construire_moteur.py"); i=f.t.index('pose(P.calculateur()'); j=f.t.index("\n",f.t.index('pose(P.boitier_allumage()',i))
f.t=f.t[:i]+'pose(P.boitier_allumage(), "BOITIER_ALLUMAGE", M, "Boîtier d\'allumage, sur la cloison pare-feu", "[P] position [E]", z(100))'+f.t[j:]; f.k+=1; f.w()
f=F("decors.py"); i=f.t.index('    dict(nom="plaque_eec"'); j=f.t.index("\n",i)+1; f.t=f.t[:i]+f.t[j:]; f.k+=1
i=f.t.index('    dict(nom="placard_allumage"'); j=f.t.index("\n",i); f.t=f.t[:i]+'    dict(nom="placard_allumage", sur="BOITIER_ALLUMAGE", o=e_(-14.2, -5.75, 67.74), n=(0, 0, 1), x=(1, 0, 0), l=2.6, h=1.6, rug=.40, met=.0),'+f.t[j:]; f.k+=1; f.w()
