# traces bleu et jaune de l'utilisateur (F-HAHF, photos/audit_p6) et bord noir reel -> (t, s) de la prise de main ; s = mm depuis l'arete du montant vers la glace
import sys; sys.argv=["x"]; src=open("refonte/retours_copie8/porte/releve.py",encoding="utf-8").read(); exec(src[:src.index("import peau as K")]); import pieces6_prise as PR, peau as K; IN=25.4
from concurrent.futures import ThreadPoolExecutor
m,l,x,n=PR._ordinaire(1); G=m.V.reshape(12,n+1,3)[:, :n]; ix=np.flatnonzero((x>200)&(x<620)); A=G[:,ix]; s=np.r_[np.zeros((1,len(ix))),np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=2),0)]*IN
w=np.load(D+"calefh_0.npy"); R=rot(w[:3]); o=w[3:6]; U=lambda X,Y:(370+.29014*X,580+.29014*Y); M=lambda X,Y:(370+.23333*X,580+.23333*Y)
al=np.linspace(0,1,9); B=np.array([[ (1-c)*((1-a)*A[j,i]+a*A[j,i+1])+c*((1-a)*A[j+1,i]+a*A[j+1,i+1]) for a in (0,) for c in (0,)] for j in range(11) for i in range(A.shape[1]-1)])
V=[];XS=[]
for a in al:
    for c in al: V.append((1-c)*((1-a)*A[:-1,:-1]+a*A[:-1,1:])+c*((1-a)*A[1:,:-1]+a*A[1:,1:])); XS.append(np.stack([np.broadcast_to((1-a)*x[ix[:-1]]+a*x[ix[1:]],V[-1].shape[:2]),(1-c)*((1-a)*s[:-1,:-1]+a*s[:-1,1:])+c*((1-a)*s[1:,:-1]+a*s[1:,1:])],-1))
V=np.concatenate([v.reshape(-1,3) for v in V]); XS=np.concatenate([v.reshape(-1,2) for v in XS]); C=(V-o)@R.T; q=np.stack([w[6]*C[:,0]/C[:,2]+w[7],w[6]*C[:,1]/C[:,2]+w[8]],1)
S={"rampe haut":[U(*p) for p in [(205,170),(240,170),(300,188),(390,215),(442,235)]],"rampe bas":[U(*p) for p in [(270,340),(330,325),(382,310)]],"noir gauche":[M(*p) for p in [(218,350),(235,450),(262,600),(290,745)]],"noir droite":[M(*p) for p in [(290,370),(320,450),(340,560),(355,640),(358,770)]],"noir bouts":[M(*p) for p in [(250,340),(325,765)]],"levre":[U(*p) for p in [(282,345),(300,450),(316,560),(325,690)]],"pan":[U(*p) for p in [(395,460),(437,665)]],"marche":[M(*p) for p in [(385,858),(480,840),(600,820)]],"pli montant":[U(*p) for p in [(457,215),(470,480),(500,660)]],"joint":[M(*p) for p in [(95,60),(200,600),(290,1000)]]}
def u(p): d=((q-np.array(p))**2).sum(1); k=d.argmin(); return "t %.0f s %.1f (%.1f px)"%((441-XS[k,0]),XS[k,1],d[k]**.5)
print("largeur",s[-1][::max(1,len(ix)//8)].round(0),(441-x[ix][::max(1,len(ix)//8)]).round(0))
for k,L in S.items(): print(k,":"," | ".join(u(p) for p in L))
