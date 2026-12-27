import sys, json, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu")
import cotes_gpu as G
from scipy.optimize import least_squares
av=lambda x,y:(110+x/3,640+y/3); ju=lambda x,y:(560+x/4,620+y/4); ro=lambda x,y:(880+x/6,560+y/6)
L=565.
# inconnues de forme : c = jambe du coin, m = demi largeur du bas, hc = bas du coin, hb = bas du milieu, hs = arete basse du biseau
def points(p):
    c,m,hc,hb,hs=p; f=-34.; W=590.; F=W-c
    return [((407,301,L),ju(297,662),1),((295,432,L),ju(172,440),1),((292,570,L),ju(178,238),1),((344,541,L),ju(207,290),.8),((452,472,L),ju(341,380),.8),
     ((f+c,hs,W),av(1290,143),1),((f+c,hc,W),av(1287,305),1),((292,hc,W),av(1477,275),1),((292,hs,W),av(1474,125),1),
     ((f,hs,F),av(1052,158),1),((f,hc,F),av(1060,310),.7),((f,hs,-F),av(115,125),1),((f,hc,-F),av(115,262),1),((f,hb,m),av(935,382),1),((f,hb,-m),av(180,340),1)]
def cam(q):
    az,el,d,f,cx,cy,ca=q; z=np.array([np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)]); x=np.cross([0,1,0],z); x/=np.linalg.norm(x); y=np.cross(z,x); return z,x,y,np.array([cx,cy,ca])+z*d,f
def proj(q,X):
    z,x,y,C,f=cam(q); D=X-C; dz=-(D@z); return np.stack([768+f*(D@x)/dz,512-f*(D@y)/dz],1)
def data(p):
    P=points(p); X=np.array([[la,float(G.hauteur(h)),-s] for (s,h,la),_,_ in P])/25.4; return X,np.array([u for _,u,_ in P]),np.array([w for *_,w in P])
def res(v):
    q,p=v[:7],v[7:]; X,U,W=data(p); r=((proj(q,X)-U)*W[:,None]).ravel(); return np.r_[r,(q[1]-.10)*30,(p[0]-130)*.02]
for d0 in (150,200,300):
    lo=[.2,-.1,d0-1,300,-60,-20,-200,60,150,350,280,540]; hi=[1.1,.4,d0+1,20000,60,120,60,240,480,480,430,585]
    r=least_squares(res,[.55,.1,d0,3000,0,28,-30,130,320,440,390,565],bounds=(lo,hi),x_scale=[.1,.1,1,500,10,10,10,30,30,20,20,10],loss="soft_l1",f_scale=3); q,p=r.x[:7],r.x[7:]
    print("distance %d : az %.1f el %.1f f %.0f cout %.1f | coin c %.0f, demi-bas %.0f, h coin %.0f, h milieu %.0f, h arete %.0f"%(d0,np.degrees(q[0]),np.degrees(q[1]),q[3],r.cost,*p))
    X,U,W=data(p); print("   ecarts px",np.round(np.linalg.norm(proj(q,X)-U,axis=1),1))
    z,x,y,C,f=cam(q); foc=f/1536*36; ce=C-z*d0; print("   centre=%.3f,%.3f,%.3f dir=%.4f,%.4f,%.4f large=%.3f focale=%.3f"%(*ce,*z,d0*36/foc,foc))
    json.dump(dict(q=list(map(float,q)),p=list(map(float,p))),open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/chassis/camera_A_%d.json"%d0,"w"))
    def rayon(px): v=np.array([(px[0]-768)/f,-(px[1]-512)/f,-1]); return C, v[0]*x+v[1]*y+v[2]*z
    def sur(px,axe,val):
        o,v=rayon(px); t=(val-o[axe])/v[axe]; P=o+t*v; return "s %.0f h %.0f lat %.0f"%(-P[2]*25.4,P[1]*25.4,P[0]*25.4)
    a=34/25.4
    print("   joint haut",sur(av(600,137),2,a),"charn.",sur(av(270,105),2,a),sur(av(332,175),2,a),"|",sur(av(722,118),2,a),sur(av(795,195),2,a),"boulons",sur(av(257,310),2,a),sur(av(826,330),2,a))
    print("   feu : fin sur cote",sur(av(1347,215),0,590/25.4),"haut/bas",sur(av(1300,178),0,590/25.4),sur(av(1300,258),0,590/25.4),"bloc d.",sur(av(172,430),2,0),sur(av(225,495),2,0),"U g.",sur(av(905,385),2,0),sur(av(1050,465),2,0))
