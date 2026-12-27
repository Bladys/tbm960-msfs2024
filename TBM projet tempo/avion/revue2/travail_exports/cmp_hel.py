from gl import *
import json
from scipy.spatial import cKDTree
from compare import echant
O=json.load(open('bl_objets.json'))['objs'];ix=[k for k,o in enumerate(O) if set(o['col'])&{'HELICE','CONE','MECANISME','PALES'}]
def R(ax,d):
    c,s=np.cos(np.radians(d)),np.sin(np.radians(d));return np.array([[1,0,0],[0,c,-s],[0,s,c]]) if ax=='x' else np.array([[c,0,s],[0,1,0],[-s,0,c]])
for pose,f in (('ouv0',70),('gouv',4)):
    z=np.load('bl_%s.npz'%pose);s=np.isin(z['K'],ix);P=z['P'][s].astype(float);K=z['K'][s];Q=np.stack([P[:,0],P[:,2],-P[:,1]],1)
    for D in (99,120,110,105,361,360):
        pr=G('HELICE',0).prims(dict(PROPELLER_PITCH=f/D),lambda n:n.startswith(('PROP_DETAIL','CONE_HELICE')))
        T=cKDTree(echant(pr));m=[]
        for a in (-3,3):
            for b in (-1,1):
                M=R('y',a)@R('x',b);d,_=T.query(Q@M);m.append((np.median(d)*1000,a,b))
        print(pose,D,min(m))
