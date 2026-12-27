import sys
from gl import *;from rast import *
FERME={k:0.0 for k in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE','CAPOT_PORTE_G','CAPOT_PORTE_D')};FERME.update(TRAIN_AVANT=0.84,TRAIN_AVANT_DIRECTION=0.0,GOUVERNE_DIRECTION=0.5,GOUVERNE_PROFONDEUR=0.5,COMPENSATEUR_DIRECTION=0.5,COMPENSATEUR_PROFONDEUR=0.5)
lod=int(sys.argv[1]);mode=sys.argv[2]
SANS=('GPU_CABLE','PROP_','CONE_','ROUE_FLOUE','ROUE_COLL')
if mode=='ferme': SANS+=('ENTOURAGE','MOTEUR_AV','MOTEUR_GEN','MOTEUR_ARR','MOTEUR_FAI','MOTEUR_ENS','ARBRE','BOUCHON','TAMIS')
else: FERME.update(CAPOT_PORTE_G=1.0,CAPOT_PORTE_D=1.0,PORTE_CABINE=1.0,PORTE_PILOTE=1.0,PORTE_COFFRE=1.0,TRAPPE_GPU=1.0)
pr=[]
for m in ('CAPOT','FUSELAGE','TRAIN','MOTEUR'):
    for p in G(m,min(lod,LODS[m]-1)).prims(FERME,lambda n:not n.startswith(SANS)): p['modele']=m;pr.append(p)
VUES=[((3,0.5,-1.2),(0,-0.1,-1.6)),((-3,0.5,-1.2),(0,-0.1,-1.6)),((1.2,-2.4,-0.4),(0,-0.3,-1.6)),((-1.2,-2.4,-3.0),(0,-0.3,-2.0)),((0.6,2.6,-1.0),(0,0.1,-1.7)),((3.2,0.6,-4.8),(0,0.1,-4.8)),((-3.2,0.6,-4.8),(0,0.1,-4.8)),((3,1.5,-10.5),(0,0.6,-9.2)),((-3,1.5,-10.5),(0,0.6,-9.2)),((1.5,-2.6,-6.0),(0,-0.2,-6.0)),((0,2.6,-6.0),(0,0.3,-6.01)),((0.29,0.64,-3.43),(0.1,0.35,-2.4)),((0.0,0.6,-6.3),(0,0.3,-4.0))]
from collections import Counter
tot=Counter();ex={}
for iv,(e,t) in enumerate(VUES):
    c=cam(e,t,60,1000,700,(0,1,0) if abs(t[0]-e[0])+abs(t[2]-e[2])>0.3 else (1,0,0))
    im,T1,Z1,Pi=rendre(pr,c,mode='id',verre=False)
    # 2e passe : meme scene sans le triangle visible, sommets avances de rien : on cherche une autre surface a moins de 0,6 mm
    # on eteint par primitive visible : pour chaque primitive visible, profondeur du reste
    vis=np.unique(Pi[T1[T1>=0]])
    op=[k for k in range(len(pr))]
    # profondeur par modele et par noeud : rendu de chaque groupe de noeuds
    zz={}
    for k in vis:
        m=(T1>=0);sel=np.zeros_like(T1,bool);sel[m]=Pi[T1[m]]==k
        if sel.sum()<20: continue
        zz[k]=sel
    # rendu individuel des primitives visibles ou proches
    Zs={}
    for k in range(len(pr)):
        if pr[k]['mat'] in('TBM960_ETIQUETTES','Registration_Number','TBM960_HUBLOTS','TBM960_PARE_BRISE','TBM960_GLACE_FEUX','TBM960_GLACE_PHARE'): continue
        i2,T2,Z2,_=rendre([pr[k]],c,mode='id',verre=False);Zs[k]=Z2
    ks=list(Zs)
    for a in range(len(ks)):
        for b in range(a+1,len(ks)):
            A,B=Zs[ks[a]],Zs[ks[b]];f=np.isfinite(A)&np.isfinite(B)
            if not f.any(): continue
            q=f&(np.abs(np.where(f,A,0)-np.where(f,B,0))<0.0006)&(np.minimum(np.where(f,A,1e9),np.where(f,B,1e9))<=Z1+0.0006)
            n=int(q.sum())
            if n>25:
                key=('%s.%s.%s'%(pr[ks[a]]['modele'],pr[ks[a]]['noeud'],pr[ks[a]]['mat']),'%s.%s.%s'%(pr[ks[b]]['modele'],pr[ks[b]]['noeud'],pr[ks[b]]['mat']))
                yy,xx=np.nonzero(q);tot[key]+=n
                if key not in ex or ex[key][0]<n: ex[key]=(n,iv,int(np.median(xx)),int(np.median(yy)))
print('LOD',lod,mode)
for k,v in tot.most_common(30): print('%6d px  %s / %s   max vue %d vers (%d,%d) %d px'%(v,*k,ex[k][1],ex[k][2],ex[k][3],ex[k][0]))
