import io, contextlib, numpy as np, importlib.util
def load(n):
    s=importlib.util.spec_from_file_location(n,n+".py"); b=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
    return b
A=load("ba_g11"); B=load("ba_g42")
def tri(u1,u2):
    C1,d1=A.ray(u1); C2,d2=B.ray(u2); d1=d1/np.linalg.norm(d1); d2=d2/np.linalg.norm(d2)
    M=np.array([[1,-d1@d2],[d1@d2,-1]]); t=np.linalg.solve(np.array([[d1@d1,-d1@d2],[d1@d2,-d2@d2]]),np.array([(C2-C1)@d1,(C2-C1)@d2]))
    p1=C1+t[0]*d1; p2=C2+t[1]*d2; return (p1+p2)/2, np.linalg.norm(p1-p2)
E=np.array([(4.30,.571),(4.40,.642),(4.55,.655),(4.70,.663),(5.0,.666),(5.5,.668),(5.7,.677),(6.05,.674),(6.217,.672),(6.380,.676),(6.552,.669),(6.724,.633),(6.90,.60),(7.0,.52)])
print("upper screw row in p.11 (|y| from the known table)")
S=[(718.5,568.5),(736.8,566.8),(754,566.4),(771.2,565.7),(787.8,565.4),(804,565.4),(820.7,565.2),(822.4,565.2),(836.8,565.2),(850.4,565.7),(864.1,566.1),(870.3,566.8),(872.8,566.8),(883.9,568.9),(895.2,569.9),(905.1,570.9),(914.8,571.3),(922.8,575.1)]
for u in S:
    y=.66
    for _ in range(30): q=A.aty(u,-y); y=np.interp(q[0],E[:,0],E[:,1])
    print("  ",u,"arm %.3f |y| %.3f z %.3f"%(q[0],y,q[2]))
print("joint screws and others")
for n,u,y in (("joint1 mid",(820.8,571.5),.69),("joint1 low",(819.8,584.8),.72),("joint2 mid a",(870.7,581.5),.70),("joint2 mid b",(878.1,581),.70),("joint2 low a",(875,592.5),.72),("joint2 low b",(875.4,596.5),.73),("single",(898,581),.68),("aft bright",(933,575.1),.52),("TE corner",(870.7,605.3),.757),
              ("dot 984",(984,504),.60),("dot 1014",(1014.2,514.7),.55),("dot 968",(968.6,542.8),.60),("dot 898",(898,546),.67),("dot 904",(904,497.5),.665),("dot 881",(881,527),.677)):
    q=A.aty(u,-y); print("   %-14s %s |y| %.3f arm %.3f z %.3f"%(n,u,y,q[0],q[2]))
print("wing / fairing joint line on the upper side (|y| .757)")
for X,Y in ((310,545),(345,520),(420,512),(490,510),(550,513),(640,519),(720,533),(800,553),(880,573),(960,592),(1040,613),(1120,635),(1200,660)):
    u=(660+X/5.7576,490+Y/5.7576); q=A.aty(u,-.757); q2=A.aty(u,-.74); print("   %6.1f %6.1f arm %.3f z %.3f   (|y| .74: %.3f %.3f)"%(*u,q[0],q[2],q2[0],q2[2]))
# expected
R=np.array([(5.257,1.190),(5.184,1.202),(5.088,1.216),(4.994,1.231),(4.902,1.244),(4.811,1.254),(4.721,1.250),(4.632,1.246),(4.545,1.235),(4.480,1.215),(4.423,1.192),(4.384,1.161),(4.352,1.111)])
R2=np.array([(5.535,1.161),(5.627,1.129),(5.710,1.097),(5.791,1.069),(5.871,1.048),(5.949,1.025),(6.037,.999)])
print("projection of the TBM 850 rib contour in p.11 (|y| .757)")
for r in np.r_[R,R2]: p=A.proj(A.cam,[r[0],-.757,r[1]])[0]; print("   arm %.3f z %.3f -> px %.1f %.1f  zoom %.0f %.0f"%(*r,*p,(p[0]-660)*5.7576,(p[1]-490)*5.7576))
print("triangulation p.11 x p.42 of the upper screws")
G=[(4.546,1.267),(4.875,1.286),(5.040,1.289),(5.210,1.290),(5.378,1.290),(5.547,1.293),(5.571,1.294),(5.715,1.288),(5.864,1.281),(6.009,1.275)]
g42=[B.proj(B.cam,[a,-.676,z])[0] for a,z in G]
use=[(720 if False else 736.8,566.8),(771.2,565.7),(787.8,565.4),(804,565.4),(820.7,565.2)]
for g,u2 in zip(G,g42):
    # nearest screw of p.11 by arm
    best=None
    for u in S:
        y=.67; q=A.aty(u,-y)
        if best is None or abs(q[0]-g[0])<best[0]: best=(abs(q[0]-g[0]),u)
    p,m=tri(best[1],u2); print("   p42 %.3f/%.3f  p11 %s -> arm %.3f y %.3f z %.3f miss %.0f mm"%(*g,best[1],*p,1000*m))
