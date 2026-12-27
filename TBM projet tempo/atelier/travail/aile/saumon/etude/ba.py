"""bord d'attaque reel au bout de l'aile : ecart d(q) a ajouter a S.BA pour que le contour de la photo aerienne soit tenu (camera air.json)"""
import sys; exec(open(sys.argv[2]+"/cam.py",encoding="utf-8").read())
W=(2560,1707); p=np.array(json.load(open(sys.argv[2]+"/air.json"))); c=p[:7]; k=p[7]
def fl(X): X=np.asarray(X,float).reshape(-1,3); return X+np.stack([0*X[:,0],k*(np.minimum(np.abs(X[:,0]),260)/250)**2,0*X[:,0]],1)
B0=S.BA; ND=np.array([232.5,234.5,236.5,238.5,240.5,242.5,244.5,246.5,248.5,251.,255.])
qs=np.arange(222,262,.5); ts=np.linspace(-.45,.45,91)
def surf(d):
    f=S.pchip(ND,d); S.BA=lambda q: B0(q)+np.where((np.asarray(q)>ND[0])&(np.asarray(q)<ND[-1]),f(np.clip(q,ND[0],ND[-1])),0); return S.brut(qs[:,None],ts[None])
OBS=np.array([(2221.5,1172),(2230,1173.8),(2240,1175.3),(2250,1177),(2260,1178),(2270,1178.5),(2280,1177),(2285,1175),(2290,1172.5),(2300,1167),(2310,1160),(2320,1153),(2330,1145),(2340,1136.5),(2350,1127),(2360,1115.5),(2368,1104),(2380,1088)])+[0,100.]
def contour(d):
    GR=surf(d); I=proj(c,fl(GR),W).reshape(GR.shape[:2]+(2,)); Y=[]
    for j in range(len(ts)): x,y=I[:,j,0],I[:,j,1]; o=np.argsort(x); Y.append(np.interp(OBS[:,0],x[o],y[o]))
    return np.max(Y,0)
def r(d): e=(contour(d)-OBS[:,1])/1.0; g=np.diff(np.r_[0,d,0],2)*.35; return np.r_[e,g,d*.05]
s=least_squares(r,np.zeros(len(ND))+.5); d=s.x; print("noeuds",np.c_[ND,d]); print("ecart px",np.round(contour(d)-OBS[:,1],1)); S.BA=B0
print("q  BA commun  BA mesure  droite"); f=S.pchip(ND,d)
for q in np.arange(230,257,1.0): print(q,round(float(B0(q)),2),round(float(B0(q)+(f(q) if ND[0]<q<ND[-1] else 0)),2),round(float(S.a_ba(q)),2))
json.dump(dict(n=ND.tolist(),d=d.tolist()),open(sys.argv[2]+"/ba.json","w"))
