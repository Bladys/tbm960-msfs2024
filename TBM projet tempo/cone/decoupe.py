import numpy as np, sys
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
from scipy.spatial.transform import Rotation as Rot
D=sys.argv[1]; ST=np.array([0,0.01,0.03,0.07,0.14,0.25,0.40,0.55,0.70,0.85,1.0])
p=np.load(D+"/fit.npy"); L=np.exp(p[7]); PH=p[8]; q=p[12:]; r=np.concatenate([[0],np.cumsum(np.exp(q))]); r/=r[-1]; PR=PchipInterpolator(np.sqrt(ST)*np.sqrt(L),r)
z=np.load(D+"/fit2.npy"); Rb=z[7]
cams={'v44':(np.exp(p[0]),p[1:4],p[4:7]),'v47':(np.exp(z[0]),z[1:4],z[4:7])}
cx,cy=504.5,283.8
def rayon(px,cam):
    f,rv,t=cams[cam]; Ri=Rot.from_rotvec(rv).inv(); C=-Ri.apply(t); d=Ri.apply(np.array([(px[0]-cx)/f,(px[1]-cy)/f,1.0])); return C,d/np.linalg.norm(d)
def surf(px,cam):
    C,d=rayon(px,cam)
    g=lambda k:(lambda X: np.hypot(X[1],X[2])-(float(PR(np.sqrt(np.clip(L-X[0],0,L)))) if X[0]<=L else -1))(C+k*d)
    ks=np.linspace(0.5,8,1500); v=[g(k) for k in ks]
    for i in range(len(ks)-1):
        if v[i]>0>=v[i+1]: k=brentq(g,ks[i],ks[i+1]); X=C+k*d; return X
    return None
def liste(pts,cam,th0):
    o=[]
    for P in pts:
        X=surf(P,cam)
        if X is None: o.append(None); continue
        th=np.arctan2(X[2],X[1])-th0; th=(th+np.pi)%(2*np.pi)-np.pi; o.append((round(X[0]*Rb,2),round(np.rad2deg(th),2),round(np.hypot(X[1],X[2])*np.sin(th)*Rb,2)))
    return o
print("a depuis le bord arriere (in), angle (deg), lateral (in)")
d44=[(678.3,282.7),(650,283),(630,283.3),(620,286),(613.3,293.3),(609.3,310),(607.3,330),(608.3,346.7),(611.7,360),(616.7,369.3),(623.3,374.3),(631.7,376),(643.3,372.7),(660,366.7),(676,361.7)]
print("decoupe droite (1144):"); [print("  ",x) for x in liste(d44,'v44',PH)]
C=lambda P:(151.35+0.6*P[0],56.76+0.6*P[1])
d47=[(636.5,536),(645,547.5),(665,558.5),(690,567.5),(715,580),(730,585),(745,587),(760,582.5),(780,572.5),(792.5,566.5)]
print("decoupe haute (1147), bord proche:"); [print("  ",x) for x in liste([C(P) for P in d47],'v47',PH+np.deg2rad(72))]
h44=[(482,153.5),(497,159),(515,164),(530,169),(547,170.5),(560,167),(575,163.5),(583,161.7)]
print("decoupe haute (1144), bord proche:"); [print("  ",x) for x in liste(h44,'v44',PH+np.deg2rad(72))]
print("bande metallique cloison (1144):",liste([(661,284),(659,300),(678,300)],'v44',PH))
print("vis (1144):"); [print("  ",x) for x in liste([(600.7,169.3),(631,196),(652.3,227.3),(669.7,269.3)],'v44',PH+np.deg2rad(36))]
print("profil (in depuis la pointe, rayon):",[(round(s*L*Rb,2),round(float(PR(np.sqrt(s*L)))*Rb,3)) for s in (0,.002,.005,.01,.02,.04,.07,.1,.15,.2,.25,.3,.4,.5,.6,.7,.8,.9,1)])
