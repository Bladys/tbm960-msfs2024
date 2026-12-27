# k61.py : section du joint du bout (plan a = -386) vue séparément par chaque photo de N2PD
import numpy as np
from sansblender import E
from k39 import cam,J
from k59 import ray,demi,B
Q=[(3426.2,1308.6),(3428.0,1315.9),(3430.0,1322.2),(3432.1,1329.5),(3433.9,1334.9),(3435.6,1336.3),(3445.3,1345.4),(3450.0,1346.6),(3458.9,1348.7)]
for a0 in (-385.5,-386.0,-386.5):
    print("plan",a0)
    for n,L in (("bl",B),("p2",Q)):
        s=n+" :"
        for uv in L: o,d=ray(n,uv); t=(a0-o[2])/d[2]; q=o+t*d; s+=" (%.2f,%.2f)"%(q[0],q[1])
        print(s)
# contour bas dans p2 : rayons au droit de x=-2.6 et x=0
C=[(3380+x/11.04,1270+(y-893.6)/11.04) for x,y in ((221,1978),(331,1938),(442,1902),(552,1868),(700,1832),(800,1805),(900,1772),(1000,1735),(1100,1700),(1215,1655),(1320,1610))]
for uv in C:
    o,d=ray("p2",uv); s="contour p2 (%.1f,%.1f)"%uv
    for x in (-2.6,-1.5,0): t=(x-o[0])/d[0]; q=o+t*d; s+=" | x %.1f : y %.2f a %.2f (bas modele %.2f)"%(x,q[1],q[2],E._CB(q[2]))
    print(s)
