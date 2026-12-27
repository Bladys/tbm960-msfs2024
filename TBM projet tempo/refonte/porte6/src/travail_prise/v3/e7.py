exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v3/essai.py").read())
import sys
Y={a:CAM[a] for a in ("pilote","ouverte","ouverte_bas")}
for a,d in dict(av=(0,0,3),ht=(0,2.5,0),g=(2,0,0)).items(): Y["p_"+a]=EYE+np.array(d)
for k in eval(sys.argv[1]):
    k={**dict(LONG=90.,BAS=(-94.,-38.),HAUT_=(31.,143.)),**k}; print("==",k)
    try: regle(**k); o=tableau(False,eyes=Y); c=PR.coupe(); print({a:b for a,b in o.items() if a not in ("w glace","part vue ouverte")}); print("coupe",[(round(float(a),1),round(float(b),1)) for a,b in c["C"][np.linspace(0,len(c["C"])-1,16).astype(int)]])
    except Exception as x: print("ECHEC",repr(x)[:300])
