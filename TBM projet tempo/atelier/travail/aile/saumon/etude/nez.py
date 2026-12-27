"""nez du bout d'aile : avance d(q) du bord d'attaque et abaissement e(q) du nez, d'apres la photo aerienne F-HAHF (camera air.json), la vue de dessus du guide (camera g06) et les contours de N2PD"""
import sys; exec(open(sys.argv[2]+"/cam.py",encoding="utf-8").read())
sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes"); import g06cam as GC
W=(2560,1707); p=np.array(json.load(open(sys.argv[2]+"/air.json"))); c=p[:7]; k=p[7]
x=np.load("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/g06_cam2.npy"); cam=x[:9]; v=x[9:12]; M=np.array([[39.8203,-.9306],[-.9306,-39.8203]])
def air(X): X=X.reshape(-1,3); return proj(c,X+np.stack([0*X[:,0],k*(np.minimum(np.abs(X[:,0]),260)/250)**2,0*X[:,0]],1),W)
def dessus(X,sg=1): X=X.reshape(-1,3); z,b=np.linalg.solve(M,np.stack([X[:,1]+58.68,X[:,2]-47.80])); return GC.proj(cam,np.stack([b,sg*X[:,0]*.0254,z+(v[1] if sg<0 else v[2])*(np.abs(X[:,0])*.0254/6.08)**2],1))
B0=S.BA; ND=np.array([233.,235.,236.5,238.,239.5,241.,242.5,244.,246.,248.,250.,252.]); n=len(ND)
qs=np.r_[np.arange(215,232,1.0),np.arange(232,266,.5)]; ts=np.linspace(-.6,.6,121)
def surf(d,e,q=None,t=None):
    q=qs[:,None] if q is None else q; t=ts[None] if t is None else t
    f=S.pchip(np.r_[ND[0]-2,ND,ND[-1]+3],np.r_[0,d,0]); g=S.pchip(np.r_[ND[0]-2,ND,ND[-1]+3],np.r_[0,e,0]); dans=lambda q: (np.asarray(q)>ND[0]-2)&(np.asarray(q)<ND[-1]+3); cl=lambda q: np.clip(q,ND[0]-2,ND[-1]+3)
    P0=S.brut(q,t); S.BA=lambda q: B0(q)+np.where(dans(q),f(cl(q)),0); P1=S.brut(q,t); BAq=S.BA(np.asarray(q)); S.BA=B0; s=BAq-P1[...,2]; w=1-S.lisse(s,2.5,8.5); P=P0+(P1-P0)*(1-S.lisse(s,5.,10.))[...,None]; ge=np.where(dans(q),g(cl(q)),0); P[...,1]=P[...,1]-ge*w; return P
OA=np.array([(2221.5,1172),(2230,1173.8),(2240,1175.3),(2250,1177),(2260,1178),(2270,1178.5),(2280,1177),(2285,1175),(2290,1172.5),(2300,1167),(2310,1160),(2320,1153),(2330,1145),(2340,1136.5),(2350,1127),(2360,1115.5),(2368,1104),(2380,1088)])+[0,100.]
OD=np.array([(1150,288.5),(1160,285.5),(1165,287.5),(1170,291),(1175,295),(1180,300),(1185,305.5),(1190,311),(1195,315.2),(1200,318.3),(1205,321)])
def bordY(I,X,haut):
    Y=[]
    for j in range(I.shape[1]): a,b=I[:,j,0],I[:,j,1]; o=np.argsort(a); Y.append(np.interp(X,a[o],b[o]))
    return np.max(Y,0) if not haut else np.min(Y,0)
def ecarts(d,e):
    P=surf(d,e); a=bordY(air(P).reshape(P.shape[:2]+(2,)),OA[:,0],False)-OA[:,1]; b=bordY(dessus(P).reshape(P.shape[:2]+(2,)),OD[:,0],True)-OD[:,1]; return a,b
if __name__=="__main__":
    z=np.zeros(n); a,b=ecarts(z,z); print("commun : air",np.round(a,1),"\n         dessus",np.round(b,1))
    for libre in (0,1):
        def r(y): d=y[:n]; e=y[n:] if libre else z; a,b=ecarts(d,e); return np.r_[a/1.5,b/.45,np.diff(np.r_[0,d,0],2)*.5,d*.1,np.diff(np.r_[0,e,0],2)*1.0,e*1.2]
        s=least_squares(r,np.r_[z+.5,z] if libre else z+.5); d=s.x[:n]; e=s.x[n:] if libre else z; a,b=ecarts(d,e); print("modele",libre,"cout %.1f"%s.cost); print(np.c_[ND,d,e]); print(" air",np.round(a,1),"\n dessus",np.round(b,1))
        json.dump(dict(n=ND.tolist(),d=d.tolist(),e=e.tolist()),open(sys.argv[2]+"/nez%d.json"%libre,"w"))
