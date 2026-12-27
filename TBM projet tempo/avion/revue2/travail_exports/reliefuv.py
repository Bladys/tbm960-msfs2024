# ce que la derive d'UV change vraiment : couleur et relief lus au niveau 1 contre le niveau 0, au meme point, sur les faces exterieures
from gl import *
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
from scipy.spatial import cKDTree
import os
TX=r'C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\avion\revue2\texture'
if not os.path.isdir(TX): TX=r'C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\avion\projet\texture'
rs=np.random.RandomState(4)
def ech(p,n):
    P,I,U=p['P'].astype(float),p['I'],p['uv'].astype(float);c=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);a=np.linalg.norm(c,axis=1)/2;k=rs.choice(len(I),n,p=a/a.sum());q=rs.rand(n,2);s=np.sqrt(q[:,0]);w=np.stack([1-s,s*(1-q[:,1]),s*q[:,1]],1);return np.einsum('kj,kjd->kd',w,P[I[k]]),np.einsum('kj,kjd->kd',w,U[I[k]]),c[k]/(2*a[k][:,None]),a.sum()
IM={}
def lit(nom,U):
    if nom not in IM: im=Image.open(os.path.join(TX,nom)).convert('RGB').reduce(4);IM[nom]=np.asarray(im,float)
    A=IM[nom];h,w=A.shape[:2];return A[np.clip((U[:,1]%1*h).astype(int),0,h-1),np.clip((U[:,0]%1*w).astype(int),0,w-1)]
for nd,mat,fic in (('QUEUE_DIRECTION_MESH','TBM960_EMPENNAGE','EMPENNAGE'),('QUEUE_PROFONDEUR_G_MESH','TBM960_EMPENNAGE','EMPENNAGE'),('FUSELAGE_MESH','TBM960_FUSELAGE_AR','FUSELAGE_AR'),('FUSELAGE_MESH','TBM960_FUSELAGE_AV','FUSELAGE_AV')):
    p0=[p for p in G('FUSELAGE',0).prims({}) if p['noeud']==nd and p['mat']==mat]
    for l in (1,2):
        p1=[p for p in G('FUSELAGE',l).prims({}) if p['noeud'].split('_L%d'%l)[0]==nd and p['mat']==mat]
        if not p0 or not p1: print(nd,l,'introuvable');continue
        A=[ech(p,900000//len(p0)) for p in p0];P0,U0,N0=[np.concatenate([x[i] for x in A]) for i in range(3)];T=cKDTree(np.c_[P0,N0*.05]);B=[ech(p,30000//len(p1)) for p in p1];P1,U1,N1=[np.concatenate([x[i] for x in B]) for i in range(3)];S=sum(x[3] for x in B)
        d,i=T.query(np.c_[P1,N1*.05]);bon=d<.02;e=np.linalg.norm(U0[i]-U1,axis=1)
        dc=abs(lit('TBM960_%s_ALBD.png'%fic,U0[i])-lit('TBM960_%s_ALBD.png'%fic,U1)).max(1);dn=abs(lit('TBM960_%s_NORM.png'%fic,U0[i])-lit('TBM960_%s_NORM.png'%fic,U1))[:,:2].max(1);dr=abs(lit('TBM960_%s_COMP.png'%fic,U0[i])-lit('TBM960_%s_COMP.png'%fic,U1)).max(1)
        f=lambda m:'%.0f'%((m&bon).mean()*S*1e4);print(nd,mat,'LOD',l,'surface %.2f m2'%S,'; UV deplacee > .012 :',f(e>.012),'cm2, dont couleur changee >40/255 :',f((e>.012)&(dc>40)),', relief >20/255 :',f((e>.012)&(dn>20)),', brillance/occlusion >40/255 :',f((e>.012)&(dr>40)),'cm2 ; toute la surface : couleur',f(dc>40),'relief',f(dn>20),'brillance',f(dr>40),flush=True)
        if l==1 and 'DIRECTION' in nd:
            m=(e>.012)&bon;c=P1[m]*39.37;print('   ou : normale |x| mediane %.2f, z p5..p95'%np.median(abs(N1[m,0])),np.round(np.percentile(c[:,2],(5,95))),'part a |nx|>.8 : %.0f %%'%(100*(abs(N1[m,0])>.8).mean()),'; ecart UV typique',np.round(np.median(U1[m]-U0[i][m],0),3),np.round(np.percentile(U1[m]-U0[i][m],(5,95),0),3).tolist())
