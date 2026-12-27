from tri import *
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.optimize import least_squares
ims=['906','874','876','873','854']
f=W+"/nez3/portes/outils/bord_av.npz"
Lb=np.linspace(4.6,27.6,40)
if os.path.exists(f): z=np.load(f); E0,E1,EB0,EB1=z['E0'],z['E1'],z['B0'],z['B1']
else:
    s_=[float(PC.sl(l,1))+PC.JEU for l in Lb]; E0=np.array([PC.pt(s,l,1,0.0) for s,l in zip(s_,Lb)]); E1=np.array([PC.pt(s,l,1,.20) for s,l in zip(s_,Lb)])
    S=np.linspace(33,60,30); EB0=np.array([PC.ny(s,PC.yd(s)+PC.JEU,1,0.0) for s in S]); EB1=np.array([PC.ny(s,PC.yd(s)+PC.JEU,1,.20) for s in S]); np.savez(f,E0=E0,E1=E1,B0=EB0,B1=EB1)
def tourne(P,deg,x0,d0):
    a=np.array([x0, float(np.interp(x0,PC.demi(32.6)[:19,0],PC.demi(32.6)[:19,1]))-d0, A_S-32.6]); b=np.array([x0, float(np.interp(x0,PC.demi(69.)[:19,0],PC.demi(69.)[:19,1]))-d0, A_S-69.]); u=(b-a)/np.linalg.norm(b-a); t=math.radians(-deg); Q=P-a
    return Q*math.cos(t)+np.cross(u,Q)*math.sin(t)+np.outer(Q@u,u)*(1-math.cos(t))+a
G={}
for im in ims:
    G[im]=gaussian_filter(np.asarray(Image.open(W+"/compartiment/video/%s.jpg"%im).convert("L"),float),1.2)
def mesure(im,deg,x0,d0,E,port=45):
    q=proj(im,tourne(E,deg,x0,d0))[:,:2]; T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.stack([-T[:,1],T[:,0]],1); r=np.arange(-port,port+.5,.5); H,Wd=G[im].shape; out=[]
    for i in range(len(q)):
        P=q[i]+N[i]*r[:,None]; ok=(P[:,0]>3)&(P[:,0]<min(Wd,1140)-3)&(P[:,1]>3)&(P[:,1]<H-3)
        if ok.sum()<len(r)*.95: out.append(np.nan); continue
        v=map_coordinates(G[im],[P[:,1],P[:,0]],order=1); g=np.gradient(v,.5); j=int(np.argmax(np.abs(g))); out.append(r[j] if abs(g[j])>9 else np.nan)
    return np.array(out),q
if __name__=="__main__":
    for x0,d0 in ((3.365,.06),(3.52,.22)):
        for deg in (80,82,84,86,88,90):
            t=[]; al=[]
            for im in ims:
                e0,_=mesure(im,deg,x0,d0,E0); e1,_=mesure(im,deg,x0,d0,E1); e=np.where(np.abs(e0)<np.abs(e1),e0,e1); t.append((im,round(float(np.nanmedian(np.abs(e))),1),int(np.isfinite(e).sum()))); al.append(np.nanmedian(np.abs(e)))
            print(x0,d0,deg,t,round(float(np.mean(al)),2))
