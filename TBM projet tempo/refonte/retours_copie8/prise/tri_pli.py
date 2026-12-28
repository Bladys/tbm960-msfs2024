# ou se plie la plaque ? chaque photo donne, pour une hauteur h au-dessus de l'ebrasement, la distance d au pli du montant ; le croisement donne (d, h)
import sys, numpy as np; sys.path[:0]=["refonte/porte6/src","refonte/avion/src/fuselage"]
import pieces6_prise as PR; from scipy.optimize import fsolve; from scipy.interpolate import RegularGridInterpolator as RG
D="refonte/retours_copie8/porte/"; S=PR.Creux(1); wf=np.load(D+"calefh_0.npy"); w1=np.load(D+"cale3_0.npy")
def rot(r): t=np.linalg.norm(r)+1e-12; k=r/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*X+(1-np.cos(t))*X@X
def pr(w,X): c=(X-w[3:6])@rot(w[:3]).T; return np.stack([w[6]*c[:,0]/c[:,2]+w[7],w[6]*c[:,1]/c[:,2]+w[8]],1)
tg=np.linspace(-30,150,37); dg=np.linspace(0,75,31); A=np.array([S.nu(tg,np.full(len(tg),x))[0] for x in dg]); B=np.array([S.nu(tg,np.full(len(tg),x))[1] for x in dg]); fa,fb=RG((dg,tg),A,bounds_error=False,fill_value=None),RG((dg,tg),B,bounds_error=False,fill_value=None)
def X(t,d,h): return fa([[d,t]])+fb([[d,t]])*h/25.4
def cherche(w,q,h,g=(60,25)): r=fsolve(lambda v:(pr(w,X(v[0],v[1],h))-q)[0],g); return r
# angle entre la face cabine du montant et l'ebrasement
import peau as K
for t in (20.,60.,100.): p,n,u,l=S.nu(np.array([t]),np.array([20.])); nf=K.normale(S.c.a(l))[0]; m=K.point(S.c.a(l)+S.c.normale(l)*0.4)[0]; o=K.point(S.c.a(l))[0]; e=(p[0]-o)/np.linalg.norm(p[0]-o); v=(o-m); v=v if v@e>0 else m-o; v/=np.linalg.norm(v); print("t %.0f angle face/tranche : %.0f deg (0 = dans le prolongement)"%(t,np.degrees(np.arccos(v@e))))
F=[(395+x/5.0133,600+y/5.0133) for x,y in ((455,300),(468,450),(485,600),(505,750))]; L=[(395+x/5.0133,600+y/5.0133) for x,y in ((262,450),(280,600),(300,750))]; PF_=[(395+x/5.0133,600+y/5.0133) for x,y in ((535,60),(605,920))]
G=[(330+x/5.2632,690+y/5.2632) for x,y in ((800,450),(880,575),(958,700))]; GL=[(330+x/5.2632,690+y/5.2632) for x,y in ((385,350),(470,550),(560,740))]
for nom,w,Q in (("F-HAHF pli de plaque",wf,F),("p14 pli de plaque",w1,G),("F-HAHF levre",wf,L),("p14 levre",w1,GL),("F-HAHF pli du montant hors prise",wf,PF_)):
    print(nom)
    for q in Q: print("   px %.0f %.0f :"%q,"  ".join("h%2d d%5.1f t%4.0f"%(h,*cherche(w,np.array(q),h)[::-1]) for h in (0,6,12,18,24,30)))
print("\n--- repere : bord de la fente cote glace (h = 0) sur les deux photos")
fF=lambda x,y:(395+x/5.0133,600+y/5.0133); fP=lambda x,y:(330+x/5.2632,690+y/5.2632)
A1=np.array([cherche(wf,np.array(fF(*q)),0) for q in ((130,330),(150,480),(180,620),(212,765))]); A2=np.array([cherche(w1,np.array(fP(*q)),0) for q in ((272,215),(298,280),(368,420),(468,600),(568,775))])
print("F-HAHF t,d",A1.round(1).tolist()); print("p14    t,d",A2.round(1).tolist())
bt=A2[0,0]-A1[0,0]; dF=np.interp(A2[:,0]-bt,A1[:,0],A1[:,1]); bd=float(np.median(A2[1:,1]-dF[1:])); print("biais p14 : t %.1f mm, d %.1f mm"%(bt,bd))
# joint de la glace et pli du montant, sur les deux photos
JF=[fF(x,y) for x,y in ((20,200),(75,500),(130,800))]; JP=[fP(x,y) for x,y in ((100,250),(230,480),(400,780))]
print("joint F",[cherche(wf,np.array(q),0).round(1).tolist() for q in JF]," p14",[cherche(w1,np.array(q),0).round(1).tolist() for q in JP])
from scipy.optimize import brentq
def croise(QF,QP,nom,bt=bt,bd=bd):
    """a t commun, hauteur ou les deux distances sont egales, p14 corrige de son biais"""
    H=np.arange(0,40.1,2.); f=np.array([[cherche(wf,np.array(q),h) for h in H] for q in QF]); p=np.array([[cherche(w1,np.array(q),h) for h in H] for q in QP]); p[...,0]-=bt; p[...,1]-=bd
    for t in (20,40,60,80):
        e=[]
        for k in range(len(H)): cf=np.polyfit(f[:,k,0],f[:,k,1],1); cp=np.polyfit(p[:,k,0],p[:,k,1],1); e.append((np.polyval(cf,t),np.polyval(cp,t)))
        e=np.array(e); g=e[:,0]-e[:,1]; i=np.flatnonzero(np.diff(np.sign(g))); print("  %s t %d :"%(nom,t),"h %.1f d %.1f"%(np.interp(0,[g[i[0]],g[i[0]+1]],[H[i[0]],H[i[0]+1]]) if g[i[0]]<g[i[0]+1] else np.nan,e[i[0],0]) if len(i) else ("pas de croisement, ecart %.1f a %.1f"%(g[0],g[-1])))
for a,b in ((bt,bd),(bt,0),(0,0)): print("biais",round(a,1),round(b,1)); croise(F,G,"pli de plaque",a,b); croise(L,GL,"levre",a,b)
