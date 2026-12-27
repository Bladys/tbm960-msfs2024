from m_global import *
from m_global2 import ligne_
eg=lambda p:p["vp"]
for b in (1.3,1.6,1.9,2.11,2.4): ligne_("bc=%.2f, vc=vp"%b,dict(bc=b,vc=eg))
for xf in (.66,.80,.90,1.0,1.1): ligne_("xf=%.2f, vc=vp"%xf,dict(xf=xf,vc=eg))
for vf in (.14,.18,.22,.26): ligne_("vf=%.2f, vc=vp"%vf,dict(vf=vf,vc=eg))
c,z,r=cale(dict(vc=eg)); print("detail"); [print("  ",k,np.round(v*np.sqrt(len(v)),1)) for k,v in r.items()]
