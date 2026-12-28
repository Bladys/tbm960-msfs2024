# camera de l'image 02 du N1253C : temoins verts, bord de la vitre (silhouette de la garniture), joint de porte. Sort prise/cale02_0.npy (r3, o3, f, cx, cy)
import numpy as np, sys
from scipy.optimize import least_squares
D="refonte/retours_copie8/"; d=np.load(D+"porte/neuf.npz",allow_pickle=True); no=list(d["noms"].astype(str)); P=d["P"].astype(float)
def pc(n): return P[d["O"]==no.index(n)].reshape(-1,3)
V=pc("PP_VOYANTS"); C=[V[np.linalg.norm(V-c,axis=1)<1.3].mean(0) for c in ((19,24.4,-130.2),(22.05,15.45,-116.75))]; q2=np.array([(592,211),(1009,570)],float)
G=pc("PP_GARNITURE_HAUT"); G=G[::3]; G=G[(G[:,2]<-116)&(G[:,1]>11)]; G=np.unique(G.round(1),axis=0); print(len(G),"points de garniture ; temoins",np.round(C,2).tolist())
def rot(r): t=np.linalg.norm(r)+1e-12; k=r/t; X=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*X+(1-np.cos(t))*X@X
def pr(w,X): c=(X-w[3:6])@rot(w[:3]).T; z=np.maximum(c[:,2],.3); return np.stack([w[6]*c[:,0]/z+w[7],w[6]*c[:,1]/z+w[8]],1)
# bord vitre : point image, direction vers la vitre (hors prise : x<590 ou >825)
B=np.array([(80,157),(160,154),(240,153),(300,156),(350,166),(390,182),(420,202),(480,246),(520,274),(560,305),(585,326),(835,492),(880,526),(920,556),(960,587),(1000,617),(1025,633)],float)
J=np.array([(560,163),(640,217),(720,271),(800,331),(880,389),(960,447),(1040,505),(1100,547),(1150,580)],float)          # bord bas du trait noir = bord de la garniture
def nor(Q,s): t=np.gradient(Q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.stack([-t[:,1],t[:,0]],1); return t,n*np.sign(n[:,1:2])*s
tB,nB=nor(B,1); tJ,nJ=nor(J,-1)
def bord(p,Q,t,n,l=14):
    r=[]
    for q,a,b in zip(Q,t,n):
        e=p-q; k=np.abs(e@a)<l; v=(e@b)[k]; r.append(np.clip(np.sort(v)[-3:].mean() if len(v)>3 else 200,-200,200))
    return np.array(r)
def res(w): p=pr(w,G); return np.r_[(pr(w,np.array(C))-q2).ravel()*1.5,bord(p,B,tB,nB),bord(p,J,tJ,nJ)*.6,(w[6]-1100)/400,(w[7]-632)/60,(w[8]-360)/60]
def regarde(o,t):
    o,t=np.array(o,float),np.array(t,float); a=(t-o)/np.linalg.norm(t-o); r=np.cross(a,(0,1.,0)); r/=np.linalg.norm(r); R=np.stack([r,np.cross(a,r),a]); R=R if np.linalg.det(R)>0 else np.stack([-r,R[1],a]); th=np.arccos(np.clip((np.trace(R)-1)/2,-1,1)); return th/(2*np.sin(th))*np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])
if __name__=="__main__":
    S=[]
    for o in ((-8,22,-142),(-2,24,-138),(-10,20,-130),(2,20,-146),(-14,24,-136)):
        for f in (900,1400):
            w0=np.r_[regarde(o,(21,20,-128)),o,f,632,360]
            try: s=least_squares(res,w0,loss="soft_l1",f_scale=4,x_scale=np.r_[[.02]*3,[1]*3,60,30,30],max_nfev=120); S.append((s.cost,s.x)); print(o,f,"cout %.1f"%s.cost,"oeil",s.x[3:6].round(1),"f %.0f c %.0f %.0f"%tuple(s.x[6:]),flush=True)
            except Exception as e: print(o,f,e)
    S.sort(key=lambda z:z[0]); w=S[0][1]; r=res(w); print("temoins",(r[:4]/1.5).round(1),"\nvitre",r[4:4+len(B)].round(1),"\njoint",(r[4+len(B):4+len(B)+len(J)]/.6).round(1)); np.save(D+"prise/cale02_0.npy",w)
