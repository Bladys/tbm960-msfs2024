# oeil bas de la biellette de la trappe droite : place du modele, visee z1ljcq, et photos disponibles d'une camera calee
from v28 import *
print("cameras connues :",sorted(C_.keys())); print("vues :",sorted(V_.keys()))
M=K.etat(1,None,0,0)
for c,n in ((-1,"PORTE_D"),(1,"PORTE_G")):
    q=np.array(K.accroche(c),float); m=M[n]; w=m[:3,:3]@q+m[:3,3]; print(n,"axe de la chape, trappe ouverte",np.round(w,2),"ferme",np.round(q,2),"z1",[ (k,np.round(CAMS[k][0](w)[0])) for k in CAMS])
    if c<0:
        w0=w
        for du,dv in ((.5,0),(-.5,0),(0,.5),(0,-.5)):
            b=dict(K.BIELLE_PORTE[c]); b["u"]+=du; b["v"]+=dv; s=K.BIELLE_PORTE[c]; K.BIELLE_PORTE[c]=b; q=np.array(K.accroche(c),float); w=m[:3,:3]@q+m[:3,3]; K.BIELLE_PORTE[c]=s; print("   du %.1f dv %.1f"%(du,dv),np.round(w,2),[(k,np.round(CAMS[k][0](w)[0])) for k in ("j7","j9")])
for a in (-69.8,): print("visee (644,467) au plan a",a,[np.round(auplan(k,644,467,2,a),2) for k in ("j7","j9","z1p")])
