"""lignes du cadre relevees sur les photos -> points H sur la peau (x mis positif)"""
from coin3 import *
z=np.load(V+"verriere_propose.npz"); import surface_fuselage as S; S._V=tuple(z[k] for k in ("th","a","R","sth","sa"))
def peau(p):
    p=np.atleast_2d(p); y=S.YC(p[:,2]); t=np.arctan2(p[:,0],p[:,1]-y); q=S.point(t,p[:,2]); return np.hypot(p[:,0],p[:,1]-y)-np.hypot(q[:,0],q[:,1]-y)
def rayon(v,X,Y,dx=0,dy=0):
    q=PH["vues"][v]; c=PH["cameras"][q["photo"]]; Z=1200/q["w"]; px=(X-dx)/Z+q["x0"]; py=(Y-dy)/Z+q["y0"]; x,y=(px-c["w"]/2)/c["f"],(py-c["h"]/2)/c["f"]; k1=c.get("k1",0); xu,yu=x,y
    for _ in range(12): r2=xu*xu+yu*yu; xu,yu=x/(1+k1*r2),y/(1+k1*r2)
    d=np.array(c["R"]).T@np.array([xu,yu,1.0]); d/=np.linalg.norm(d); o=np.array(c["pos"],float); t0=np.linalg.norm(o-[20*np.sign(o[0]),14,-110]); t=np.linspace(t0-60,t0+40,4001); P=o+t[:,None]*d; g=(P[:,2]<-80)&(P[:,2]>-160); f=np.where(g,peau(P),9.0); i=int(np.nonzero(f<0)[0][0]); a=f[i-1]/(f[i-1]-f[i]); return P[i-1]+(P[i]-P[i-1])*a
VUES=dict(KT=("zkt_pb",3.119,480,640,12,0),N980=("a980_pb",3.393,240,480,0,0),N960=("a960_pb",4.158,760,560,0,-5),PG=("zpg_vd",3.441,860,540,2.6,0))
PIC=dict(KT=dict(tip=[(370,1027)],branche=[(1175,235),(1050,350),(900,515),(740,680),(600,830),(425,980)],fente=[(515,175),(555,290),(600,420),(640,545),(715,665)],couture=[(0,720),(100,800),(200,885),(320,985)]),
 N980=dict(tip=[(663,703)],branche=[(403,440),(460,495),(520,552),(600,635)],fente=[(575,350),(562,420),(550,503),(523,547)],couture=[(700,670),(760,615),(850,520),(960,425)],tour=[(403,440),(385,490),(368,555),(352,625),(335,670),(310,705),(270,735),(235,747),(180,735),(100,705),(0,675)],petit=[(290,510),(368,555)]),
 N960=dict(tip=[(628,806)],branche=[(700,690),(760,590),(850,440),(920,345)],fente=[(742,330),(752,420),(757,500)],couture=[(490,535),(540,610),(590,730)]),
 PG=dict(tour=[(800,212),(780,262),(740,330),(690,430),(640,530),(590,640),(520,720),(440,770),(350,815)],branche=[(830,222),(920,280),(1010,340),(1100,400),(1165,458)],fente=[(1170,290),(1100,395)],petit=[(505,345),(680,435)]))
if __name__=="__main__":
    for l in ("tip","couture","branche","fente","tour","petit"):
        print("==",l)
        for n,D in PIC.items():
            if l in D:
                v,k,x0,y0,dx,dy=VUES[n]; R=[rayon(v,x0+x/k,y0+y/k,dx,dy) for x,y in D[l]]; print("  %-5s"%n," ".join("(%.2f %.2f %.2f)"%(abs(r[0]),r[1],r[2]) for r in R))
    C,_=ns["couture"](); X=K0.point(C); print("couture du modele, bout :",X[0].round(2).tolist(),X[1].round(2).tolist(),X[6].round(2).tolist(),X[12].round(2).tolist()); print("sth",S._V[3][[0,-1]] if np.ndim(S._V[3]) else S._V[3])
