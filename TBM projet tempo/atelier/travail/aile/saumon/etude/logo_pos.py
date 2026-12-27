# leve le marquage TBM 960 et les meches de F-HAHF 651 sur la surface du winglet
import sys, io, contextlib, math
src=open(sys.argv[2]+"/cinq.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
from scipy.optimize import least_squares
x=np.load(sys.argv[2]+"/cinq.npy"); cH=x[19:26]
def leve(p,q0,v0):
    f=lambda a: (proj(cH,pt(np.array([a[0]]),np.array([a[1]])),WH)[0]-p)
    r=least_squares(f,[q0,v0],x_scale=[1,1]); return r.x,pt(np.array([r.x[0]]),np.array([r.x[1]]))[0],np.abs(r.fun).max()
px=lambda X,Y: np.array([2980+X/8.793,930+(Y-989)/8.793])
PTS=dict(T_hg=(97,1845),T_bg=(100,1895),T_hd=(375,1610),T_piedg=(235,1895),T_piedd=(280,1860),B_hg=(402,1570),B_bg=(428,1730),B_hd=(680,1355),B_bd=(690,1500),M_bg=(735,1455),M_hg=(715,1310),M_hd=(985,1085),M_bd=(1003,1215),n9_g=(735,1480),n9_queue=(765,1630),n9_h=(870,1395),n0_hd=(1155,1130),n0_d=(1172,1235),n0_b=(1062,1348))
R={}
for k,(X,Y) in PTS.items(): a,P,e_=leve(px(X,Y),260.,6.); R[k]=P; print(k,"q %.2f v %.2f err %.2f"%(a[0],a[1],e_),P.round(2).tolist())
# repere du mot : s le long de la ligne de base, h vers le haut
base=np.array([R[k] for k in ("B_bg","B_bd","M_bg","M_bd","T_piedg","T_piedd")]); haut=np.array([R[k] for k in ("T_hg","T_hd","B_hg","B_hd","M_hg","M_hd")])
n=np.linalg.svd(np.vstack([base,haut])-np.vstack([base,haut]).mean(0))[2][2]; n=n if n[0]>0 else -n
s=np.linalg.svd(base-base.mean(0))[2][0]; s=s if s[2]<0 else -s; s=s-(s@n)*n; s/=np.linalg.norm(s); h=np.cross(n,s); h=h if h[1]>0 else -h
O=base.mean(0); L={k:((P-O)@s,(P-O)@h) for k,P in R.items()}; b=np.mean([(P-O)@h for P in base]); t=np.mean([(P-O)@h for P in haut]); x0=min(L["T_hg"][0],L["T_bg"][0]); x1=max(L["M_hd"][0],L["M_bd"][0]); l=x1-x0
print("normale",n.round(3).tolist(),"s",s.round(3).tolist(),"pente",round(math.degrees(math.asin(s[1])),1),"longueur %.2f hauteur %.2f"%(l,t-b),"rapport %.3f"%((t-b)/l))
for k,(a,c) in L.items(): print("  ",k,"x/l %.3f y/l %.3f"%((a-x0)/l,(c-b)/l))
C=O+s*(x0+x1)/2+h*(b+t)/2; f=lambda a:(pt(np.array([a[0]]),np.array([a[1]]))[0]-C)@np.stack([s,h],1); r=least_squares(f,[260,6.]); print("centre du mot (q, v)",r.x.round(2).tolist(),C.round(2).tolist())
