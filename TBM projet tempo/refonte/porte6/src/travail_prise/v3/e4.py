exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v3/essai.py").read())
import sys
Y={a:CAM[a] for a in ("pilote","ouverte","ouverte_bas","cabine")}
for a,d in dict(av=(0,0,3),ar=(0,0,-3),ht=(0,2.5,0),bs=(0,-2.5,0),g=(2,0,0),dr=(-3,0,0)).items(): Y["p_"+a]=EYE+np.array(d)
base=dict(XC=390.,BAS=(-82.,-40.),HAUT_=(38.,150.),LARG=18.5,LONG=94.,B0=6.,INCL=math.radians(24),FACETTE=math.radians(118),L1=8.,L5=14.,T_BORD=-8.7,Z_BORD=20.)
for k in eval(sys.argv[1]):
    print("==",k)
    try:
        regle(**{**base,**k}); o=tableau(False,eyes=Y); c=PR.coupe(); X=np.linspace(PR.FONDU[0],PR.FONDU[3],60); print({a:b for a,b in o.items() if a not in ("w glace","part vue ouverte")}); print("vol,ep",PR.volume(PR.surface,X,np.linspace(0,4,241)),"coupe",[(round(float(a),1),round(float(b),1)) for a,b in c["C"][np.linspace(0,len(c["C"])-1,16).astype(int)]])
    except Exception as x: print("ECHEC",repr(x)[:300])
