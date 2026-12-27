import sys; sys.path.insert(0,'.')
from superpose import PHO, P0, proj
import numpy as np
A=np.array([-172.5,-170.9,-167,-163,-159,-155,-152.5,-150.5,-149,-147]); Y=np.array([33.18,33.15,33.08,32.95,32.72,32.40,32.19,32.095,32.08,32.09]); f,cam,w=PHO["01"]; print(f,w)
for a in (-164.5,-158,-157,-156,-155,-154,-153,-152,-151.4,-150,-149.6,-146):
    y=float(np.interp(a,A,Y)); uv,z=proj(cam,np.array([[0,y,a],[8.27,y-.3,a],[-8.27,y-.3,a],[7.3,y-.5,a],[-7.3,y-.5,a],[3.35,y,a],[-3.35,y,a]])); print(a,y,np.round(uv,0).tolist())
