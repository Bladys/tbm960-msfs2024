import sansbl, sys, numpy as np
import pieces_fus_porte_pilote as M
R=M.trous_()
def test(nom,l,h,p,T,f):
    for z in (-.1,-.3,-.5,-.7,-.85,-p+.03):
        g=[]
        for x in np.linspace(-l/2+.04,l/2-.04,9):
            for y in (-h/2+.04,0,h/2-.04): g.append((T@[x,y,z,1])[:3])
        v=f(np.array(g),1); print(nom,"z %.2f"%z,"f max %.2f"%v.max(), "a x=",[round(float(q),2) for q in v.reshape(9,3).max(1)])
for n in ("PP_PENE_HAUT","PP_PENE_AV","PP_PENE_AR","PP_PENE_BAS"):
    q=M.FENTES[n][0]; test(n,q[0],q[1],q[2],R[n],M.f_bas if n=="PP_PENE_BAS" else M.f_haut)
l,h,p=M.FENTE_TIGE; test("tige",l,h,p,R["tige"],M.f_bas)
