import json,os,numpy as np
M='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/model/'
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
LODS={'HELICE':5,'CAPOT':5,'MOTEUR':6,'TRAIN':5,'FUSELAGE':5}
def qmat(q):
    x,y,z,w=np.asarray(q,float)/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class G:
    def __init__(s,nom,lod=None,chemin=None):
        f=(chemin or M)+('TBM960_%s_LOD%d'%(nom,lod) if lod is not None else nom)+'.gltf'
        s.nom=nom;s.lod=lod
        s.g=json.load(open(f,encoding='utf8'))
        s.b=open(os.path.join(os.path.dirname(f),s.g['buffers'][0]['uri']),'rb').read()
        s.N=s.g['nodes'];s.par={}
        for i,n in enumerate(s.N):
            for c in n.get('children',[]): s.par[c]=i
        s.idx={n['name']:i for i,n in enumerate(s.N)}
        s.anims={a['name']:a for a in s.g.get('animations',[])}
    def acc(s,i):
        a=s.g['accessors'][i];n=NC[a['type']];t=CT[a['componentType']]
        if 'bufferView' not in a: return np.zeros((a['count'],n),t)
        bv=s.g['bufferViews'][a['bufferView']];o=bv.get('byteOffset',0)+a.get('byteOffset',0)
        st=bv.get('byteStride')
        if st and st!=n*np.dtype(t).itemsize:
            r=np.frombuffer(s.b,np.uint8,count=st*(a['count']-1)+n*np.dtype(t).itemsize,offset=o)
            v=np.lib.stride_tricks.as_strided(r,(a['count'],n*np.dtype(t).itemsize),(st,1)).copy().view(t).reshape(a['count'],n)
        else: v=np.frombuffer(s.b,t,count=a['count']*n,offset=o).reshape(a['count'],n)
        if a.get('normalized'):
            v=v.astype(np.float32)/np.iinfo(t).max
        return v
    def duree(s,nom):
        a=s.anims[nom];return max(float(s.acc(x['input'])[-1,0]) for x in a['samplers'])
    def trs(s,pose):
        """pose: dict anim-> fraction 0..1 (de la duree) ; renvoie dict noeud->(T,R,S)"""
        out={}
        for i,n in enumerate(s.N):
            out[i]=[np.array(n.get('translation',[0,0,0]),float),np.array(n.get('rotation',[0,0,0,1]),float),np.array(n.get('scale',[1,1,1]),float)]
        for nom,f in pose.items():
            if nom not in s.anims: continue
            a=s.anims[nom];D=s.duree(nom);t=f*D
            for c in a['channels']:
                sm=a['samplers'][c['sampler']];ti=s.acc(sm['input'])[:,0].astype(float);v=s.acc(sm['output']).astype(float)
                nd=c['target']['node'];p=c['target']['path']
                if p not in('translation','rotation','scale'): continue
                k=int(np.clip(np.searchsorted(ti,t,side='right')-1,0,len(ti)-1));k2=min(k+1,len(ti)-1)
                u=0 if k2==k else np.clip((t-ti[k])/(ti[k2]-ti[k]),0,1)
                if sm.get('interpolation')=='STEP': u=0
                if p=='rotation':
                    q0,q1=v[k],v[k2]
                    d=q0@q1
                    if d<0:q1=-q1;d=-d
                    if d>0.9995: q=q0+(q1-q0)*u
                    else:
                        th=np.arccos(np.clip(d,-1,1));q=(np.sin((1-u)*th)*q0+np.sin(u*th)*q1)/np.sin(th)
                    out[nd][1]=q/np.linalg.norm(q)
                elif p=='translation': out[nd][0]=v[k]+(v[k2]-v[k])*u
                else: out[nd][2]=v[k]+(v[k2]-v[k])*u
        return out
    def monde(s,pose={}):
        t=s.trs(pose);W={}
        def loc(i):
            n=s.N[i]
            if 'matrix' in n: return np.array(n['matrix'],float).reshape(4,4).T
            T,R,S=t[i];m=np.eye(4);m[:3,:3]=qmat(R)*S;m[:3,3]=T;return m
        def w(i):
            if i not in W: W[i]=(w(s.par[i]) if i in s.par else np.eye(4))@loc(i)
            return W[i]
        for i in range(len(s.N)): w(i)
        return W
    def prims(s,pose={},mesh_ok=lambda n:True):
        W=s.monde(pose);R=[]
        for i,n in enumerate(s.N):
            if 'mesh' not in n or not mesh_ok(n['name']): continue
            for pr in s.g['meshes'][n['mesh']]['primitives']:
                A=pr['attributes'];P=s.acc(A['POSITION']).astype(np.float64);Nn=s.acc(A['NORMAL']).astype(np.float64)
                uv=s.acc(A['TEXCOORD_0']).astype(np.float32) if 'TEXCOORD_0' in A else np.zeros((len(P),2),np.float32)
                I=s.acc(pr['indices'])[:,0].astype(np.int64).reshape(-1,3)
                if 'skin' in n:
                    sk=s.g['skins'][n['skin']];ib=s.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
                    J=np.stack([W[j]@ib[k] for k,j in enumerate(sk['joints'])])
                    jo=s.acc(A['JOINTS_0']).astype(int);we=s.acc(A['WEIGHTS_0']).astype(float)
                    m=np.einsum('vk,vkij->vij',we,J[jo])
                    P=np.einsum('vij,vj->vi',m[:,:3,:3],P)+m[:,:3,3];Nn=np.einsum('vij,vj->vi',m[:,:3,:3],Nn)
                else:
                    m=W[i];P=P@m[:3,:3].T+m[:3,3];Nn=Nn@np.linalg.inv(m[:3,:3])
                Nn/=np.maximum(np.linalg.norm(Nn,axis=1,keepdims=True),1e-12)
                R.append(dict(noeud=n['name'],i=i,mat=s.g['materials'][pr['material']]['name'] if 'material' in pr else None,P=P,N=Nn,uv=uv,I=I,attr=list(A)))
        return R
