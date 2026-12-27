"""Contour de notre avion vu de dessus, tire de nos propres modeles exportes (lecture seule) : pour la page Airplane."""
import json, numpy as np, os, sys
from PIL import Image, ImageDraw
M='H:/TBM 980/TBM 960/model/'
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def lit(f):
    g=json.load(open(M+f,encoding='utf8')); b=[np.fromfile(M+x['uri'],np.uint8) for x in g['buffers']]
    def acc(i):
        a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; t=np.dtype(CT[a['componentType']]); n=NC[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride',0) or t.itemsize*n
        r=np.frombuffer(b[v['buffer']].tobytes(),np.uint8); idx=(np.arange(a['count'])[:,None]*s+o+np.arange(t.itemsize*n)); d=r[idx].tobytes(); return np.frombuffer(d,t).reshape(-1,n)
    out=[]
    def mat(n):
        if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
        T=np.eye(4); T[:3,3]=n.get('translation',[0,0,0]); x,y,z,w=n.get('rotation',[0,0,0,1]); R=np.eye(4)
        R[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]; S=np.diag(list(n.get('scale',[1,1,1]))+[1]); return T@R@S
    def va(i,P):
        n=g['nodes'][i]; W=P@mat(n)
        if 'mesh' in n:
            for p in g['meshes'][n['mesh']]['primitives']:
                v=acc(p['attributes']['POSITION']); a=g['accessors'][p['attributes']['POSITION']]
                if v.dtype!=np.float32: v=v.astype(float)/np.iinfo(v.dtype).max
                v=v[:,:3].astype(float); ind=acc(p['indices'])[:,0].astype(int) if 'indices' in p else np.arange(len(v)); e=p.get('extras',{}).get('ASOBO_primitive')
                if e: s=e.get('StartIndex',0); c=e.get('PrimitiveCount',len(ind)//3)*3; bv=e.get('BaseVertexIndex',0); ind=ind[s:s+c]+bv
                h=np.c_[v,np.ones(len(v))]@W.T; out.append((n.get('name',''),h[:,:3],ind.reshape(-1,3)))
        for c in n.get('children',[]): va(c,W)
    for i in g['scenes'][g.get('scene',0)]['nodes']: va(i,np.eye(4))
    return out
if __name__=='__main__':
    for f in sys.argv[1:]:
        o=lit(f); A=np.concatenate([x[1] for x in o]); print(f,len(o),A.min(0).round(3),A.max(0).round(3),[x[0] for x in o][:12])
