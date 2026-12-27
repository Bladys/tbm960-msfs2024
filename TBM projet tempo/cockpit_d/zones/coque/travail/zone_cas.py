import sys; sys.dont_write_bytecode=True
import numpy as np, json
from cam import *
import haut, porte
from noyau import *
z=np.load("levre_porte.npz"); P=z["P"]; H=z["prof"]; w=unit(z["w"]); N=norm_peau(*sad(P)[:,:2].T)
def rang(k): return P+w*H[:,k:k+1]+N*H[:,k+0:k+1]*0+N*H[:,k,1:2] if False else P+w*H[:,k,0:1]+N*H[:,k,1:2]
L=[(rang(k)[np.r_[np.arange(1600),0]],c) for k,c in ((6,"orange"),(9,"red"),(4,"yellow"))]
import casquette as C
L+=[(C.LEV,"cyan"),(C.CON,"lime"),(C.BOR,"magenta")]
for k,(cadre) in dict(D=None,A=None,E=None).items():
    q=proj(k,np.array([[22.7,15,-115.0]]))[0]; print(k,q,photo(k).size)
    e={"D":420,"A":420,"E":420}[k]
    try: trace(k,L,900,"images/zc_%s.png"%k,(q[0]-e,q[1]-e,q[0]+e,q[1]+e),1); trace(k,[],900,"images/zc_%s_nu.png"%k,(q[0]-e,q[1]-e,q[0]+e,q[1]+e),1)
    except Exception as x: print(k,x)
