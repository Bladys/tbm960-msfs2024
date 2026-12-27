import sys
sys.dont_write_bytecode=True
sys.path.insert(0,sys.argv[1])
from vecteur import *
R=sys.argv[1]+'/ref/'; ANG=math.radians(-44.5); c,s=math.cos(ANG),math.sin(ANG)
def installe(L,z=0.0):
    out=[]
    for q in L:
        u,v=q[:,0],q[:,1]+math.sqrt(2)*z; out.append(np.stack([u*c-v*s,u*s+v*c],1))
    return out
if __name__=='__main__':
    L=traits('frein_corps')
    image(installe(L,0),(-5,5,-4.6,5.2),165,R+'inst_z0.png')
    image(installe(L,-.9),(-5,5,-5.2,4.6),165,R+'inst_z09.png')
