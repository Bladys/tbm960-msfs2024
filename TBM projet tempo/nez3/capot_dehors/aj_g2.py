# ajuste le tube gauche : silhouettes de quatre photos (points du relecteur) et bord de sortie sur six images video
from commun import *
from scipy.spatial import ConvexHull
import copy, time
exec([l for l in open(RL+"/ajtube.py",encoding="utf-8").read().split("AX0=")[0].split("import copy\n")][1])      # OB : bords releves
BV=json.load(open(MOI+"/bord_video.json")); LIM={"1171.00":(110,355),"1171.50":(345,395),"1172.00":(630,385),"1173.00":(680,430),"1173.75":(425,415),"1174.00":(205,420)}
MAIN={"1171.00":[(482,340),(476,370),(469,394),(460,400),(400,424),(322,448),(234,475),(150,489)],"1171.50":[(633,398),(620,408),(533,441),(469,459),(400,475)],"1172.00":[(756,404),(741,431),(700,443),(639,457)],"1173.00":[(906,440),(902,469),(885,504),(868,528),(800,540),(732,548)],"1173.75":[(780,422),(778,450),(773,480),(750,536),(700,544),(621,555),(539,566),(469,570)],"1174.00":[(571,428),(569,455),(565,480),(545,527),(500,540),(424,554),(352,566),(281,574)]}
OV={}
for n,L in BV.items():
    P=np.array(L,float); a,b=LIM[n]; P=P[~((P[:,0]>a)&(P[:,1]>b))]; P=P[(P[:,0]>8)&(P[:,0]<{'1171.00':495,'1171.50':640,'1172.00':790,'1173.00':915,'1173.75':790,'1174.00':580}[n])&(P[:,1]<600)]; an=np.arctan2(P[:,1]-P[:,1].mean(),P[:,0]-P[:,0].mean()); o=np.argsort(an); P=P[o][::max(1,len(P)//34)]; OV[n]=np.vstack([P,np.array(MAIN[n],float)])
c=1; AX0=[tuple(q) for q in PC.AXE_ECH[c]]; P0=np.array(AX0); L0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P0,axis=0),axis=1))]; LF=L0[-1]; CU0=np.array(PC.COUPE_ECH[c]); LA0=copy.deepcopy(PC.LARG_ECH[c]); HA0=copy.deepcopy(PC.HAUT_ECH[c])
KY=[4,8,12,18,26]; KS=[3.5,7,10,14,26]; KH=[2.5,5,7.5,10,14,19,26]
lc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(CU0,axis=0),axis=1))]; KC=np.linspace(0,lc[-1],6)
t_=np.gradient(CU0,axis=0); t_/=np.linalg.norm(t_,axis=1)[:,None]; NC=np.c_[-t_[:,1],t_[:,0]]
nY,nS,nH,nC=len(KY),len(KS),len(KH),len(KC)
def ecrit(p):
    dy=np.interp(L0,[0]+KY,np.r_[0,p[:nY]]); q=p[nY:]; ds=np.interp(L0,[0]+KS,np.r_[0,q[:nS]]); q=q[nS:]; dx=np.interp(L0,[0,4,12,26],np.r_[0,q[:3]]); q=q[3:]
    PC.AXE_ECH[c]=[(x+a,s+b,y+d) for (x,s,y),a,b,d in zip(AX0,dx,ds,dy)]; PC.HAUT_ECH[c]=([0,1]+KH,[4.45,4.38]+list(q[:nH])); q=q[nH:]; PC.LARG_ECH[c]=([0,1]+KH,[4.45,4.38]+list(q[:nH])); q=q[nH:]
    CU=CU0+NC*np.interp(lc,KC,q[:nC])[:,None]; PC.COUPE_ECH[c]=[tuple(z) for z in CU]; return CU
def bord(R,CU):
    """bord de sortie : premiere entree dans la zone retiree, le long de chaque generatrice"""
    k=[tuple(z) for z in CU]; po=np.array(k+[(k[-1][0],44),(44,44),(44,k[0][1])]); G=np.array(R); n=G.shape[1]; g=sdpoly(np.c_[G[...,0].ravel(),(-3.85-G[...,2]).ravel()],po).reshape(G.shape[:2]); out=[]
    for j in range(n):
        i=np.nonzero((g[:-1,j]>0)&(g[1:,j]<=0))[0]
        if len(i): i=i[0]; t=g[i,j]/(g[i,j]-g[i+1,j]); out.append(G[i,j]*(1-t)+G[i+1,j]*t)
    return np.array(out)
EP={ph:ech(ph,(18,0,-18)) for ph in OB}; OP={ph:np.array([(B[ph][0]+u/B[ph][2],B[ph][1]+v/B[ph][2]) for u,v in L]) for ph,L in OB.items()}
def ecarts(p):
    CU=ecrit(p); R=PC._tube_ech(c,0); r={}
    for ph,O in OP.items():
        Q=[proj(ph,q)[:,:2] for q in R if abs(q[:,0]).max()>14.4]; d=np.full(len(O),1e9)
        for a,b in zip(Q[:-1],Q[1:]):
            H=np.vstack([a[::2],b[::2]]); lo,hi=H.min(0)-60,H.max(0)+60; k=((O>lo)&(O<hi)).all(1)
            if k.any(): h=H[ConvexHull(H).vertices]; d[k]=np.minimum(d[k],sdpoly(O[k],h))
        r[ph]=np.minimum(d,200)/EP[ph]
    BO=bord(R,CU); Rp=BO
    for n,O in OV.items():
        q=projv(n,BO); o=np.argsort(np.arctan2(q[:,1]-q[:,1].mean(),q[:,0]-q[:,0].mean())); e=np.interp(O[:,0],[O[:,0].min(),O[:,0].max()],[echv(n,(28,0,-26)),echv(n,(24.5,0,-34))]); r["v"+n]=sdpoly(O,q)/e
    return r,R,BO
p0=np.r_[np.zeros(nY),np.zeros(nS),np.zeros(3),np.interp(KH,*HA0),np.interp(KH,*LA0),np.zeros(nC)]
def res(p):
    r,_,_=ecarts(p); a=np.concatenate([r[k]*(1. if k[0]!="v" else .8) for k in r]); q=p-p0; i=0; reg=[]
    reg+=list(q[:nY]*.03); reg+=list(np.diff(q[:nY],2)*.4); i=nY; reg+=list(q[i:i+nS]*.15)+list(np.diff(q[i:i+nS],2)*.3); i+=nS; reg+=list(q[i:i+3]*.3); i+=3
    for _ in range(2): h=p[i:i+nH]; reg+=list((h-p0[i:i+nH])*.06)+list(np.diff(h,2)*.35); i+=nH
    reg+=list(q[i:]*.15)+list(np.diff(q[i:],2)*.2); return np.r_[a,np.array(reg)]
def dit(t,r): print(t,"rms",{k:round(float(np.sqrt((v**2).mean())),2) for k,v in r.items()},"moy",{k:round(float(v.mean()),2) for k,v in r.items()},flush=True)
if __name__=="__main__":
    t0=time.time(); r,_,_=ecarts(p0); dit("livre",r); print("%.2f s"%(time.time()-t0))
    x0=p0.copy(); x0[:nY]=[.25,.3,.35,.45,.6]; s=least_squares(res,x0,loss="soft_l1",f_scale=.12,diff_step=2e-3,x_scale=.3,max_nfev=int(sys.argv[1]) if len(sys.argv)>1 else 25,verbose=2); p=s.x; r,R,BO=ecarts(p); dit("ajuste",r); print("%.0f s, %d evaluations, cout %.3f"%(time.time()-t0,s.nfev,s.cost))
    i=0
    for nom,n in (("dy",nY),("ds",nS),("dx",3),("haut",nH),("larg",nH),("coupe",nC)): print(nom,np.round(p[i:i+n],2),"livre",np.round(p0[i:i+n],2)); i+=n
    np.save(MOI+"/aj_g2.npy",p); np.save(MOI+"/bord_g2.npy",BO)
