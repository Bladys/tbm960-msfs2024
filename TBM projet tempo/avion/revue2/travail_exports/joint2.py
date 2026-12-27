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
import sys
for l in (0,1,2,3):
    cap=[p for p in G('CAPOT',l).prims(F) if p['mat']=='TBM960_CAPOT']
    fus=[p for p in G('FUSELAGE',l).prims({}) if p['noeud'] in('FUSELAGE_MESH',) and p['mat']=='TBM960_FUSELAGE_AV']
    # ne garder que les triangles qui coupent la zone du joint
    def zone(P): 
        r=[]
        for p in P:
            z=p['P'][:,2][p['I']];k=(z.max(1)>-1.95)&(z.min(1)<-1.80)
            if k.any(): r.append(dict(p,I=p['I'][k]))
        return r
    cap,fus=zone(cap),zone(fus)
    print('=== LOD',l,'capot',sum(len(p['I']) for p in cap),'tri ; fuselage AV',sum(len(p['I']) for p in fus))
    for ain in (-72.6,-72.9,-73.2,-73.5,-73.8,-74.0):
        L=[]
        for deg in range(-130,131,2):
            rc,_=ray(cap,np.radians(deg),ain/39.37);rf,_=ray(fus,np.radians(deg),ain/39.37);L.append((deg,rc,rf))
        L=np.array(L);d=(L[:,1]-L[:,2])*1000
        ok=np.isfinite(d)
        if ok.sum()==0: print(ain,'pas de recouvrement ; capot',np.isfinite(L[:,1]).sum(),'fus',np.isfinite(L[:,2]).sum());continue
        print('a=%.1f  angles avec les deux %d ; capot - feuillure en mm : min %.2f  med %.2f  max %.2f ; feuillure devant (<0) %d ; |d|<0,5 mm %d ; angles devant %s'%(ain,ok.sum(),np.nanmin(d),np.nanmedian(d),np.nanmax(d),(d[ok]<0).sum(),(np.abs(d[ok])<.5).sum(),[int(x) for x in L[ok&(np.nan_to_num(d,nan=1)<0),0]][:40]))
