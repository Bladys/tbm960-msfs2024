import sys,numpy as np; sys.argv=["x"]; import maille as M
z=np.load("maille.npz"); c=1; k="G"; W=M.mur(c); A,V,F,no,n=(z[k+"_"+q] for q in("A","V","F","noir","n")); v=np.unique(F[no]); v=v[np.argsort(A[v,0],kind="stable")]; nk=len(v)//3
v=np.sort(np.unique(F[no])); nk=len(v)//3; E,f,m=v[:nk],v[nk:2*nk],v[2*nk:]
D=[M.signee(V[q],W) for q in(E,f,m)]
for i in range(0,nk,2): print("t%.1f"%A[E[i],0],V[E[i]].round(2),"d bord %.1f fond %.1f mur %.1f"%tuple(d[0][i] for d in D),"g",D[0][1][i].round(2),"n",n[E[i]].round(2))
