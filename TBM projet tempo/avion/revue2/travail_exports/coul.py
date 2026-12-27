# taches de couleur : pixels dont la texture change de plus de .2 entre le niveau 0 et le niveau k, sur plus de 2 pixels d epaisseur
import sys,json
from gl import *;from rast import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
F={k:0.0 for k in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE','CAPOT_PORTE_G','CAPOT_PORTE_D')};F.update(TRAIN_AVANT=0.84,TRAIN_AVANT_DIRECTION=0.0,GOUVERNE_DIRECTION=0.5,GOUVERNE_PROFONDEUR=0.5,COMPENSATEUR_DIRECTION=0.5,COMPENSATEUR_PROFONDEUR=0.5)
O=json.load(open('bl_objets.json'))['objs'];z=np.load('bl_ouv0.npz');B=np.stack([z['P'][:,0],z['P'][:,2],-z['P'][:,1]],1);K=z['K'];T=cKDTree(B)
def nom(pt,n=3):
    d,i=T.query(pt,30);vu=[]
    for a,b in zip(d,i):
        s=O[K[b]]['nom']
        if s not in vu: vu.append(s)
        if len(vu)>=n: break
    return vu
mods=sys.argv[2].split(',');l=int(sys.argv[1])
def P(l):
    r=[]
    for m in mods: r+=[p for p in G(m,l).prims(F,lambda n:not n.startswith(('GPU_CABLE','ROUE_FLOUE','ROUE_COLL','ENTOURAGE','MOTEUR_AV','MOTEUR_GEN','MOTEUR_ARR','MOTEUR_FAI','ARBRE','BOUCHON'))) if p['mat'] not in('TBM960_ETIQUETTES','Registration_Number','TBM960_HUBLOTS','TBM960_PARE_BRISE')]
    return r
D=60.0;WW,HH=1700,720;c0=np.array([0,0.35,-5.9]) if 'FUSELAGE' in mods else np.array([0,-0.4,-1.5]);larg=10.8 if 'FUSELAGE' in mods else 2.6
VUES={'gauche':((1,0,0),(0,1,0)),'droite':((-1,0,0),(0,1,0)),'dessus':((0,1,0),(1,0,0)),'dessous':((0,-1,0),(1,0,0))}
fv=2*np.degrees(np.arctan(larg/2*HH/WW/D));pas=larg/WW;A,Bk=P(0),P(l);oa=np.cumsum([0]+[len(p['I']) for p in A])
def f(a): a=np.asarray(a); return a/255. if a.dtype==np.uint8 else np.clip(a,0,1)
for v,(d,up) in VUES.items():
    d=np.array(d,float);c=cam(c0+d*D,c0,fv,WW,HH,up);ia,Ta,Za,Pa=rendre(A,c);ib,Tb,Zb,Pb=rendre(Bk,c);ia,ib=f(ia)[...,:3],f(ib)[...,:3]
    m=(np.abs(ia-ib).max(2)>.18)&(Ta>=0)&(Tb>=0)&(np.abs(Za-Zb)<.05);m=nd.binary_opening(m,np.ones((3,3)));L,n=nd.label(nd.binary_dilation(m,iterations=2));
    if not n: print('LOD',l,v,'aucune tache');continue
    ai=nd.sum(m,L,range(1,n+1))*pas*pas*1e4
    for k in np.argsort(-ai)[:8]:
        if ai[k]<8: break
        yy,xx=np.nonzero(m&(L==k+1));q=len(yy)//2;y,x=yy[q],xx[q];t=Ta[y,x];p=A[Pa[t]];tr=p['P'][p['I'][t-oa[Pa[t]]]];s=(m&(L==k+1))
        print('LOD',l,v,'%5.0f cm2'%ai[k],'%d x %d cm'%((xx.max()-xx.min()+1)*pas*100,(yy.max()-yy.min()+1)*pas*100),p['noeud'],p['mat'],'in',np.round(tr.mean(0)*39.37,0),'couleur',np.round(ia[s].mean(0),2),'->',np.round(ib[s].mean(0),2),nom(tr.mean(0)),flush=True)
