# k71.py : largeur du cône au joint du bout d'après RIAT et D-FBNV
import numpy as np
from sansblender import E
from k39 import cam,J,SRC,Image
from k59 import ray,demi
print({n:(np.round(J[n]["pos"],1).tolist(),J[n]["w"]) for n in ("ri","ds","nx")})
for n,L in (("ri",{"joint haut":(5130,2222),"joint milieu":(5134,2236),"vis/joint bas":(5138,2250),"contour au joint":(5141,2262),"contour -380":(5077,2282),"contour -370":(4966,2321),"contour -392":(5210,2234)}),("ds",{"joint haut":(418,1082),"joint milieu":(415,1090),"joint bas":(411,1097),"contour au joint":(405,1107),"contour -380":(462,1127),"contour -392":(375,1093)})):
    k=Image.open("../../recherche/empennage/photos/"+SRC[n]).size[0]/J[n]["w"]
    for nom,uv in L.items():
        o,d=ray(n,(uv[0]/k,uv[1]/k)); s="%s %-18s"%(n,nom)
        for a0 in (-370,-380,-385.5,-386,-386.5,-392): t=(a0-o[2])/d[2]; q=o+t*d; s+=" | %.1f: %.2f %.2f (%.2f)"%(a0,q[0],q[1],demi(q[1],a0))
        print(s)
