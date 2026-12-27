import numpy as np
from ri1 import load
from ri2 import zlow, LE, TE, hit
e=load("cam_ekz")
class B: pass
b=B(); b.ray=e.ray; b.cam=e.cam; b.proj=e.proj
print('px per m: arm',np.round(e.proj(e.cam,[[5.6,-1,1]])[0]-e.proj(e.cam,[[4.6,-1,1]])[0],1),' outboard on skin L',np.round(e.proj(e.cam,[[5.1,-1.5,1.06]])[0]-e.proj(e.cam,[[5.1,-.5,.94]])[0],1),' R',np.round(e.proj(e.cam,[[5.1,1.5,1.06]])[0]-e.proj(e.cam,[[5.1,.5,.94]])[0],1))
L=[("crescent fwd tip",(431,334.5)),("crescent outer 1",(432.5,338)),("crescent outer 2",(436,341.5)),("crescent outer 3",(441,344.5)),("crescent outer 4",(447,346.3)),("crescent outer 5",(453,346.5)),("crescent aft tip",(457.5,345)),
   ("crescent inner fwd",(432.5,335)),("crescent inner mid",(444,339.5)),("crescent inner aft",(456,344.3)),
   ("ring fwd 1",(431.2,332)),("ring fwd 2",(433.5,329.5)),("ring fwd 3",(438,327.7)),("ring fwd 4",(442,326.8)),("dark dash",(450,325.6)),("dark dash end",(453.5,325.3)),
   ("aft arc 1",(471,336)),("aft arc 2",(472.5,333)),("aft arc 3",(475.5,331.5)),("aft arc 4",(479,331.8)),
   ("drain near root",(414,333.4))]
print("LEFT wing")
for n,uv in L:
    q=hit(b,uv); a,y=q[0],-q[1]; print("  %-20s arm %.3f |y| %.3f   a %.1f x %.1f"%(n,a,y,43.25-a/.0254,y/.0254))
R=[("crescent fwd tip",(366,381.2)),("crescent aft tip",(397,389.6)),("crescent inboard edge mid",(382,383)),("crescent outboard edge mid",(381,385.6)),("crescent inboard 1",(374,381.3)),("crescent outboard 1",(373,383)),("crescent inboard 2",(390,386)),("crescent outboard 2",(389,388.2)),
   ("ring fwd 1",(361,381.2)),("ring fwd 2",(358.5,383.5)),("ring fwd 3",(357.5,385.5)),("ring fwd 4",(359,388)),("ring fwd 5",(362,389.3)),
   ("drain near root",(356,374.4)),("dark dash",(348,395.2)),("drain outboard",(356,408.4))]
print("RIGHT wing")
for n,uv in R:
    q=hit(b,uv,side=1); a,y=q[0],q[1]; print("  %-28s arm %.3f |y| %.3f   a %.1f x %.1f"%(n,a,y,43.25-a/.0254,-y/.0254))
