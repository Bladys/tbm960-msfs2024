import sys,numpy as np; sys.argv=["x"]; import maille as M
z=np.load("maille.npz"); V=z["G_V"];F=z["G_F"][z["G_noir"]];A=z["G_A"]; W=M.mur(1)
o=np.array([.44,.60,-3.14])/.0254; t=np.array([.525,.46,-2.99])/.0254; f=M.unit(t-o); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f); L=np.linalg.norm(t-o); ch=.12/.0254
def pr(p,k): q=p-o; w=q@f; return np.stack([400+s*(q@r)/w*k for s in (1,)]+[320-(q@u)/w*k],-1)
for nom,k in (("champ=hauteur",640*L/ch),("champ=largeur",800*L/ch)):
    P=pr(V[F].reshape(-1,3),k).reshape(-1,3,2); c=P.mean(1); d=np.abs(c-[188,333]).max(1); i=np.argsort(d)[:5]; print(nom,[(A[F[j]].mean(0).round(1).tolist(),P[j].round().tolist(),V[F[j]].round(2).tolist()) for j in i])
