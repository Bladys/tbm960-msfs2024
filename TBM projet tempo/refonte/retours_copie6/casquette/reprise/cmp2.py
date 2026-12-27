import sys,numpy as np; sys.argv=["x"]; import maille as M, forme as Fo
m=np.load("reprise/mod_porte_pilote.npz"); f=np.load("reprise/fus1.npz")
for c,k in ((-1,"PP6_MONTANT_D"),(1,"PP6_MONTANT_G")):
    W=M.mur(c); T=m[k].astype(float)*[c,1,1]; print(k,"lignes y, valeurs = x neuf - x ancien en mm")
    A=np.arange(-120.5,-111.9,.5); print("a    "," ".join("%5.1f"%a for a in A))
    for y in np.arange(11,19.6,.5):
        o=[]
        for a in A:
            p=np.array([18.,y,a]); u=Fo.rayon(W,p,np.array([1.,0,0])); v=Fo.rayon(T,p,np.array([1.,0,0])); o.append("  .  " if u is None and v is None else " neuf" if u is None else " anc " if v is None else "%5.1f"%((v-u)*25.4))
        print("%4.1f "%y," ".join(o))
