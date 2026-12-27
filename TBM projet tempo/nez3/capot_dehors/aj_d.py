# ajuste le coude du tube droit sur N961PG (camera recalee) ; le reste du tube (plan, largeur, bout) ne bouge pas
from commun import *
from scipy.spatial import ConvexHull
import copy, time
O_=[(320,220),(400,215),(500,207),(600,197),(700,172),(800,150),(900,138),(1000,133),(1100,138),(1180,155),(1250,190),(1310,235),(1360,290),(1395,350),(1420,420),(1435,490),(1440,560),(1425,640),(1380,725),(1300,795),(1200,843),(1100,868),(1000,880),(900,885),(800,886),(700,882),(650,868),(550,862),(450,862)]
ph="n961pg"; OP=np.array([(4905+u/7.0,1945+v/7.0) for u,v in O_]); E=ech(ph,(-15.5,0,-18)); c=-1
AX0=[tuple(q) for q in PC.AXE_ECH[c]]; P0=np.array(AX0); L0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P0,axis=0),axis=1))]; LA0=copy.deepcopy(PC.LARG_ECH[c]); HA0=copy.deepcopy(PC.HAUT_ECH[c]); KH=[2.5,5,7.5,10,14,19,26]; KY=[4,8,12,18,26]; KS=[3.5,7,10,14]
def ecrit(p):
    dy=np.interp(L0,[0]+KY,np.r_[0,p[:5]]); ds=np.interp(L0,[0]+KS,np.r_[0,p[5:9]]); PC.AXE_ECH[c]=[(x,s+b,y+d) for (x,s,y),b,d in zip(AX0,ds,dy)]; PC.HAUT_ECH[c]=([0,1]+KH,[4.45,4.38]+list(p[9:16])); PC.LARG_ECH[c]=([0,1]+KH,[4.45,4.38]+list(p[16:19])+list(np.interp(KH[3:],*LA0)))
def ec(p):
    ecrit(p); R=PC._tube_ech(c,0); Q=[proj(ph,q)[:,:2] for q in R if abs(q[:,0]).max()>14.4]; d=np.full(len(OP),1e9)
    for a,b in zip(Q[:-1],Q[1:]): h=np.vstack([a,b]); h=h[ConvexHull(h).vertices]; d=np.minimum(d,sdpoly(OP,h))
    return d/E,R
p0=np.r_[np.zeros(5),np.zeros(4),np.interp(KH,*HA0),np.interp(KH[:3],*LA0)]
def res(p):
    e,_=ec(p); q=p-p0; return np.r_[e,q[:5]*.15,np.diff(q[:5],2)*.4,q[5:9]*.2,np.diff(q[5:9],2)*.3,q[9:16]*.06,np.diff(p[9:16],2)*.35,(p[16:19]-p[9:12])*1.0,(p[9]-3.75)*.5]
if __name__=="__main__":
    e,_=ec(p0); print("livre rms %.2f moy %.2f"%(np.sqrt((e**2).mean()),e.mean()))
    s=least_squares(res,p0,loss="soft_l1",f_scale=.12,diff_step=2e-3,x_scale=.3,max_nfev=12); p=s.x; e,R=ec(p); print("ajuste rms %.2f moy %.2f max %.2f"%(np.sqrt((e**2).mean()),e.mean(),abs(e).max()))
    print("dy",np.round(p[:5],2),"ds",np.round(p[5:9],2)); print("haut",np.round(p[9:16],2),"livre",np.round(p0[9:16],2)); print("larg",np.round(p[16:19],2),"livre",np.round(p0[16:19],2)); np.save(MOI+"/aj_d.npy",p)
    x0,y0,w,h=4905,1945,255,160; z=7.0; im=crop(ph,(x0,y0,w,h),int(w*z),1.5); d=ImageDraw.Draw(im)
    T=lambda Q:[tuple(q) for q in (Q-[x0,y0])*z]
    for q in R: a=proj(ph,q)[:,:2]; d.line(T(np.vstack([a,a[:1]])),fill=(0,255,0),width=1)
    d.line(T(proj(ph,np.array([sur(PC.DEC_S+PC.DEC_R*math.cos(t),PC.DEC_Y+PC.DEC_R*math.sin(t),-1) for t in np.linspace(0,2*math.pi,90)]))[:,:2]),fill=(255,0,255),width=3)
    for u,v in O_: d.ellipse((u-4,v-4,u+4,v+4),outline=(255,255,0),width=2)
    im.save(MOI+"/vues/aj_d.jpg",quality=92)
