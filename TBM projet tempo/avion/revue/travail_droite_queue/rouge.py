import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
import bord as B, numpy as np
from ras import tex, lire
M=B.M; sel=(B.c[:,0]>-1)&(B.c[:,0]<9)&(B.c[:,2]<-298)&(B.c[:,2]>-316)&(B.c[:,1]>25)&(B.c[:,1]<34); F,P,c=B.F[sel],B.P[sel],B.c[sel]; oF,oP,oc=B.F,B.P,B.c
B.F,B.P,B.c=F,P,c; at={"TBM960_EMPENNAGE":tex("TBM960_EMPENNAGE","ALBD"),"TBM960_FUSELAGE_AR":tex("TBM960_FUSELAGE_AR","ALBD")}; ma=M.ma[sel]
for a in np.arange(-303.0,-311.0,-1.0):
    y=np.arange(27.4,31.0,.05); x,q=B.touche(y,np.full(len(y),a),1); L=[]
    for yy,xx,t in zip(y,x,q):
        if t<0: continue
        p0,p1,p2=P[t]; d=(p1[1]-p0[1])*(p2[2]-p0[2])-(p1[2]-p0[2])*(p2[1]-p0[1]); u=((yy-p0[1])*(p2[2]-p0[2])-(a-p0[2])*(p2[1]-p0[1]))/d; v=((p1[1]-p0[1])*(a-p0[2])-(p1[2]-p0[2])*(yy-p0[1]))/d; uv=M.UV[F[t]].T@np.array([1-u-v,u,v]); n=M.mats[ma[t]]; col=lire(at[n],uv[None])[0,:3] if n in at else np.zeros(3); L.append((yy,xx,"R" if col[0]>.4 and col[1]<.3 else "n" if col.max()<.25 else "g"))
    s="".join(l[2] for l in L); print("a %.0f"%a,"y de %.2f par .05 :"%L[0][0],s,"x au bas du rouge",[round(float(l[1]),2) for l in L if l[2]=="R"][:1],[round(float(l[0]),2) for l in L if l[2]=="R"][:1])
# reflet sous le cone : normale de la surface vue de dessous, a x = 0, .8, 1.6 a droite, le long de a
B.F,B.P,B.c=oF,oP,oc; V=M.V; k=(np.abs(oc[:,0])<5)&(oc[:,2]<-372)&(oc[:,1]<21)&(oc[:,1]>10); F=oF[k]; P=oP[k]
for x0 in (0.0,.8,1.6):
    R=[]
    for a in np.arange(-376.0,-397.0,-1.0):
        A,Bb,C=P[:,0],P[:,1],P[:,2]; d=(Bb[:,0]-A[:,0])*(C[:,2]-A[:,2])-(Bb[:,2]-A[:,2])*(C[:,0]-A[:,0]); d=np.where(np.abs(d)<1e-9,1e-9,d); u=((x0-A[:,0])*(C[:,2]-A[:,2])-(a-A[:,2])*(C[:,0]-A[:,0]))/d; v=((Bb[:,0]-A[:,0])*(a-A[:,2])-(Bb[:,2]-A[:,2])*(x0-A[:,0]))/d; m=np.nonzero((u>=0)&(v>=0)&(u+v<=1))[0]
        if len(m)==0: R.append((a,None)); continue
        y=A[m,1]+u[m]*(Bb[m,1]-A[m,1])+v[m]*(C[m,1]-A[m,1]); j=m[np.argmin(y)]; n=M.NO[F[j]].T@np.array([1-u[j]-v[j],u[j],v[j]]); n/=np.linalg.norm(n); R.append((int(a),round(float(y.min()),2),round(float(np.degrees(np.arctan2(n[0],-n[1]))),1),round(float(np.degrees(np.arctan2(n[2],-n[1]))),1)))
    print("x",x0,"(a, y, inclinaison laterale, inclinaison en long) :",R)
