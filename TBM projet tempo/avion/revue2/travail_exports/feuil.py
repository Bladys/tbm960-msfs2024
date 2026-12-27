# sommets de la feuillure (uv proches de 0.10-0.17, 0.055-0.075) au sommet du nez dans l'export LOD0
from gl import *
P=[p for p in G('FUSELAGE',0).prims({}) if p['noeud']=='FUSELAGE_MESH' and p['mat']=='TBM960_FUSELAGE_AV'][0]
C=[p for p in G('CAPOT',0).prims({}) if p['mat']=='TBM960_CAPOT']
v=P['P']*39.37;u=P['uv']
k=(np.abs(v[:,0])<1.0)&(v[:,2]>-75.6)&(v[:,2]<-72.5)&(v[:,1]>15)
o=np.lexsort((v[k][:,1],v[k][:,2]));print('fuselage, x ~0 : z, y (in), uv')
vus=set()
for a,b in zip(v[k][o],u[k][o]):
    t=(round(a[2],2),round(a[1],3));
    if t in vus: continue
    vus.add(t);print(np.round(a,3),np.round(b,4))
print('capot, x~0')
vus=set()
for p in C:
    v=p['P']*39.37;k=(np.abs(v[:,0])<1.5)&(v[:,2]<-72)&(v[:,1]>15)
    for a in sorted(map(tuple,np.round(v[k],3)),key=lambda t:(t[2],t[1])):
        t=(round(a[2],2),round(a[1],2));
        if t in vus: continue
        vus.add(t);print(p['noeud'],a)
