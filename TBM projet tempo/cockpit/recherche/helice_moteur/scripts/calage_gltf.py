# Mesure le calage reel des pales du modele a la station 30 pouces (coupe exacte des triangles), pour plusieurs images de PROPELLER_PITCH.
import json, sys, os
import numpy as np
p = sys.argv[1]
d = json.load(open(p, encoding='utf-8'))
buf = open(os.path.join(os.path.dirname(p), d['buffers'][0]['uri']), 'rb').read()
CT = {5120:('i1',1),5121:('u1',1),5122:('i2',2),5123:('u2',2),5125:('u4',4),5126:('f4',4)}
NC = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def acc(i):
    a = d['accessors'][i]; bv = d['bufferViews'][a['bufferView']]
    off = bv.get('byteOffset',0)+a.get('byteOffset',0)
    t,s = CT[a['componentType']]; n = NC[a['type']]
    st = bv.get('byteStride', s*n)
    if st == s*n:
        r = np.frombuffer(buf, dtype='<'+t, count=a['count']*n, offset=off).reshape(a['count'], n)
    else:
        raw = np.frombuffer(buf, dtype='u1', count=st*(a['count']-1)+s*n, offset=off)
        idx = np.arange(a['count'])[:,None]*st + np.arange(s*n)[None,:]
        r = raw[idx].copy().view('<'+t).reshape(a['count'], n)
    r = r.astype('f8')
    if a.get('normalized'):
        r = r/ {5121:255.,5123:65535.,5120:127.,5122:32767.}[a['componentType']]
    return r
nodes = d['nodes']
def qm(q):
    x,y,z,w = q
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
par = {c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
an = d['animations'][0]
tracks = {}
for c in an['channels']:
    s = an['samplers'][c['sampler']]
    tracks.setdefault(c['target']['node'],{})[c['target']['path']] = (acc(s['input'])[:,0], acc(s['output']))
def loc(i, f):
    n = nodes[i]; t = np.array(n.get('translation',[0,0,0.])); r = np.array(n.get('rotation',[0,0,0,1.])); s = np.array(n.get('scale',[1,1,1.]))
    if f is not None:
        for k,(tt,v) in tracks.get(i,{}).items():
            tq = f/30.0
            val = np.array([np.interp(tq, tt, v[:,c]) for c in range(v.shape[1])])
            if k=='rotation': r = val/np.linalg.norm(val)
            elif k=='translation': t = val
    M = np.eye(4); M[:3,:3] = qm(r)*s; M[:3,3] = t
    return M
def glob(i,f):
    M = loc(i,f)
    while i in par:
        i = par[i]; M = loc(i,f) @ M
    return M
R = 30*0.0254
for nd in [k for k,n in enumerate(nodes) if 'skin' in n]:
    n = nodes[nd]; sk = d['skins'][n['skin']]; ibm = acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    J = sk['joints']; k1 = [k for k,j in enumerate(J) if nodes[j]['name'].endswith('PALE_1')][0]; j1 = J[k1]
    q = d['meshes'][n['mesh']]['primitives'][0]; at = q['attributes']
    P = acc(at['POSITION']); W = acc(at['WEIGHTS_0']); JJ = acc(at['JOINTS_0']).astype(int); T = acc(q['indices']).astype(int).reshape(-1,3)
    dom = JJ[np.arange(len(P)), W.argmax(1)]; w1 = np.where(JJ==k1, W, 0).sum(1)
    L = (np.c_[P, np.ones(len(P))] @ ibm[k1].T)[:,:3]
    ok = (w1[T]>0.99).all(1)
    # axe long de la pale : direction de plus grande etendue en repere local
    et = np.ptp(L[w1>0.99], axis=0); ax = int(et.argmax()); sg = 1 if abs(L[w1>0.99][:,ax].max())>abs(L[w1>0.99][:,ax].min()) else -1
    org = nodes[j1]['translation']; r0 = float(np.hypot(org[0], org[2]))  # rayon du pied de pale (repere HEL_FIXE, plan x-z)
    print('SKIN', n['name'], 'etendue locale', et.round(4), 'axe', 'xyz'[ax], sg, 'rayon origine pale', round(r0,4))
    st = r0 + sg*L[:,ax]
    seg = []
    for tri in T[ok]:
        a = st[tri]-R
        if a.min()>0 or a.max()<0: continue
        for i,j in ((0,1),(1,2),(2,0)):
            if a[i]*a[j]<0:
                k = a[i]/(a[i]-a[j]); seg.append(L[tri[i]]*(1-k)+L[tri[j]]*k)
    S = np.array(seg); print('points de coupe', len(S))
    for f in [0, 3.9, 10, 25, 45, 60, 70.5, 80, 90, 95, 99.3, 100, 110, 120, 180, 270, 350, 360]:
        M = glob(j1,f); X = np.c_[S,np.ones(len(S))] @ M.T
        o = M[:3,3]; rad = M[:3,:3][:,ax]*sg; rad = rad/np.linalg.norm(rad)
        tan = np.cross([0,0,1.], rad); tan/=np.linalg.norm(tan)
        u = X[:,:3]@tan; v = X[:,2]
        c = np.c_[u-u.mean(), v-v.mean()]
        D = np.hypot(c[:,None,0]-c[None,:,0], c[:,None,1]-c[None,:,1]); a,b = np.unravel_index(D.argmax(), D.shape)
        e = c[b]-c[a]; ang = (np.degrees(np.arctan2(e[1],e[0]))+90)%180-90
        print('image %6.1f  beta demande %7.1f  angle corde/plan de rotation %7.2f  corde %.1f mm  axe pale (%.3f %.3f %.3f)' % (f, 90-f, ang, D.max()*1000, *rad))
