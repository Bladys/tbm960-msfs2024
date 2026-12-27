# -*- coding: utf-8 -*-
"""Dans le repere de l'ajustement commun (decalages et angles propres a chaque porte) : (b, d) des points lus sur 3l95vt, pour le pied, le bord libre, l'arete et les coins."""
import io, contextlib, json
with contextlib.redirect_stdout(io.StringIO()): from m_tout import *
from scipy.optimize import least_squares
q=np.array(json.load(open("m_tout.json"))); x,y,P=modele(q,{}); r=residu(q,(3.,4.,.10),1.,{},True)
print("residus rms px :"," ; ".join("%s %.1f"%(k,np.sqrt(np.sum(np.asarray(v)**2))) for k,v in r.items()))
xh=lambda b:float(K.x_charniere(-45.05-b))
def inv(c,p,v): s=least_squares(lambda z:P(c,xh(z[0])-z[1],v,z[0])[0]-np.array(p),[3,.9],diff_step=1e-4); return s.x
def invd(c,p,b): s=least_squares(lambda z:P(c,xh(b)-z[0],z[1],b)[0]-np.array(p),[1.,.2],diff_step=1e-4); return s.x
for n,D_ in (("G",L),("D",R_)):
    c=1 if n=="G" else -1; print(n,"angle %.1f"%x[7 if c>0 else 8])
    for k,v in (("libre",.085),("pied",y["vf"]),("arete",y["vp"]),("crete",y["vp"]),("pieda",y["vf"])):
        print("  ",k,"v %.2f"%v," ".join("(%.0f,%.0f)->b %.2f d %.2f"%(*p,*inv(c,p,v)) for p in D_[k]))
    print("   coin",CO[c],np.round(inv(c,CO[c],y["vp"]),2))
Z=lambda P_,x0,y0,k:[(x0+a/k,y0+b/k) for a,b in P_]
pied=Z([(60,60),(135,190),(215,330),(290,415),(400,560),(500,700),(640,900),(790,1110),(950,1330)],150,620,5); libre=Z([(0,250),(250,560),(500,890),(700,1160),(870,1390)],150,620,5)
print("nouvelles lectures, D : pied"," ".join("b %.2f d %.2f"%tuple(inv(-1,p,y["vf"])) for p in pied)," | libre v .085"," ".join("b %.2f d %.2f"%tuple(inv(-1,p,.085)) for p in libre)," | libre v 0"," ".join("b %.2f d %.2f"%tuple(inv(-1,p,0)) for p in libre))
jaune=[(918,606),(918,618),(910,640),(902,676),(880,760)]
print("nouvelles lectures, G : pied"," ".join("b %.2f d %.2f"%tuple(inv(1,p,y["vf"])) for p in jaune))
print("coins crete, lectures du jour : G",np.round(inv(1,(879.4,581),y["vp"]),2)," D",np.round(inv(-1,(194,590),y["vp"]),2)," pied D",np.round(inv(-1,(162,632),y["vf"]),2)," pied G",np.round(inv(1,(924,610),y["vf"]),2))
