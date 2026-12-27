# eclats (matiere en avant de la surface du niveau 0) et trous (matiere en arriere), par niveau, six directions ; noms de pieces par l'assemblage Blender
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
SANS=('GPU_CABLE','ROUE_FLOUE','ROUE_COLL','ENTOURAGE','MOTEUR_AV','MOTEUR_GEN','MOTEUR_ARR','MOTEUR_FAI','MOTEUR_ENS','ARBRE','BOUCHON')
mods=sys.argv[2].split(',');l=int(sys.argv[1])
def P(l):
    r=[]
    for m in mods: r+=[p for p in G(m,l).prims(F,lambda n:not n.startswith(SANS)) if p['mat'] not in('TBM960_ETIQUETTES','Registration_Number')]
    return r
D=60.0;WW,HH=1500,640
c0=np.array([0,0.25,-5.9]) if 'FUSELAGE' in mods else np.array([0,0,-1.3])
larg=10.6 if 'FUSELAGE' in mods else 3.4
VUES={'gauche':((1,0,0),(0,1,0)),'droite':((-1,0,0),(0,1,0)),'dessus':((0,1,0),(1,0,0)),'dessous':((0,-1,0),(1,0,0)),'ga_haut':((.8,.6,0),(0,1,0)),'dr_haut':((-.8,.6,0),(0,1,0))}
fv=2*np.degrees(np.arctan(larg/2*HH/WW/D));pas=larg/WW
A,Bk=P(0),P(l);oa=np.cumsum([0]+[len(p['I']) for p in A]);ob=np.cumsum([0]+[len(p['I']) for p in Bk])
for v,(d,up) in VUES.items():
    d=np.array(d,float);d/=np.linalg.norm(d);c=cam(c0+d*D,c0,fv,WW,HH,up)
    _,Ta,Za,Pa=rendre(A,c,mode='id');_,Tb,Zb,Pb=rendre(Bk,c,mode='id')
    for typ,M in (('ECLAT',((Zb<Za-0.012)&(Tb>=0)&(Ta>=0))|((Ta<0)&(Tb>=0))),('TROU',(Zb>Za+0.03)&(Ta>=0))):
        L,n=nd.label(M);
        if n==0: continue
        aire=nd.sum(M,L,range(1,n+1))*pas*pas*1e4
        ordre=np.argsort(-aire)[:9]
        for k in ordre:
            if aire[k]<12: break
            m=L==k+1
            # epaisseur : un filet d'un pixel le long de la silhouette ne compte pas
            e=nd.distance_transform_edt(m).max()*pas*1000
            if e<11: continue
            yy,xx=np.nonzero(m);q=np.argmax(nd.distance_transform_edt(m)[yy,xx]);y,x=yy[q],xx[q]
            t=Tb[y,x]
            if t>=0:
                p=Bk[Pb[t]];tri=p['P'][p['I'][t-ob[Pb[t]]]];qui=p['noeud']+'.'+p['mat'].replace('TBM960_','')
            else: qui='CIEL';tri=None
            t0=Ta[y,x]
            if t0>=0: p0=A[Pa[t0]];tr0=p0['P'][p0['I'][t0-oa[Pa[t0]]]];qui0=p0['noeud']+'.'+p0['mat'].replace('TBM960_','')
            else: qui0='ciel';tr0=tri
            f=np.isfinite(Za)&np.isfinite(Zb)&m;ec=np.abs((Zb-Za)[f]).max()*1000 if f.any() else np.nan
            print('LOD%d %-7s %-5s %6.0f cm2 larg %3.0f mm ecart %4.0f mm : %s (au lieu de %s) a in %s pres de %s'%(l,v,typ,aire[k],2*e,ec,qui,qui0,np.round((tr0 if tr0 is not None else tri).mean(0)*39.37,0),nom((tri if (tri is not None and typ=='ECLAT') else tr0).mean(0))),flush=True)
