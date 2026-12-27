import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, sans_blender, construire as K, croise as X, essai_voisins as E, pose_masque as PM
K.finitions(); L={}
for n in K.masques()+K.casque():
    for l in n.lots:
        for c in sorted(set(x.split("#")[0] for x in l["il"])): L.setdefault((n.nom,c),[]).append({**l,"f":[f for f,x in zip(l["f"],l["il"]) if x.split("#")[0]==c]})
T={k:X.triangles(v) for k,v in L.items()}
for cote,z in ((1,"coque|COQ_PAROI_G"),(-1,"coque|COQ_PAROI_D")):
    for zz in (z,"coque|COQ_PLAFOND","coque|COQ_ARRIERE_PROVISOIRE")+(("coque|POR_013",) if cote>0 else ()):
        V=E.voisin(zz,cote)
        for k,t in T.items():
            if k[0]=="SIE_CASQUE" and cote>0: continue
            n,p=X.croise(t,V)
            if n:
                h=p/25.4+np.array([12.3,0,-140]); print("%-28s %-20s %-18s %4d  H x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f"%(zz,k[0],k[1],n,*[f(h[:,i]) for i in range(3) for f in (np.min,np.max)]))
