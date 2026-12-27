import sys; sys.dont_write_bytecode=True
import numpy as np
sys.path.insert(0,r"H:\TBM 980\TBM 960\TBM projet tempo\travail")
import ail_dga2 as D
q=np.load(r"H:\TBM 980\TBM 960\TBM projet tempo\travail\ail_dga_cam.npz")["q"]; c6,c5=q[:9],q[9:18]
zu,rot=D.zu,D.rot
def rayon(c,uv,W,H):
    d=np.array([(uv[0]-W/2-W*c[7])/(c[6]*W),-(uv[1]-H/2-W*c[8])/(c[6]*W),1.])@rot(c[3:6]); return c[:3],d
def surf(c,uv,W,H,dz=0.):
    C,d=rayon(c,uv,W,H); t=(1.5-C[2])/d[2]
    for _ in range(60):
        f=lambda t:(C+t*d)[2]-float(zu((C+t*d)[0],(C+t*d)[1]))-dz
        g=(f(t+1e-3)-f(t))/1e-3; t-=f(t)/g
    return C+t*d
def pr(n,p): print("  %-34s |x| %.3f m (%.1f in) %s  bras %.3f  a %.1f in"%(n,abs(p[1]),abs(p[1])/.0254,"G" if p[1]<0 else "D",p[0],43.25-p[0]/.0254))
S5=lambda u,v,dz=0:surf(c5,(u,v),D.W5,D.H5,dz); S6=lambda u,v,dz=0:surf(c6,(u,v),D.W6,D.H6,dz)
print("VUE 6 verticale"); 
for n,uv in {"cloison avant G":(1019.2,277.8),"cloison avant D":(1589,598.6),
 "aerofrein D int av":(1568.6,654.8),"aerofrein D int ar":(1565.5,661.5),"aerofrein D ext av":(1675.8,705),"aerofrein D ext ar":(1673.5,711),
 "encoche D bord int":(1591.0,663.4),"encoche D bord ext":(1594.8,665.6),"panneau D av int":(1677,704.4),"panneau D av ext":(1684.5,706.8),
 "aerofrein G ext av":(894.1,262.2),"aerofrein G ext ar":(890.5,267.2),"aerofrein G int ar":(979.6,328.3),"encoche G bord ext":(962,305.8),"encoche G bord int":(965.9,309.3),
 "panneau G av ext":(888.7,255.3),"panneau G av int":(894.7,259.4),"bande D int":(1702.2,761.9),"bande D ext":(1721.2,770.3)}.items(): pr(n,S6(*uv))
print("VUE 5 oblique (aile gauche)")
for n,uv in {"aerofrein int av":(1010,1360.5),"aerofrein int ar (haut)":(1026,1369.8),"aerofrein ext av":(700,1473),"aerofrein ext ar (haut)":(711,1482.7),
 "encoche coin ext":(938.3,1381.5),"encoche fin int":(950,1376.8),"encoche pied ext":(942,1384.5),
 "panneau av ext":(671,1479),"panneau av int":(695,1471),"coin av int aileron":(684,1495.5),"coin bf capotage":(713.5,1530),
 "ligne tab int":(728.5,1553),"ligne tab a x=650":(650,1580.6),"ligne tab a x=550":(550,1615.3),"ligne tab ext":(428,1656.8),
 "rivets G1 a":(700.5,1558.3),"rivets G1 b":(708,1555.5),"rivets G1 c":(716,1552.5),"rivets G2 a":(614,1588.3),"rivets G2 b":(622,1585.7),"rivets G2 c":(630,1582.8),
 "rivets G3 a":(439.5,1649),"rivets G3 b":(447.5,1645.8),"rivets G3 c":(456,1643),
 "tab point int 1":(707.7,1567.5),"tab point int 2":(711,1572),"tab point mi 1":(619.5,1593.7),"tab point mi 2":(624.6,1601.2),"tab point ext":(435.5,1661),
 "bf aileron int":(742,1568),"bf aileron ext":(438.5,1670.5)}.items(): pr(n,S5(*uv,.006 if "aerofrein" in n else 0.))
# braquage des ailerons : altitude du bord de fuite interieur a bras/envergure fixes (plan), et neutre d'apres le profil
(xu,z),_=D.ao.section(5.10); zn=z[-1]+D.ZQ; ych=D.arm(-182.0)
print("bord de fuite du profil a 5.10 : bras %.3f Z %.3f ; plan bras %.3f"%(xu[-1],zn,ych))
for n,uv,Y in (("G",(742.,1568.),-5.10),("D",(2473.6,660.),5.10)):
    # point du rayon le plus proche de la verticale (bras plan, Y)
    C,d=rayon(c5,uv,D.W5,D.H5); t=(Y-C[1])/d[1]; p=C+t*d; print("aileron %s : a Y=%.2f : bras %.3f Z %.3f -> ecart au neutre %.1f mm, %.1f deg (corde mobile .42)"%(n,Y,p[0],p[2],(p[2]-zn)*1000,np.degrees(np.arcsin((p[2]-zn)/.42))))
(xu,z),_=D.ao.section(6.0805); print("bord de fuite du profil au raccord : Z %.3f (N2PD 1.594)"%(z[-1]+D.ZQ))
