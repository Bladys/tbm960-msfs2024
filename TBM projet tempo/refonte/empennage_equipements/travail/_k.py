import sys; sys.dont_write_bytecode=True; sys.path[:0]=[sys.argv[2]+"/factice",sys.argv[1]]
import numpy as np, pieces_fus_empennage as E, surface_fuselage as S
a=np.r_[np.arange(-345,-364,-3.),np.arange(-364,-404,-2.)]
P=E.coque_lisse(np.full(len(a),np.pi),a); y=P[:,1]
print(np.c_[a[1:],y[1:],np.diff(y)/-np.diff(a),E._CB(np.minimum(a[1:],-363.6))].round(3))
b,h=E.BOUD_BAS,E.BOUD_HAUT; print(b,h,E.BOUT_BAS)
for y in (45,48.45,60,80,90,93.3,95.15,96): print(y,E.ba_derive(y),E.BOUDIN_AR(y),(E.ba_derive(y)-E.BOUDIN_AR(y))*.728)
