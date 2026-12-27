# Corde, calage local et epaisseur de la pale du modele a plusieurs stations (coupe exacte des triangles), image 60 = beta 30 deg.
import sys, re
src = open(sys.argv[2], encoding='utf-8').read().split("R = 30*0.0254")[0]
sys.argv = [sys.argv[0], sys.argv[1]]
exec(src)
nd = [k for k,n in enumerate(nodes) if 'skin' in n][0]
n = nodes[nd]; sk = d['skins'][n['skin']]; ibm = acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
J = sk['joints']; k1 = [k for k,j in enumerate(J) if nodes[j]['name'].endswith('PALE_1')][0]; j1 = J[k1]
q = d['meshes'][n['mesh']]['primitives'][0]; at = q['attributes']
P = acc(at['POSITION']); W = acc(at['WEIGHTS_0']); JJ = acc(at['JOINTS_0']).astype(int); T = acc(q['indices']).astype(int).reshape(-1,3)
w1 = np.where(JJ==k1, W, 0).sum(1)
L = (np.c_[P, np.ones(len(P))] @ ibm[k1].T)[:,:3]
ok = (w1[T]>0.99).all(1)
et = np.ptp(L[w1>0.99], axis=0); ax = int(et.argmax()); sg = 1 if abs(L[w1>0.99][:,ax].max())>abs(L[w1>0.99][:,ax].min()) else -1
org = nodes[j1]['translation']; r0 = float(np.hypot(org[0], org[2])); st = r0 + sg*L[:,ax]
print('noeud', n['name'], 'rayon max', round(st[w1>0.99].max()/0.0254,2), 'in')
print('station_in ; corde_mm ; calage_local_deg (beta30=30) ; epaisseur_mm ; ep/corde')
for sta in [9,12,15,18,21,24,27,30,33,36,39,42,44,45]:
    R = sta*0.0254; seg = []
    for tri in T[ok]:
        a = st[tri]-R
        if a.min()>0 or a.max()<0: continue
        for i,j in ((0,1),(1,2),(2,0)):
            if a[i]*a[j]<0:
                k = a[i]/(a[i]-a[j]); seg.append(L[tri[i]]*(1-k)+L[tri[j]]*k)
    if len(seg)<10: print(sta,'rien'); continue
    Sg = np.array(seg); M = glob(j1,60.0); X = np.c_[Sg,np.ones(len(Sg))] @ M.T
    rad = M[:3,:3][:,ax]*sg; rad = rad/np.linalg.norm(rad); tan = np.cross([0,0,1.], rad); tan/=np.linalg.norm(tan)
    c = np.c_[X[:,:3]@tan, X[:,2]]; c = c-c.mean(0)
    if len(c)>1500: c = c[::len(c)//1500+1]
    D = np.hypot(c[:,None,0]-c[None,:,0], c[:,None,1]-c[None,:,1]); a,b = np.unravel_index(D.argmax(), D.shape)
    e = c[b]-c[a]; ch = D.max(); e/=ch; ang = (np.degrees(np.arctan2(e[1],e[0]))+90)%180-90
    nrm = c@np.array([-e[1],e[0]]); ep = np.ptp(nrm)
    print('%5.1f ; %6.1f ; %7.2f ; %5.1f ; %.3f' % (sta, ch*1000, ang, ep*1000, ep/ch))
