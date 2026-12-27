from gl import *
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
from scipy.spatial import cKDTree
import collections
from reliefuv_lib import ech,lit
P0s=G('FUSELAGE',0).prims({});P1s=G('FUSELAGE',1).prims({});rs=np.random.RandomState(4);C=collections.Counter();n1={}
for nd,mat,fic in (('QUEUE_DIRECTION_MESH','TBM960_EMPENNAGE','EMPENNAGE'),('FUSELAGE_MESH','TBM960_EMPENNAGE','EMPENNAGE'),('FUSELAGE_MESH','TBM960_FUSELAGE_AR','FUSELAGE_AR'),('FUSELAGE_MESH','TBM960_FUSELAGE_AV','FUSELAGE_AV'),('QUEUE_PROFONDEUR_G_MESH','TBM960_EMPENNAGE','EMPENNAGE'),('QUEUE_PROFONDEUR_D_MESH','TBM960_EMPENNAGE','EMPENNAGE')):
    p0=[p for p in P0s if p['noeud']==nd and p['mat']==mat];p1=[p for p in P1s if p['noeud'].split('_L1')[0]==nd and p['mat']==mat]
    A=[ech(p,1200000//len(p0)) for p in p0];P0,U0,N0=[np.concatenate([x[i] for x in A]) for i in range(3)];T=cKDTree(np.c_[P0,N0*.05]);B=[ech(p,60000//len(p1)) for p in p1];P1,U1,N1=[np.concatenate([x[i] for x in B]) for i in range(3)];S=sum(x[3] for x in B)
    d,i=T.query(np.c_[P1,N1*.05],k=6);c1=lit('TBM960_%s_ALBD.png'%fic,U1);dc=np.stack([abs(lit('TBM960_%s_ALBD.png'%fic,U0[i[:,k]])-c1).max(1) for k in range(6)],1).min(1);e=np.linalg.norm(U0[i]-U1[:,None],axis=2).min(1);m=(e>.012)&(dc>40)&(d[:,0]<.02);print(nd,mat,'couleur fausse a 40/255 pres (meilleur de 6 voisins) : %.0f cm2'%(m.mean()*S*1e4))
    g=np.round(P1[m]*39.37/8).astype(int);nn=np.round(N1[m]).astype(int);k=collections.Counter(map(tuple,np.c_[g,nn]))
    for a,b in k.most_common(5): print('    vers po',[int(8*x) for x in a[:3]],'normale',[int(x) for x in a[3:]],'%.0f cm2'%(b/len(P1)*S*1e4))
