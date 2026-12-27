import numpy as np
from ri2 import zlow
import cine2
from cine2 import move, yp
v=cine2.v; q=v[:5]; p=v[5:8]
def pr(a,y,z): return "a %.1f x %.1f y %.1f"%(43.25-a/.0254,y/.0254,39.8203*z-.9306*a-58.68)
print("\nLOW DOOR (TBM 940/960): deployed -> closed")
LO=[("lower/inboard fwd corner",4.994,.190),("fwd edge 1",4.973,.235),("fwd edge 2",4.957,.290),("fwd extreme",4.956,.353),("fwd edge, goes behind leg door",4.966,.396),("lower/inboard aft corner (virtual)",5.418,.176),("aft edge 1",5.437,.233),("aft extreme",5.446,.280),("aft edge 2",5.443,.343),("aft edge 3",5.433,.398),("aft edge 4",5.415,.444),("aft concave corner",5.381,.488),("neck mid",5.371,.533),("neck top aft",5.365,.581),("neck top at leg door edge",5.333,.584),("screw pair 1",5.255,.334),("screw pair 2",5.119,.335),("screw pair 3",5.255,.262),("screw pair 4",5.121,.267)]
for n,a,z in LO:
    d=np.array([a,yp(a,z,p),z]); c=move(q,d)[0]
    print("  %-36s down arm %.3f |y| %.3f z %.3f (%s) -> up arm %.3f |y| %.3f z %.3f (%s) skin %.3f"%(n,*d,pr(*d),*c,pr(*c),zlow(c[0],max(c[1],.76))))
print("\nLEG DOOR closed (hinged on its outer edge, inner end at |y| = 2.005 - s cos 7deg), flush with the skin")
LD=[("outer edge aft",5.238,.004),("outer edge fwd",4.896,0),("fwd rounding 1",4.844,.020),("fwd extreme",4.822,.063),("fwd rounding 2",4.824,.105),("S start",4.845,.133),("S mid",4.926,.209),("S end",4.986,.261),("kink",5.005,.315),("fwd edge mid",4.978,.515),("inner fwd corner",4.947,.729),("inner mid",5.138,.729),("inner aft corner",5.319,.731),("aft edge",5.325,.550),("aft small step low",5.327,.350),("aft small step high",5.317,.333),("aft edge up",5.312,.161),("aft rounding",5.302,.069),("aft rounding 2",5.280,.028)]
P=[]
for n,a,s in LD:
    y=2.005-s*np.cos(np.radians(7)); z=zlow(a,y); P.append((a,y)); print("  %-22s arm %.3f |y| %.3f z %.3f | %s"%(n,a,y,z,pr(a,y,z)))
P=np.array(P)
def area(P): x,y=P[:,0],P[:,1]; return .5*abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))
print("leg door area about %.3f m2; bbox arm %.3f-%.3f |y| %.3f-%.3f"%(area(np.delete(P,11,0)),P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max()))
print("\nOPENING in the skin, mean of 850 left, 850 right, 940 right")
OP=[("trough fwd edge near pocket",[(4.950,1.291),(4.980,1.303),(4.964,1.294)]),("trough fwd edge mid",[(4.984,1.488),(4.988,1.457),(4.985,1.460)]),("trough fwd bend",[(5.015,1.688),(5.028,1.733)]),("S mid",[(4.940,1.789),(4.991,1.805)]),("S end",[(4.853,1.870),(4.863,1.938)]),("outboard fwd rounding",[(4.826,1.916),(4.851,1.992)]),("trough aft edge inboard",[(5.337,1.384),(5.339,1.326)]),("trough aft edge mid",[(5.358,1.572),(5.339,1.498)]),("trough aft edge outer",[(5.359,1.711),(5.351,1.898)]),("trough aft outboard end",[(5.386,2.040)])]
for n,l in OP:
    m=np.mean(l,0); z=zlow(*m); print("  %-30s arm %.3f |y| %.3f  spread %s mm | %s"%(n,*m,np.round(1000*(np.max(l,0)-np.min(l,0)),0),pr(*m,z)))
print("pocket circle centre",pr(5.067,1.035,zlow(5.067,1.035)),"r %.2f in"%(.253/.0254))
print("hinge axis of leg door",pr(5.06,2.05,1.155),"skin",pr(5.06,2.05,zlow(5.06,2.05)))
print("drain root",pr(4.662,.817,zlow(4.662,.817)),"drain out",pr(5.262,2.097,zlow(5.262,2.097)))
for n,a,y in (("round panel 1",4.583,1.071),("round panel 2",4.579,1.494),("round panel 3",4.572,1.914),("round panel aft row",5.015,2.372)): print(n,pr(a,y,zlow(a,y)))
D=dict(top_aft=(5.238,2.097,1.105),top_fwd=(4.896,2.097,1.110),fwd_ext=(4.822,2.101,1.047),kink=(5.005,2.120,.796),low_fwd=(4.947,2.151,.383),low_aft=(5.319,2.151,.381))
for k,t in D.items(): print("leg door down",k,pr(*t))
print("tyre low point in flight",pr(5.157,1.925,.073))
