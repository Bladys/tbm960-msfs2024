# poses entierement libres du phare et du feu sous la camera N2PD recalee, 38 points pour le feu
import sys, io, contextlib
src=open(sys.argv[2]+"/pose3.py",encoding="utf-8").read(); src=src[:src.index("ph=np.array(")]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
rad=math.radians; f=math.exp(c2[6]); print("camera",np.round(c2,4),"f",round(f))
def ph_(L): L=np.asarray(L,float); return np.c_[(L[:,0]-68.6)*MM,(41.25-L[:,1])*MM,0*L[:,0]]
VPH=ph_([(24,5.6),(69,5.6),(113,5.6),(24,77.5),(69,77.5),(113,77.5)]); IPH=np.array([(739.3,572.4),(827.6,561.5),(920,547.8),(758.9,786.2),(844.8,783.9),(937.3,775.2)])
# feu : coordonnees du module
TH=math.atan2(1.85-.21,.44); EP=.05
def inc_(s,z,h=EP+.06): return (1.0+s*math.cos(TH)-h*math.sin(TH), z, .21+s*math.sin(TH)+h*math.cos(TH))
S3=[-.648,-.324,0,.324,.648]
LN=[inc_(s,-z) for s,z in ((.20,-.648),(.20,-.324),(.42,0),(.20,.324),(.20,.648))]; IN=[(290,140),(300,258),(362,373),(313,494),(320,608)]
LN+=[inc_(.735,-z) for z in S3]; IN+=[(477,125),(480,243),(487,362),(490,485),(495,605)]
LN+=[inc_(1.11,-z) for z in (-.486,-.162,.162,.486)]; IN+=[(612,175),(617,292),(620,412),(627,532)]
LN+=[inc_(1.485,-z) for z in (-.324,0,.324)]; IN+=[(745,228),(752,342),(760,465)]
for z,r in ((.324,((933,222),(1020,226),(1103,229),(1187,232))),(0,((935,345),(1023,350),(1105,352),(1188,357))),(-.324,((945,465),(1030,467),(1108,467),(1190,468)))): LN+=[(x,z,1.86+EP+.06) for x in (1.90,2.25,2.60,2.95)]; IN+=r
LN+=[(3.44,-(i-2.5)*.152,1.86+EP+.03) for i in range(6)]; IN+=[(1273,225),(1275,283),(1278,333),(1280,388),(1282,437),(1284,490)]
LN+=[(.638,.485,.43),(.638,-.485,.43),(3.73,0,2.06)]; IN+=[(157,200),(168,553),(1382,357)]
LN=np.array(LN); IN=np.array(IN,float)/4.5+[1130,560]
def ajuste(L,I,p0,poids=None):
    fun=lambda p: ((proj(c2,L@Ro.from_rotvec(p[3:]).as_matrix().T+p[:3],WN)-I)).ravel(); s=least_squares(fun,p0,x_scale=[1,1,1,.05,.05,.05],loss="soft_l1",f_scale=2.0); e_=fun(s.x).reshape(-1,2); return s.x,e_
R0=Rphare(rad(6),rad(-2.7),rad(6.7)); x,e_=ajuste(VPH,IPH,np.r_[238.2,3.93,-137.0,Ro.from_matrix(R0).as_rotvec()]); Rp=Ro.from_rotvec(x[3:]).as_matrix(); n=Rp[:,2]; lac,sit=math.degrees(math.atan2(-n[0],n[2])),math.degrees(math.asin(n[1])); Rb=Rphare(rad(lac),rad(sit),0); ro=math.degrees(math.atan2(Rb[:,1]@Rp[:,0],Rb[:,0]@Rp[:,0])); print("PHARE libre",np.round(x[:3],2),"lacet %.1f site %.1f roulis %.1f"%(lac,sit,ro),"ecarts px",np.round(e_,1).tolist(),"marge sous peau max %.2f"%prof(coins@Rp.T+x[:3]).max())
Bn=np.stack([[0,0,-1.0],[0,1.0,0],[1.0,0,0]],1); R0=Ro.from_euler("z",6.2,degrees=True).as_matrix()@Bn; y,e_=ajuste(LN,IN,np.r_[241.07,4.37,-138.65,Ro.from_matrix(R0).as_rotvec()]); Rn=Ro.from_rotvec(y[3:]).as_matrix(); print("FEU libre",np.round(y[:3],2),"axes: X(arriere)",np.round(Rn[:,0],3),"Y(haut)",np.round(Rn[:,1],3),"Z(bout)",np.round(Rn[:,2],3),"eff px %.2f max %.1f"%(np.sqrt((e_**2).mean()),np.abs(e_).max())); print(np.round(e_,1).tolist())
an=np.linspace(-90,90,9); pts=np.array([(.885-.885*math.cos(rad(a)),.885*math.sin(rad(a)),h) for a in an for h in (0,.43)]+[inc_(s,z,.12) for s,z in ((.05,.82),(.05,-.82),(1.0,.82),(1.0,-.82),(1.69,.5),(1.69,-.5))]+[(3.63,z,1.95) for z in (.54,-.54)]+[(1.45,z,1.95) for z in (.54,-.54)]+[(x_,z,2.33) for x_ in (3.82,3.97) for z in (.5,-.5)]+[(3.26,z,.38) for z in (.88,-.88)]); pr=prof(pts@Rn.T+y[:3]); print("marge feu max %.2f"%pr.max(),np.round(pr,2).tolist())
np.save(sys.argv[2]+"/pose6.npy",np.r_[x,y])
