import numpy as np, importlib.util, io, contextlib
s=importlib.util.spec_from_file_location("fit","fit.py"); f=importlib.util.module_from_spec(s)
with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(f)
fit=f.fit; M=f.M; S=0.01296; G=1598
print("fin top rows",[(y,int(M[y,1655:1690].sum())) for y in range(496,504)])
print("wheel bottoms rows",[(y,int(M[y,1810:1830].sum())) for y in range(826,836)],[(y,int(M[y,1660:1680].sum())) for y in range(826,840)])
print("prop circle bottom",[(y,int(M[y,1640:1700].sum())) for y in range(805,812)])
print("dims span row", [(y,int(M[y,1170:2170].sum())) for y in range(905,915)])
r=np.nonzero(M[911,1165:2170])[0]; print("span ends", 1165+r.min(),1165+r.max())
cols=[(x,int(M[660:915,x].sum())) for x in list(range(1168,1178))+list(range(2158,2168))]; print(cols)
Z0=499.5+4.355/S
print("ground row", Z0)
C=(1172.5+2163.5)/2
def fr(p): return ((p[0]-C)*S,(Z0-p[1])*S)
def rep(name,p,q,tol=1.3):
    a,b,v,n,r=fit(p,q,tol);A=fr(a);B=fr(b)
    print("%-28s n=%3d rms=%.2f (y %+.3f z %.3f)->(y %+.3f z %.3f) slope %.2f"%(name,n,r,A[0],A[1],B[0],B[1],np.degrees(np.arctan2(B[1]-A[1],B[0]-A[0]))))
R=lambda x,y:(x+G,y)
rep("stab upper right",R(112,654),R(255,640)); rep("stab mid right",R(118,661),R(250,646)); rep("stab lower right",R(120,665),R(262,648))
rep("stab upper left",(1480,639),(1625,653)); rep("stab lower left",(1480,648),(1620,664))
rep("wing upper right",R(135,740),R(330,722)); rep("wing upper2",R(150,742),R(330,725)); rep("wing lower",R(145,762),R(330,739)); rep("wing lower2",R(140,758),R(330,736))
for y in range(498,646,8):
    r=np.nonzero(M[y,1645:1700])[0]+1645; print(y,"z %.3f"%((Z0-y-.5)*S),["%+.3f"%((v+.5-C)*S) for v in r])
print("---- body")
for y in range(646,772,6):
    r=np.nonzero(M[y,1590:1760])[0]+1590; print(y,"z %.3f"%((Z0-y-.5)*S),["%+.3f"%((v+.5-C)*S) for v in r])
