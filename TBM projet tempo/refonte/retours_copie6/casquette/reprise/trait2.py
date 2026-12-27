import sys,numpy as np; sys.argv=["x"]; import maille as M
z=np.load("maille.npz"); V=z["G_V"];F=z["G_F"];no=z["G_noir"];A=z["G_A"]; W=M.mur(1)
v=np.unique(F[no]); d=M.signee(V[v],W)[0]; nk=len(v)//3
for r,nom in enumerate(("bord","fond","mur")):
    i=v[r*nk:(r+1)*nk]; print(nom,[(round(float(A[a,0]),1),round(float(x),1)) for a,x in zip(i,d[r*nk:(r+1)*nk])][:22])
i=v[2*nk:][:22]; print(V[i].round(2).tolist())
