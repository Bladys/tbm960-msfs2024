import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src"); sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle")
import numpy as np, repere as R, sans_blender, construire as K, croise as X
D=np.load("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/voisins_mailles.npz")
noms=sorted(set(k.rsplit("|",1)[0] for k in D.files))
def voisin(n,cote):
    v=np.asarray(R.blender_vers_h(D[n+"|v"].astype(float))); v=(v*[cote,1,1]-[12.3,0,-140])*25.4; return v[D[n+"|t"]]
if __name__=="__main__":
    K.finitions(); N={n.nom:n for n in K.siege()}; print(list(N))
    T={k:X.triangles(n.lots) for k,n in N.items()}; A=T["SIE_005_01_ASSISE"]; print("assise contre bati", {k:X.croise(A+[0,h,0],T[k])[0] for k in ("SIE_005_01","SIE_002_01","SIE_003_01","SIE_004_01","SIE_001_01") for h in (0,)})
    for n,c in (("coque|DIV_004",-1),("coque|DIV_004_FIXE",-1),("console|CONSOLE_CAISSE",1),("console|CONSOLE_CAISSE",-1)):
        V=voisin(n,c); print(n,c,"etendue S",V.min((0,1)).round(0),V.max((0,1)).round(0))
        for av in ((0,) if "DIV" in n else (60,65,70,75)):
            print("   avance %3d :"%av," ".join("%+d:%d"%(h,X.croise(A+[0,h,av],V)[0]) for h in (-15,-12,-10,-8,-6,-4,-2,0,5)))
