import numpy as np
from ri1 import load
from ri2 import zlow
b=load("cam_dt2"); e=load("cam_ekz"); n=load("cam_bn")
P=[(4.583,1.071),(4.579,1.494),(4.572,1.914),(5.015,2.372),(4.662,.817),(5.262,2.097)]
for nm,c in (("D-FBNV",b),("OE-EKZ",e),("N850BN",n)):
    for s,l in ((1,"R"),(-1,"L")):
        print(nm,l,[tuple(np.round(c.proj(c.cam,[[a,s*y,zlow(a,y)]])[0],0)) for a,y in P])
