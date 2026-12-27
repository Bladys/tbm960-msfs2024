# ajustement commun 960 + 980 : place et rayon du disque RAM AIR, pas des vis du bandeau, largeur du montant ; chaque photo garde sa camera a une petite correction pres (glissement, echelle, rotation, inclinaison)
import sys; sys.path.insert(0,"."); exec(open("red/raml.py").read().split("for ph,d in D.items()")[0]); from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Rot
E=dict(a960=(2084.5,1789.3,14.5,3.03,np.radians(13.6)),a980=(2527.55,1106.75,11.5,4.35,np.radians(-12.0))); OR={k:json.loads(json.dumps(CAM[k])) for k in D}
from scipy.interpolate import RectBivariateSpline
_x,_a=np.linspace(-16,12,57),np.linspace(-99,-84,31); _X,_A=np.meshgrid(_x,_a,indexing="ij"); _P=S.toit(_X.ravel(),_A.ravel()).reshape(57,31,3); _s=RectBivariateSpline(_x,_a,_P[...,1]); _c=np.array([cout(v) for v in _x]); cout=lambda v: float(np.interp(v,_x,_c))
P3=lambda x,a: np.stack([np.asarray(x,float),_s.ev(np.asarray(x,float),np.asarray(a,float)),np.asarray(a,float)],-1)
def pose(ph,q):
    c=json.loads(json.dumps(OR[ph])); R=np.array(c["R"]); p=np.array(c["pos"]); C=np.array([0,18.5,-92.]); dR=Rot.from_rotvec(q[:3]).as_matrix(); R2=dR@R; X=R@(C-p); X2=X+np.array([q[3],q[4],q[5]]); c["pos"]=(C-R2.T@X2).tolist(); c["R"]=R2.tolist(); CAM[ph]=c
def disque_px(ph,x,a,r):
    c=P3([x],[a])[0]; e=.4; tx=P3([x+e],[a])[0]-P3([x-e],[a])[0]; ta=P3([x],[a+e])[0]-P3([x],[a-e])[0]; tx/=np.linalg.norm(tx); ta-=tx*(ta@tx); ta/=np.linalg.norm(ta); w=np.linspace(0,2*np.pi,24,endpoint=False); return cam(ph,c+r*(np.cos(w)[:,None]*tx+np.sin(w)[:,None]*ta))[0]
def res(z,detail=False):
    x,a,r,p,x0,w=z[:6]; O=[]; T={}
    for i,ph in enumerate(D):
        q=z[6+6*i:12+6*i]; pose(ph,q); d=D[ph]; o=[]
        cx,cy,A,B,t=E[ph]; u=disque_px(ph,x,a,r); m=u.mean(0); g=np.linalg.svd(u-m,compute_uv=False)*np.sqrt(2/24); o+=[(m[0]-cx)/.4,(m[1]-cy)/.4,(g[0]-A)/.5]+[0]*21
        J=np.array(d["joint"],float); xs=np.linspace(-14,9,47); L=cam(ph,P3(xs,[cout(v) for v in xs]))[0]; 
        for g in J: e=np.linalg.norm(L-g,axis=1); j=int(np.clip(e.argmin(),1,len(L)-2)); n=L[j+1]-L[j-1]; n/=np.linalg.norm(n); f=g-L[j]; o.append((f[0]*n[1]-f[1]*n[0])/.5/np.sqrt(len(J)/4))
        gv=np.array(d["vis"],float); s_=1 if ph=="a960" else -1; k0=np.arange(len(gv)); xv=x0+p*(3-k0) if ph=="a960" else x0-p*(3-k0); T[ph]=xv
        av=np.array([cout(v) for v in xv])-z[18]; o+=list(((cam(ph,P3(xv,av))[0]-gv)/1.2/np.sqrt(len(gv)/4)).ravel())
        cc=np.array(d["coins"],float); o+=list(((cam(ph,P3([-w,w] if ph=="a960" else [w,-w],[z[19]]*2))[0]-cc)/1.0).ravel())
        o+=list(q[:3]/np.radians(1.0))+list(q[3:5]/1.5)+[q[5]/15.]; O+=o
    return np.array(O)
z0=np.r_[-7,-90.4,1.18,2.0,-1.1,1.35,np.zeros(12),.8,-96.5]; 
f=least_squares(res,z0,max_nfev=60,x_scale=np.r_[1,1,.2,.2,.5,.3,[.01]*3,[1]*2,10,[.01]*3,[1]*2,10,.3,.5]); z=f.x; C=np.linalg.pinv(f.jac.T@f.jac); s=np.sqrt(np.diag(C))
print("cout %.1f ; disque x %.2f+-%.2f a %.2f+-%.2f R %.3f+-%.3f ; pas des vis %.2f, premiere a %.2f du milieu ; demi-montant %.2f ; vis a %.2f derriere le joint ; coins a %.2f"%(f.cost,z[0],s[0],z[1],s[1],z[2],s[2],z[3],z[4],z[5],z[18],z[19]))
for i,ph in enumerate(D): q=z[6+6*i:12+6*i]; print(ph,"corrections : rot (deg)",np.round(np.degrees(q[:3]),2)," glissement",np.round(q[3:],2))
r=res(z); print("reste rms (normalise) %.2f, max %.1f"%(np.sqrt((r**2).mean()),np.abs(r).max())); print("distance disque - joint %.2f po"%(z[1]-cout(z[0])))

for i,ph in enumerate(D):
    u=disque_px(ph,z[0],z[1],z[2]); m=u.mean(0); U_,g,Vt=np.linalg.svd(u-m); print(ph,"ellipse du modele : demi-axes %.2f %.2f angle %.1f ; photo %.2f %.2f angle %.1f"%(g[0]*np.sqrt(2/24),g[1]*np.sqrt(2/24),np.degrees(np.arctan(Vt[0,1]/Vt[0,0])),E[ph][2],E[ph][3],np.degrees(E[ph][4])))
for k in ("cam",):
    pass

from PIL import Image, ImageDraw
Z=np.load("eq_mesh.npz"); V=Z["EQ_RAM_AIR|V"].astype(float); T=Z["EQ_RAM_AIR|T"]; B="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/structure/img/"; out=[]
for i,(ph,f,b) in enumerate((("a960","aopa_960_01.jpg",(1990,1720,2190,1840)),("a980","aopa_980_3.jpg",(2430,1040,2620,1154)))):
    q=z[6+6*i:12+6*i]; pose(ph,q); json.dump(CAM[ph],open("cam_%sc.json"%ph,"w")); im=Image.open(B+f).convert("RGB").crop(b); k=1000/im.width; im=im.resize((1000,round(im.height*k)),Image.LANCZOS); im2=im.copy(); d=ImageDraw.Draw(im2)
    pr=lambda P: [((u-b[0])*k,(v-b[1])*k) for u,v in cam(ph,np.asarray(P,float))[0]]
    w=np.linspace(0,2*np.pi,49); xs=np.linspace(-14,6,60); d.line(pr(P3(xs,[cout(v) for v in xs])),fill=(255,220,0),width=2)
    import trous_fus_equipements as TQ; c=TQ.carte_ram().point(TQ.contour_ram()); d.line(pr(np.r_[c,c[:1]]),fill=(0,255,60),width=3)
    for g in D[ph]["vis"]: d.ellipse([(g[0]-b[0])*k-4,(g[1]-b[1])*k-4,(g[0]-b[0])*k+4,(g[1]-b[1])*k+4],outline=(255,80,80))
    m=np.array(pr(c)).mean(0); print(ph,"centre du trou du module dans la photo",np.round(m/k+b[:2],2),"mesure",E[ph][:2]); out+=[im,im2]
o=Image.new("RGB",(2006,out[0].height+out[2].height+6),(40,40,40)); y=0
for r_ in (0,2): o.paste(out[r_],(0,y)); o.paste(out[r_+1],(1006,y)); y+=out[r_].height+6
o.save("pl_k9.jpg",quality=90); print(o.size)
