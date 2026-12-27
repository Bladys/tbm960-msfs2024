# ecart radial entre la peau du capot (bord arriere) et la feuillure noire du fuselage, tout autour, par niveau et dans l'assemblage Blender
from gl import *;import json
F={k:0.0 for k in('CAPOT_PORTE_G','CAPOT_PORTE_D')}
Y0=3.0/39.37
def ray(prs,th,a):
    """premier point touche en venant de l'exterieur, dans le plan z=a (m), direction th (rad, 0=haut) : rayon max ; renvoie r par triangle coupe"""
    o=np.array([0,Y0,a]);d=np.array([np.sin(th),np.cos(th),0.0]);r=np.nan;who=None
    for p in prs:
        A=p['P'][p['I'][:,0]];B=p['P'][p['I'][:,1]];C=p['P'][p['I'][:,2]]
        e1=B-A;e2=C-A;h=np.cross(d,e2);det=np.einsum('ij,ij->i',e1,h);ok=np.abs(det)>1e-14
        with np.errstate(all='ignore'):
            f=1/det;s=o-A;u=f*np.einsum('ij,ij->i',s,h);q=np.cross(s,e1);v=f*(q@d);t=f*np.einsum('ij,ij->i',e2,q)
        m=ok&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(t>0.1)
        if m.any():
            k=np.argmax(np.where(m,t,-1));
            if not (r>=t[k]): r=t[k];who=p['mat']
    return r,who
