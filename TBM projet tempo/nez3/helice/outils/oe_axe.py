import sys; sys.path.insert(0,'.')
from axe2 import *
k='oeemh'; C=cam(k); az,el,r,d=reglage(C["pos"],(0,0,0),3000,3000); V=dict(vcam(az,el,r,(0,0,0),3000,3000)); V['f']=30*d
b=(980,1150,1880,1850); ech=2.0; G=np.asarray(redresse(k,V,b,ech,C)).astype(float); L=G.mean(2)
def lum(x,y): 
    from scipy.ndimage import map_coordinates
    return map_coordinates(L,[(np.asarray(y,float)-b[1])*ech-.5,(np.asarray(x,float)-b[0])*ech-.5],order=1)
