import io, contextlib, numpy as np, importlib.util
from scipy.optimize import brentq
def load(n):
    s=importlib.util.spec_from_file_location(n,n+".py"); b=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
    return b
A=load("ba_g06")
R=np.array([(4.343,1.07),(4.352,1.111),(4.384,1.161),(4.423,1.192),(4.480,1.215),(4.545,1.235),(4.632,1.246),(4.721,1.250),(4.811,1.254),(4.902,1.244),(4.994,1.231),(5.088,1.216),(5.184,1.202),(5.257,1.190),(5.535,1.140),(5.627,1.115),(5.710,1.090),(5.791,1.067),(5.871,1.048),(5.949,1.025),(6.037,.999),(6.09,.985)])
def zw(a,y): return np.interp(a,R[:,0],R[:,1])+np.tan(np.radians(5.45))*(y-.757)
print("direction of view",np.round(A.rot(A.cam[3:6])[2],3))
def hit(u):
    z=1.2
    for _ in range(60): q=A.atz(u,z); z=.5*z+.5*zw(q[0],-q[1])
    return q
print("outer edge of the fairing on the wing (left), z from the root rib contour")
for x,y in ((325,600),(345,700),(390,800),(430,900),(462,1000),(500,1100),(535,1200),(570,1290),(605,1390),(640,1480),(672,1560),(690,1610)):
    u=(670+x/9.0909,400+y/9.0909); q=hit(u); print("   %.1f %.1f  arm %.3f |y| %.3f z %.3f"%(*u,q[0],-q[1],q[2]))
print("aft part, tail of the fairing: outline for assumed z")
for (x,y),z in (((740,1665),1.02),((800,1745),1.05),((870,1815),1.09),((960,1893),1.13)):
    u=(670+x/9.0909,400+y/9.0909); q=A.atz(u,z); print("   %.1f %.1f  z %.2f arm %.3f |y| %.3f"%(*u,z,q[0],-q[1]))
print("black patch of the left wing (wing skin height)")
for n,(x,y) in (("front inner",(300,635)),("front outer",(20,735)),("rear outer",(105,885)),("rear inner",(378,800))):
    u=(670+x/9.0909,400+y/9.0909); q=hit(u); print("   %-12s arm %.3f |y| %.3f z %.3f"%(n,q[0],-q[1],q[2]))
print("tail, from the overhead photo")
f=lambda X,Y:(730+X/5,640+Y/5)
for n,(X,Y),z in (("horn boot L corner front outer",(88,975),2.50),("horn boot L front inner",(135,950),2.49),("horn boot L rear inner",(150,985),2.49),("horn boot L rear outer",(97,1002),2.50),
   ("horn boot R front inner",(1693,350),2.49),("horn boot R front outer",(1755,330),2.50),("horn boot R rear outer",(1762,362),2.50),("horn boot R rear inner",(1710,382),2.49),
   ("horn line L front",(150,985),2.49),("horn line L rear",(205,1090),2.47),("horn line R front",(1710,382),2.49),("horn line R rear",(1748,480),2.47),
   ("mid hinge L start",(600,982),2.38),("mid hinge L end",(640,968),2.38),("mid hinge R start",(1340,702),2.38),("mid hinge R end",(1378,686),2.38),
   ("gap R inner",(1070,828),2.29),("gap L inner",(965,880),2.29),("elev TE L inner",(1035,1020),2.24),("elev TE R inner",(1140,960),2.24),("tail cone end L",(1062,1048),2.27),("tail cone end R",(1085,1040),2.27),
   ("tail cone at gap L",(962,860),2.36),("tail cone front L",(860,700),2.36)):
    q=A.atz(f(X,Y),z); print("   %-32s arm %.3f y %+.3f (z %.2f)"%(n,q[0],q[1],z))
