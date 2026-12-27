from faisceau_b import *
v=np.load("faisceau_b.npy"); P,i=unpack(v); ca=cam(v[i:i+7],CA); cf=cam(v[i+7:i+14],CF+v[i+14:i+16]); print("camera A",np.round(ca.O,2),ca.f)
from base import Cam as CC
c0=CC.lit("aopa"); print("camera aopa d'origine",np.round(c0.O,2),c0.f)
def pose(m,dy=0.0,cm=ca):
    q=cm.peau(m,dy,n=900); return None if q is None else np.round(q,2)
print("GOULOTTE (image 11, cote droit) : a la peau | 0,6 sous la peau | 1,2 sous la peau")
for p in ((145.5,174),(163,165),(198.5,168),(254.5,154),(343,207),(352,248),(369,274),(305,286),(252,296),(187,271.5),(154,189),(181,266)):
    m=T11(*p); print(p,[pose(m,d) if pose(m,d) is None else [float(x) for x in pose(m,d)] for d in (0,-.6,-1.2)])
print("MAT (image 12, gauche)")
for n,p in dict(noir_haut=(800,420),noir_bas=(829,539),blanc_haut=(834,456),blanc_bas=(846,529),buse_a=(761,522),buse_b=(807,621)).items():
    m=T12(*p); print(n,[None if pose(m,d) is None else [float(x) for x in pose(m,d)] for d in (0,-1,-2.5)])
print("vol: ",{n:[None if pose(m,d,cf) is None else [float(x) for x in pose(m,d,cf)] for d in (0,-2.5)] for n,m in dict(blanc=(1152,776),blanc_bas=(1153,788),mat=(1172,798),mat_bas=(1172,807),naca=(1104,709),bouche=(1145,715)).items()})
# joint avant du ventre vu dans l'image 11/12 ? projection de K.JOINT_AV_VENTRE et des joints longs
for nom,J in (("K joint av",[(x,-3.85-s) for x,s in K.JOINT_AV_VENTRE[:7]]),):
    for x,a in J: q=ca.p((x,float(yv(x,a)),a))[0]; q2=ca.p((-x,float(yv(x,a)),a))[0]; print(nom,x,round(a,2),"image 12",np.round([(q[0]-400.45)/1.0259,(q[1]-61.45)/1.0259],0),"image 11",np.round([(q2[0]+459.84)/1.0265,(q2[1]-61.25)/1.0265],0))
