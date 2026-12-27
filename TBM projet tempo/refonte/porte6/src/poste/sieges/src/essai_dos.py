import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import apercu as A, construire as K, numpy as np
K.finitions(); N=K.siege()
e=lambda x,y,z:tuple((np.array((x,y,z))-np.array([12.3,0,-140]))*25.4)
A.planche(N,[(e(-4,24,-176),e(12.3,6,-146),1.9),(e(2,22,-139),e(6.5,16.5,-148),2.6),(e(26,20,-165),e(16.5,10,-148),2.2)],"ap_dos.jpg",L=690,H=760)
