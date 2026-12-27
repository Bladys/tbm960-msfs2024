import sys; exec(open(sys.argv[2]+"/cam.py",encoding="utf-8").read())
from PIL import Image, ImageDraw
sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import g06cam as GC
x=np.load("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/g06_cam2.npy"); cam=x[:9]; v=x[9:12]; print("cam",cam,"z0 fleches",v)
B=json.load(open(sys.argv[2]+"/ba.json")); f=S.pchip(np.array(B["n"]),np.array(B["d"])); B0=S.BA
M=np.array([[39.8203,-.9306],[-.9306,-39.8203]])       # (z,b) -> (y+58.68, a-47.80)
def zb(X): X=np.asarray(X,float).reshape(-1,3); q=np.linalg.solve(M,np.stack([X[:,1]+58.68,X[:,2]-47.80])); return q[1],q[0]       # b, z
im=Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/g960_p06_dessus.png").convert("RGB")
def vue(box,s,sg,out):
    c=im.crop(box).resize(((box[2]-box[0])*s,(box[3]-box[1])*s),Image.LANCZOS); d=ImageDraw.Draw(c)
    def tr(X,col,w=1):
        X=np.asarray(X,float).reshape(-1,3); b,z=zb(X); fl=v[1] if sg<0 else v[2]; Z=z+v[0]*0+fl*(np.abs(X[:,0])*.0254/6.08)**2; I=GC.proj(cam,np.stack([b,sg*X[:,0]*.0254,Z],1)); d.line([((u-box[0]+.5)*s,(w_-box[1]+.5)*s) for u,w_ in I],fill=col,width=w)
    qq=np.linspace(150,float(S.Q_SOMMET),260); T_=np.linspace(-.5,.5,101)
    for col,g in (((255,255,0),0),((255,0,0),1)):
        S.BA=B0 if not g else (lambda q: B0(q)+np.where((np.asarray(q)>232.5)&(np.asarray(q)<255),f(np.clip(q,232.5,255)),0)); P_=S.brut(qq[:,None],T_[None]); tr(P_[np.arange(260),P_[:,:,2].argmax(1)],col,2)
        for q in (230.7,240,244,248,252,256,260,266): tr(S.brut(q,np.linspace(-1,1,121)),col)
    S.BA=B0; tr(S.brut(qq,-1.0),(0,255,255)); c.save(sys.argv[2]+"/"+out,quality=92); print(out,c.size)
vue((1120,260,1240,370),14,1,"v_over_d.jpg"); vue((325,560,445,690),12,-1,"v_over_g.jpg")
