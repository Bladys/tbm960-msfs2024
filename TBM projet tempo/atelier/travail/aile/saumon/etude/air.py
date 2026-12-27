"""camera de la photo aerienne de F-HAHF (dessus, avant gauche) d'apres l'aile commune, puis comparaison du contour du bord d'attaque au bout"""
import sys; exec(open(sys.argv[2]+"/cam.py",encoding="utf-8").read())
from PIL import Image, ImageDraw
W=(2560,1707); QS=float(S.Q_SOMMET); MIR=np.array([-1,1,1.])
def fl(X,k): X=np.atleast_2d(np.asarray(X,float)); return X+np.stack([0*X[:,0],k*(np.minimum(np.abs(X[:,0]),260)/250)**2,0*X[:,0]],1)
bh=lambda x: G.peau(x,float(G.BOUDIN_H(x)),"h")[0]
top=lambda t: S.brut(QS,t); Lba=S.brut(QS,np.linspace(-.3,.3,61)); Lba=Lba[Lba[:,2].argmax()]
fen=lambda a,h: np.array([143.2,G.y_haut(143.2,a)+h,a])
PT=[(1,bh(230.7),(2226.5,1249.5),2),(1,top(0*1-1),(2427,1099.5),3),(1,Lba,(2419,1102),4),(1,bh(185.0),(1995,1211.5),2),(1,bh(170.1),(1932,1201),2),(1,fen(-177.4,1.97),(1891,1112.5),2),(1,fen(-177.4,0),(1890.5,1127),2),(1,fen(-139.4,0),(1817,1164),3),
    (-1,bh(230.7),(411.5,734),2),(-1,Lba,(448,592),2.5),(-1,top(-1),(474.5,584.5),2.5),(-1,fen(-177.4,1.97),(802.5,809),2),(-1,fen(-177.4,0),(799.5,820.5),2),(-1,fen(-139.4,0),(707,845),3)]
# contour avant de l'aile (bas de l'image) : enveloppe
CL=np.array([(1800,1205.5),(1900,1224),(2050,1246.5),(2150,1261),(2200,1169)])      # sera remplace : relire
CG=np.array([(2160,1263.2),(2190,1267.8),(2210,1270.6)])
CR=np.array([(660,868.5),(700,887.5),(800,933.5),(890,975.5)])
qs=np.arange(100,268,1.0); ts=np.linspace(-.45,.45,61); GR=S.brut(qs[:,None],ts[None])
def contour(c,k,sg,X,bas=True):
    I=proj(c,fl(GR.reshape(-1,3),k)*(MIR if sg<0 else 1),W).reshape(GR.shape[:2]+(2,)); Y=[]
    for j in range(len(ts)): x,y=I[:,j,0],I[:,j,1]; o=np.argsort(x); Y.append(np.interp(X,x[o],y[o],left=np.nan,right=np.nan))
    Y=np.array(Y); return np.nanmax(Y,0) if bas else np.nanmin(Y,0)
def res(p,det=False):
    c=p[:7]; kg,kd=p[7:9]; r=[]
    for sg,X,uv_,s in PT: r.append((proj(c,fl(X,kg if sg>0 else kd)*(MIR if sg<0 else 1),W)[0]-uv_)/s)
    if det: print("points px*s:",[np.round(a,1).tolist() for a in r])
    a=(contour(c,kg,1,CG[:,0])-CG[:,1])/1.5; b=(contour(c,kd,-1,CR[:,0])-CR[:,1])/1.5
    if det: print("contours",a,b)
    r+= [np.nan_to_num(a,nan=20),np.nan_to_num(b,nan=20)]; r.append(np.array([kg/3,kd/3,(c[6]-8.2)/1.0])); return np.concatenate(r)
best=None
for D,az,ro,el in [(D,az,ro,el) for D in (700,1200) for az in (25,45) for ro in (-15,0,15) for el in (30,)]:
        ce=np.array([20,0,-150.]); d=np.array([math.sin(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el)),math.cos(math.radians(az))*math.cos(math.radians(el))]); C=ce+D*d
        p0=np.r_[(Ro.from_euler("z",ro,degrees=True)*Ro.from_rotvec(regarde(C,ce))).as_rotvec(),C,math.log(3.6*D),2,2]; q=least_squares(res,p0,x_scale=np.r_[.1,.1,.1,D/5,D/5,D/5,.3,3,3],loss="soft_l1",max_nfev=400); print(D,az,ro,"cout %.1f"%q.cost)
        if best is None or q.cost<best.cost: best=q
p=best.x; res(p,True); c=p[:7]; print("C",c[3:6],"f",math.exp(c[6]),"fleches",p[7:9]); json.dump(p.tolist(),open(sys.argv[2]+"/air.json","w"))
OBS=np.array([(2221.5,1172),(2240,1175.3),(2260,1178),(2270,1178.5),(2280,1177),(2290,1172.5),(2300,1167),(2310,1160),(2320,1153),(2330,1145),(2340,1136.5),(2350,1127),(2360,1115.5),(2368,1104),(2380,1088)])+[0,100.]
m=contour(c,p[7],1,OBS[:,0]); print("contour observe / surface commune (px, + = surface plus bas donc plus en avant)"); print(np.c_[OBS,m,m-OBS[:,1]])
im=Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM960_F-HAHF_2022_air_dessus_avant_gauche_2560.jpg").convert("RGB"); box=(2150,1070,2460,1300); s=6
cr=im.crop(box).resize(((box[2]-box[0])*s,(box[3]-box[1])*s),Image.LANCZOS); d=ImageDraw.Draw(cr)
def tr(X,col,w=1): d.line([((u-box[0]+.5)*s,(v-box[1]+.5)*s) for u,v in proj(c,fl(X,p[7]),W)],fill=col,width=w)
for q in np.arange(226,268,2.0): tr(S.brut(q,np.linspace(-1,1,161)),(255,0,255))
tr(S.brut(230.7,np.linspace(-1,1,161)),(0,255,0)); tr(S.PEAU.point(G.LIMITE_SAUMON),(0,160,0),2); qq=np.linspace(200,QS,200); T_=np.linspace(-.35,.35,71); B=S.brut(qq[:,None],T_[None]); tr(B[np.arange(200),B[:,:,2].argmax(1)],(255,255,0),2)
for x,a in ((234.5,-134.8),(234.5,-137.8),(235.0,-141.6),(239.4,-138.3),(239.6,-142.3)):
    u,v=proj(c,fl(G.peau(min(x,232),a,"h")+[max(0,x-232),0,0],p[7]),W)[0]; u,v=(u-box[0]+.5)*s,(v-box[1]+.5)*s; d.ellipse([u-6,v-6,u+6,v+6],outline=(255,0,0),width=2)
cr.save(sys.argv[2]+"/v_air.jpg",quality=92)
