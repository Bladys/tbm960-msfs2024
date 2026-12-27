import numpy as np
from gl import *
z=np.load('blend/anim.npz',allow_pickle=False);noms=[str(x) for x in z['noms']];ix={n:i for i,n in enumerate(noms)};par=[str(x) for x in z['parent']]
A=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]]);Ai=np.linalg.inv(A);IN=.0254
def al(n): return n
TR={'AXE_'+k:v for k,v in dict(AMORT_CORPS='TRAIN_AMORT_CORPS',AMORT_TIGE='TRAIN_AMORT_TIGE',ARBRE_PORTES='TRAIN_ARBRE_PORTES',BIELLE_DIRECTION='TRAIN_BIELLE_DIRECTION',BIELLE_LIAISON='TRAIN_BIELLE_LIAISON',BIELLE_PORTE_D='TRAIN_BIELLE_PORTE_D',BIELLE_PORTE_G='TRAIN_BIELLE_PORTE_G',BIELLE_RESSORT='TRAIN_BIELLE_RESSORT',COMPAS_BAS='TRAIN_COMPAS_BAS',COMPAS_HAUT='TRAIN_COMPAS_HAUT',COULISSANT='TRAIN_COULISSANT',JAMBE='TRAIN_JAMBE',LEVIER_GALET_D='TRAIN_LEVIER_GALET_D',LEVIER_GALET_G='TRAIN_LEVIER_GALET_G',LEVIER_RELAIS='TRAIN_LEVIER_RELAIS',ROUE='TRAIN_ROUE',TOURNANT='TRAIN_TOURNANT',VERIN_CORPS='TRAIN_VERIN_CORPS',VERIN_TIGE='TRAIN_VERIN_TIGE').items()};TR.update(TRAIN_AXE_PORTE_G='TRAIN_PORTE_G',TRAIN_AXE_PORTE_D='TRAIN_PORTE_D')
import sys
NIV=int(sys.argv[1]) if len(sys.argv)>1 else 0
GG={n:G(n,NIV) for n in('FUSELAGE','CAPOT','MOTEUR','TRAIN','HELICE')}
F0={k:0.0 for k in ('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE','CAPOT_PORTE_G','CAPOT_PORTE_D','MOTEUR_BOUCHON_HUILE')};F0.update(GOUVERNE_DIRECTION=.5,GOUVERNE_PROFONDEUR=.5,COMPENSATEUR_DIRECTION=.5,COMPENSATEUR_PROFONDEUR=.5,TRAIN_AVANT=.5+.5*.6849315,TRAIN_AVANT_DIRECTION=0,PROPELLER_PITCH=70.5/360)
def frac(k,p):
    if k=='TRAIN': return dict(TRAIN_AVANT=p/200)
    if k=='AMORTISSEUR': return dict(TRAIN_AVANT=.5+p/200)
    if k=='BRAQUAGE': return dict(TRAIN_AVANT=.5,TRAIN_AVANT_DIRECTION=((-p)%360)/360)
    if k=='DIRECTION': return dict(GOUVERNE_DIRECTION=.5+(p/35 if p>0 else p/26)*.5)
    if k=='PROFONDEUR': return dict(GOUVERNE_PROFONDEUR=.5+(p/30 if p>0 else p/10)*.5)
    if k=='pas': return dict(PROPELLER_PITCH=(90-p)/360)
    return {dict(COFFRE_AVANT='PORTE_COFFRE',PRISE_DE_PARC='TRAPPE_GPU',PORTE_OXYGENE='TRAPPE_OXYGENE',PORTE_GAUCHE='CAPOT_PORTE_G',PORTE_DROITE='CAPOT_PORTE_D',BOUCHON_HUILE='MOTEUR_BOUCHON_HUILE').get(k,k):p/100}
cles=[c[2:] for c in z.files if c.startswith('M|')]
ref_b=z['M|PORTE_CABINE|0'];ref_g={n:g.monde(dict(F0)) for n,g in GG.items()}
pire={}
for c in cles:
    k,p=c.split('|');p=float(p)
    if k=='PROFONDEUR' and p<-10: continue
    po=dict(F0,**frac(k,p));Mb=z['M|'+c];mx=0;L=[]
    for gn,g in GG.items():
        Wg=g.monde(po)
        for n,i in ix.items():
            m=TR.get(n) or (n[4:] if n.startswith('AXE_') and n[4:] in g.idx else None)
            if m is None or m not in g.idx: continue
            j=g.idx[m]
            Db=A@Mb[i]@np.linalg.inv(ref_b[i])@Ai;Dg=Wg[j]@np.linalg.inv(ref_g[gn][j])
            # ecart sur 8 points a 15 pouces autour de l'axe
            o=ref_g[gn][j][:3,3];P=o+np.array([[a,b,d] for a in(-1,1) for b in(-1,1) for d in(-1,1)])*8*IN
            e=np.linalg.norm((P@Db[:3,:3].T+Db[:3,3])-(P@Dg[:3,:3].T+Dg[:3,3]),axis=1).max()/IN;L.append((e,m))
    L.sort(reverse=True)
    print('%-14s %6g : %3d noeuds, pire ecart %.3f po'%(k,p,len(L),L[0][0]),[(round(e,3),m) for e,m in L[:3] if e>.02])
