"""rive.py -- fichier.blend : bord de la casquette vu depuis chaque abscisse du bord bas du pare-brise, et point vise par la bavette (abscisse normalisee, u, a, D)"""
import sys, bpy, numpy as np, json
A=sys.argv[sys.argv.index("--")+1:]; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; sys.path[:0]=[W+"src"]; IN=.0254
bpy.ops.wm.open_mainfile(filepath=A[0]); RET=float(A[1]) if len(A)>1 else .45; SOUS=float(A[2]) if len(A)>2 else .15
o=bpy.data.objects["CABINE_CASQUETTE"]; me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); B=np.array(o.matrix_world); v=(v@B[:3,:3].T+B[:3,3])/IN; v=np.stack([v[:,0],v[:,2],-v[:,1]],1); me.calc_loop_triangles(); t=np.empty(3*len(me.loop_triangles),int); me.loop_triangles.foreach_get("vertices",t); T3=v[t.reshape(-1,3)]
import os
if os.environ.get("ANCIEN")!="1":
    import cotes_fuselage as F, surface_fuselage as SV
    F.PARE_BRISE=[tuple(p) for p in json.load(open("pare_brise_corrige2.json"))]; _z=np.load("verriere_propose.npz"); SV._V=(_z["th"],_z["a"],_z["R"],_z["sth"],_z["sa"]); print("contour et verriere proposes")
import pieces_fus_vitrage as V, tolerie as T
K0=V.K0; K,C,U,P,Cb,Ch,xm=V._pb(); LU=T.longueur(U,False); Wn=T._dehors(U,False); Wn=Wn if (Wn[len(Wn)//2]@[-1,0])>0 else -Wn; m=V.repere_pb(LU,P)(LU); print("sens du contour u de",U[0].round(2),"a",U[-1].round(2),"cote",P[:3].round(2).tolist())
S0=np.sign(P[len(P)//3,0]); 
def inverse(q,ua):
    x=np.r_[ua,-2.0]
    for _ in range(30):
        f=lambda y: K0.point(y[None,:2],np.array([y[2]]))[0]-q
        r=f(x); J=np.stack([(f(x+np.eye(3)[i]*1e-3)-r)/1e-3 for i in range(3)],1); dx=np.linalg.lstsq(J,-r,rcond=None)[0]; x=x+np.clip(dx,-.5,.5)
        if np.abs(r).max()<1e-5: break
    return x,np.abs(r).max()
R=[]
MS=[-4.8,-2,1,4,7,9,11,13,15,17,19,21,22,23,24,25,26,27,28]
for s in MS:
    ua=np.array([np.interp(s,m,U[:,0]),np.interp(s,m,U[:,1])]); w=np.array([np.interp(s,m,Wn[:,0]),np.interp(s,m,Wn[:,1])]); w/=np.linalg.norm(w)
    p0=K0.point(ua[None],np.zeros(1))[0]; no=K0.point(ua[None],np.array([.5]))[0]-p0; no/=np.linalg.norm(no); ta=K0.point((ua-.05*w)[None],np.zeros(1))[0]-p0; ta-=no*(ta@no); ta/=np.linalg.norm(ta); b=np.cross(ta,no)
    Q=T3-p0; h=Q@b; ok=(h.min(1)<0)&(h.max(1)>=0); seg=[]
    for q,g in zip(Q[ok],h[ok]):
        L=[q[i]+(q[(i+1)%3]-q[i])*(g[i]/(g[i]-g[(i+1)%3])) for i in range(3) if (g[i]<0)!=(g[(i+1)%3]<0)]
        if len(L)==2: seg.append([[z@ta,z@no] for z in L])
    seg=np.array(seg); 
    if not len(seg): print("%.0f aucune casquette"%s); continue
    f=(seg[:,:,0].max(1)>-1)&(seg[:,:,0].min(1)<9)&(seg[:,:,1].max(1)>-6); seg=seg[f]
    if not len(seg): print("%.0f aucune casquette proche"%s); continue
    z=seg.reshape(-1,2); i=(z[:,0]-z[:,1]).argmin(); xr,yr=z[i]
    def haut(x):
        c=[]; 
        for (x1,y1),(x2,y2) in seg:
            if min(x1,x2)<=x<=max(x1,x2) and abs(x2-x1)>1e-9: c.append(y1+(y2-y1)*(x-x1)/(x2-x1))
        return (max(c),min(c)) if c else (np.nan,np.nan)
    yh,yb=haut(xr+RET); q=p0+ta*(xr+RET)+no*(yh-SOUS); 
    if np.isnan(yh): print("%.0f pas de dessus"%s); continue
    x,er=inverse(q,ua-w*(xr+RET)); R.append((s,*x)); print("m %4.1f bord xyz %s | rive a %.2f du verre, prof %.2f | dessus a +%.2f : %.2f dessous %.2f | vise uad %s err %.5f xyz %s"%(s,p0.round(2).tolist(),xr,yr,RET,yh,yb,x.round(3).tolist(),er,q.round(2).tolist()))
for s_,q in ((29.0,(21.60,16.80,-109.75)),(30.0,(21.58,16.60,-110.55)),(31.2,(21.52,16.30,-111.45))):
    ua=np.array([np.interp(s_,m,U[:,0]),np.interp(s_,m,U[:,1])]); x,er=inverse(np.array(q),ua+[2.5,0]); print("m",s_,"bord",K0.point(ua[None],np.zeros(1))[0].round(2),"vise",x.round(3),er); R.append((s_,*x))
H_=None
print("TABLE",[tuple(round(float(z),2) for z in r) for r in R])
