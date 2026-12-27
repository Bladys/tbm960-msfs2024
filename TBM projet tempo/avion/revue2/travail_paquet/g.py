import json,os,numpy as np
IN=0.0254
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class G:
    def __init__(s,p):
        s.p=p; s.g=json.load(open(p,encoding='utf-8')); s.d=os.path.dirname(p); s.b={}
        g=s.g; s.par={}
        for i,n in enumerate(g['nodes']):
            for c in n.get('children',[]): s.par[c]=i
        s.nom={n.get('name'):i for i,n in enumerate(g['nodes'])}
    def buf(s,i):
        if i not in s.b: s.b[i]=open(os.path.join(s.d,s.g['buffers'][i]['uri']),'rb').read()
        return s.b[i]
    def acc(s,i,norm=True):
        a=s.g['accessors'][i]; bv=s.g['bufferViews'][a['bufferView']]; dt=np.dtype(CT[a['componentType']]); nc=NC[a['type']]
        off=bv.get('byteOffset',0)+a.get('byteOffset',0); st=bv.get('byteStride') or dt.itemsize*nc
        raw=s.buf(bv['buffer']); n=a['count']
        if st==dt.itemsize*nc: x=np.frombuffer(raw,dt,n*nc,off).reshape(n,nc)
        else:
            x=np.ndarray((n,nc),dt,raw,off,(st,dt.itemsize)).copy()
        x=x.astype(float) if norm or dt==np.float32 else x
        if a.get('normalized') and norm:
            m={np.int8:127.,np.uint8:255.,np.int16:32767.,np.uint16:65535.}[CT[a['componentType']]]
            x=np.maximum(x/m,-1)
        return x
    def loc(s,i,ov=None):
        n=s.g['nodes'][i]; ov=(ov or {}).get(i,{})
        if 'matrix' in n and not ov: return np.array(n['matrix'],float).reshape(4,4).T
        t=np.array(ov.get('translation',n.get('translation',[0,0,0])),float); q=np.array(ov.get('rotation',n.get('rotation',[0,0,0,1])),float); sc=np.array(ov.get('scale',n.get('scale',[1,1,1])),float)
        x,y,z,w=q/np.linalg.norm(q)
        R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
        M=np.eye(4); M[:3,:3]=R*sc; M[:3,3]=t; return M
    def monde(s,i,ov=None):
        M=s.loc(i,ov)
        while i in s.par: i=s.par[i]; M=s.loc(i,ov)@M
        return M
    def anim(s,nom,f):
        """f en 0..1 de la duree"""
        ov={}
        for a in s.g['animations']:
            if a['name']!=nom: continue
            for ch in a['channels']:
                sa=a['samplers'][ch['sampler']]; t=s.acc(sa['input']).ravel(); v=s.acc(sa['output']); T=f*s.duree(nom)
                k=np.searchsorted(t,T,side='right')-1; k=min(max(k,0),len(t)-1)
                if k==len(t)-1: x=v[-1]
                else:
                    u=(T-t[k])/(t[k+1]-t[k]); a0,b0=v[k],v[k+1]
                    if ch['target']['path']=='rotation' and np.dot(a0,b0)<0: b0=-b0
                    x=a0*(1-u)+b0*u
                    if ch['target']['path']=='rotation': x=x/np.linalg.norm(x)
                ov.setdefault(ch['target']['node'],{})[ch['target']['path']]=x
        return ov
    def duree(s,nom):
        return max(s.acc(sa['input']).max() for a in s.g['animations'] if a['name']==nom for sa in a['samplers'])
    def pts(s,i,ov=None,prims=False):
        n=s.g['nodes'][i]
        if 'mesh' not in n: return np.zeros((0,3))
        M=s.monde(i,ov); L=[]
        for p in s.g['meshes'][n['mesh']]['primitives']:
            x=s.acc(p['attributes']['POSITION'])[:, :3]
            # plage ASOBO_primitive
            e=p.get('extras',{}).get('ASOBO_primitive')
            if e:
                bv=e.get('BaseVertexIndex',0); si=e.get('StartIndex',0); pc=e.get('PrimitiveCount')
                idx=s.acc(p['indices'],False).ravel().astype(int)
                if pc is not None: idx=idx[si:si+3*pc]
                x=x[bv+np.unique(idx)]
            else:
                idx=np.unique(s.acc(p['indices'],False).ravel().astype(int)); x=x[idx]
            y=(M[:3,:3]@x.T).T+M[:3,3]
            L.append((y,s.g['materials'][p['material']]['name']))
        return L if prims else np.vstack([a for a,_ in L])
    def desc(s,i):
        L=[i]
        for c in s.g['nodes'][i].get('children',[]): L+=s.desc(c)
        return L
SRC=os.path.dirname(os.path.abspath(__file__))+"/../paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/"
CMP=os.path.dirname(os.path.abspath(__file__))+"/../paquet/Packages/rays-aircraft-tbm960-nez/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/"
