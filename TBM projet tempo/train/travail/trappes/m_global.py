# -*- coding: utf-8 -*-
"""Section des portes du 960 : ajustement global sur les deux portes de 3l95vt (agrandissements 12_ie3knv, 09_70ynwe), angles d'ouverture et petits decalages d'image en inconnues secondaires."""
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from m_latte6 import *
XC=np.array(x,float)
g=lambda P: np.array([(p*1.024+400.56,q_*1.024+62.43) for p,q_ in P]); d9=lambda P: np.array([(p*.5035714+35,q_*.5035714+114) for p,q_ in P]); bd=lambda P: np.array([(90+p/4,560+q_/4) for p,q_ in P])
L=dict(avant=g([(519.5,300),(520.7,350),(522,400),(523.2,450),(523.5,500),(522.5,540)]),libre=g([(515,600),(508,620),(500,650),(493,670),(485,695),(478,715),(470,740),(465,755)]),
  crete=g([(463.8,345),(464,360),(464.5,400),(465,440),(465.5,470),(466.3,495)]),arete=g([(463,525),(459,545),(455,565),(450,590),(445,613),(440,640),(435,660),(430,680),(425,697),(420,715),(414,735),(408,755)]),
  pied=g([(503,545),(499,570),(492,600),(487,613),(484,630),(479,650),(471,675),(464,695),(456,720),(448,745)]),pieda=g([(511.5,350),(512,400),(512,450),(512.5,480)]))
R_=dict(avant=np.array([(88.6,400),(96.6,450),(106.6,500),(118.6,550),(128.6,584)]),libre=bd([(300,520),(400,660),(560,870),(720,1060),(850,1220),(1000,1390)]),
  crete=d9([(248,625),(258,680),(270,740),(282,800),(293,850),(303,900),(312,935)]),arete=bd([(500,285),(600,430),(700,570),(800,700),(900,840),(1000,990),(1100,1130),(1180,1240)]),
  pied=bd([(300,330),(440,560),(540,680),(640,800),(760,960),(850,1080),(950,1200),(1040,1340)]),pieda=np.array([(112,446),(121,480),(129,510),(136.5,540)]),
  haut=d9([(270,650),(300,700),(330,745),(355,790),(385,845),(420,905),(437,935)]))
def Q(c,u,v,b,p):
    w=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float),np.asarray(b,float)); return np.array([pjc(pt3(c,uu,vv,bb,p["th"][c]),XC)[0] for uu,vv,bb in zip(*(t.ravel() for t in w))])+p["d"][c]
def dist(P,Lg):
    r=[]
    for t in P:
        best=None
        for i in range(len(Lg)-1):
            e=Lg[i+1]-Lg[i]; s=(t-Lg[i])@e/(e@e); s=np.clip(s,-5 if i==0 else 0,5 if i==len(Lg)-2 else 1); w=t-Lg[i]-s*e; h=np.hypot(*w)
            if best is None or h<abs(best): best=h*np.sign(e[0]*w[1]-e[1]*w[0])
        r.append(best)
    return np.array(r)
NOM=["vp","xe","sx","bc","vc","xf","vf","bf","uh","dthL","dthR","dxL","dyL","dxR","dyR"]
P0=np.array([.80,1.1,0,1.4,.72,.5,.25,.6,1.4,0,0,0,0,0,0]); 
def lignes(z,c):
    p=dict(th={1:DEG[1]+z[9],-1:DEG[-1]+z[10]},d={1:z[11:13],-1:z[13:15]}); xc=lambda b:K.x_charniere(-45.05-np.asarray(b)); U=np.linspace(1.6,5.0,7); B=np.linspace(2,26,9)
    o=dict(avant=Q(c,U,.085,0*U,p),libre=Q(c,xc(B-1.6)-.03,.085,B-1.6,p),crete=Q(c,U,z[4],0*U+z[3],p),arete=Q(c,xc(B)-z[1]-z[2]*(B-8),z[0],B,p),pied=Q(c,xc(B-1)-z[5],z[6],B-1,p),pieda=Q(c,U,z[6],0*U+z[7],p))
    if c<0: o["haut"]=Q(c,0*B+z[8],z[0],B,p)
    return o
def res(z,W,fixe,detail=False):
    z=z.copy(); 
    for k,v in fixe.items(): z[NOM.index(k)]=v if not callable(v) else v(dict(zip(NOM,z)))
    r={}
    for c,D_ in ((1,L),(-1,R_)):
        l=lignes(z,c)
        for k,P in D_.items(): r["%s %s"%("G" if c>0 else "D",k)]=dist(P,l[k])*W.get(k,1)/np.sqrt(len(P))
    r["reg"]=np.array([z[9]/1.5,z[10]/1.5,*(z[11:15]/2.0),z[2]/.02*.5]); return r if detail else np.concatenate(list(r.values()))
def cale(fixe,W={}):
    s=least_squares(lambda z:res(z,W,fixe),P0,x_scale=np.array([.1,.3,.02,.5,.1,.3,.1,.3,.3,1,1,2,2,2,2]),diff_step=1e-3,loss="soft_l1",max_nfev=60); z=s.x.copy()
    for k,v in fixe.items(): z[NOM.index(k)]=v if not callable(v) else v(dict(zip(NOM,z)))
    return s.cost,z,res(z,W,fixe,True)
if __name__=="__main__":
    for nom,fixe in (("libre",{}),("plateau plan (vc=vp), arete parallele",dict(vc=lambda p:p["vp"],sx=0)),("modele actuel",dict(vp=.66,vc=.66,xe=1.55,sx=0,bc=2.11,xf=.66,vf=.14,bf=.97)),("fiche",dict(vp=.85,vc=.85,xe=.9,sx=0))):
        c,z,r=cale(fixe); print("%-40s cout %.1f | "%(nom,c)+" ".join("%s=%.2f"%t for t in zip(NOM,z))); print("     "+" ; ".join("%s %.1f"%(k,np.sqrt(np.sum(v**2))) for k,v in r.items()))
