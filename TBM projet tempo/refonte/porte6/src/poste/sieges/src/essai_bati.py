import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, sans_blender, construire as K, croise as X, essai_voisins as E
K.finitions(); N={n.nom:n for n in K.siege()}
def parts(n):
    L={}
    for l in n.lots:
        for c in sorted(set(x.split("#")[0] for x in l["il"])): L.setdefault(c,[]).append({**l,"f":[f for f,x in zip(l["f"],l["il"]) if x.split("#")[0]==c]})
    return {k:X.triangles(v) for k,v in L.items()}
A=parts(N["SIE_005_01_ASSISE"]); B=parts(N["SIE_005_01"])
for h in (-15,0,25):
    print("hauteur",h,sorted(((a,b,X.croise(TA+[0,h,0],TB)[0]) for a,TA in A.items() for b,TB in B.items()),key=lambda x:-x[2])[:9])
As=np.concatenate(list(A.values()))
for n in ("coque|DIV_004","coque|DIV_004_FIXE"):
    V=E.voisin(n,-1); print(n," ".join("%d:%d"%(av,X.croise(As+[0,0,av],V)[0]) for av in (-125,-60,-20,0,10,20,30,40,50,60,70)), "| ecarte de 9 mm:", " ".join("%d:%d"%(av,X.croise(As+[0,0,av],V+[9,0,0])[0]) for av in (20,40,60,70)))
