import sys,json
from gl import *
from scipy.spatial import cKDTree
IN=39.37007874
info=json.load(open('bl_objets.json'));O=info['objs']
def echant(prims,dens=60000,rs=np.random.RandomState(0)):
    """points denses sur les surfaces exportees : dens points par m2 + tous les sommets"""
    out=[]
    for p in prims:
        P,I=p['P'],p['I'];a,b,c=P[I[:,0]],P[I[:,1]],P[I[:,2]];ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
        n=np.maximum((ar*dens).astype(int),0);k=np.repeat(np.arange(len(I)),n);r=rs.rand(len(k),2);s=np.sqrt(r[:,:1]);t=r[:,1:]
        out.append(P);out.append(((1-s)*a[k]+s*(1-t)*b[k]+s*t*c[k]))
    return np.concatenate(out)
def pose_expo(nom):
    f={}
    if nom.startswith('ouv'):
        v=int(nom[3:])/100
        f={k:v for k in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE','CAPOT_PORTE_G','CAPOT_PORTE_D','MOTEUR_BOUCHON_HUILE')}
        f.update(TRAIN_AVANT=0.5,TRAIN_AVANT_DIRECTION=0.0,TRAIN_AVANT_ROUE=0.0,GOUVERNE_DIRECTION=0.5,GOUVERNE_PROFONDEUR=0.5,COMPENSATEUR_DIRECTION=0.5,COMPENSATEUR_PROFONDEUR=0.5)
    elif nom.startswith('train'):
        f=dict(TRAIN_AVANT=int(nom[5:])/200,TRAIN_AVANT_DIRECTION=0.0,TRAIN_AVANT_ROUE=0.0)
        f.update({k:0.0 for k in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE','CAPOT_PORTE_G','CAPOT_PORTE_D','MOTEUR_BOUCHON_HUILE')});f.update(GOUVERNE_DIRECTION=0.5,GOUVERNE_PROFONDEUR=0.5,COMPENSATEUR_DIRECTION=0.5,COMPENSATEUR_PROFONDEUR=0.5)
    return f
if __name__=='__main__':
    nom=sys.argv[1]
    z=np.load('bl_%s.npz'%nom);P=z['P'].astype(float);K=z['K']
    Q=np.stack([P[:,0],P[:,2],-P[:,1]],1)
    if nom=='ouv0': print('boite assemblage (pouces)',(Q.min(0)*IN).round(1),(Q.max(0)*IN).round(1))
    pr=[]
    for m in LODS:
        if m=='HELICE': continue
        pr+=G(m,0).prims(pose_expo(nom),lambda n:not n.startswith(('ROUE_FLOUE','ROUE_COLL')))
    E=echant(pr);T=cKDTree(E);d,_=T.query(Q,workers=8)
    res=[]
    HORS={'HELICE','CONE','MECANISME','INTERNE','PALES','PRESENTATION'}
    for k in np.unique(K):
        if set(O[k]['col'])&HORS: continue
        s=K==k;o=O[k];dd=d[s]
        if (dd>0.004).mean()>0.03 or np.percentile(dd,95)>0.006: res.append((np.median(dd)*1000,np.percentile(dd,95)*1000,100*(dd>0.004).mean(),o['nom'],o['col'],o['vis'],round(o['aire'],4),(Q[s].mean(0)*IN).round(1).tolist()))
    res.sort(reverse=True)
    print('==',nom,'points',len(Q),'exportes',len(E),'; objets ecartes :',len(res))
    for r in res[:400]: print('   med %.1f mm p95 %.1f mm hors %.0f%% %s %s vis=%s aire %.4f m2 en %s'%r)
