import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import apercu as A, construire as K, numpy as np
K.finitions(); N=K.siege()
e=lambda x,y,z:tuple((np.array((x,y,z))-np.array([12.3,0,-140]))*25.4)
A.planche(N,[(e(-6,14,-104),e(11.5,-4,-133),2.3),(e(12.3,60,-132),e(12.3,0,-132.5),2.6),(e(30,8,-112),e(12.5,-6,-133),2.3)],"ap_assise.jpg",L=690,H=760)
