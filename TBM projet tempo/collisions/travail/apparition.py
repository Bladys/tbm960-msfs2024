# point d'apparition degage : distance au sol entre un point et tout volume situe entre 5 cm et 2 m au-dessus du sol, tout ouvert et groupe de parc arrive
import sys
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/collisions"]
import numpy as np, controle as c, dessin, volumes as v
(P,N,L),(K,M,LK)=dessin.assemble(c.MOD("ouvert"),c.ETATS["ouvert"]); S=[]
for T in (K,):
    V=T.reshape(-1,3); F=np.arange(len(V)).reshape(-1,3); V,F=v.affine(V,F,3.); S.append(V)
S=np.concatenate(S); sol=lambda a:-54.0+(a+46.3)*(-.005345); h=S[:,1]-sol(S[:,2]); k=(h>2)&(h<79); B=S[k][:,[0,2]]; print("points", len(S), "dans la bande", len(B))
g=[n for x,n in LK if x=="TBM960_GROUPE_PARC"]; q=np.isin(M,[i for i,x in enumerate(LK) if x[0]=="TBM960_GROUPE_PARC"]); print("groupe de parc arrive :", K[q].reshape(-1,3).min(0).round(0), K[q].reshape(-1,3).max(0).round(0))
def libre(x,a): return np.sqrt(((B-[x,a])**2).sum(1).min())*2.54
for x,a,t in ((95,-245,"derriere l'aile gauche, pres de la porte cabine"),(110,-235,""),(100,-250,""),(110,-255,""),(120,-250,""),(95,-70,"devant l'aile gauche"),(85,-65,""),(90,-60,""),(0,95,"2 m devant le cone"),(0,0,"reference de l'helice"),(0,-43.3,"reference de l'avion (a = -43,3)"),(-95,-245,"derriere l'aile droite"),(0,-190,"centre")):
    print("x %5.0f a %5.0f : %4.0f cm du volume le plus proche ; %+.1f ft a droite, %+.1f ft vers l'avant de la reference   %s"%(x,a,libre(x,a),-x*.0254/.3048,(a*.0254-1.10)/.3048,t))
X=np.arange(-300,301,5.); A=np.arange(-460,141,5.); G=np.array([[libre(x,a) for x in X] for a in A]); np.save("H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail/libre.npy",G)
i=np.argwhere((G>130)); near=[(np.hypot(X[j]-45,A[k]+210),X[j],A[k],G[k,j]) for k,j in i if X[j]>20]; print("plus proches de l'escalier avec 1,3 m libre :",[tuple(round(float(z)) for z in w) for w in sorted(near)[:6]])
