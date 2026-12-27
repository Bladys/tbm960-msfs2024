from gl import *
import json
from scipy.spatial import cKDTree
from compare import echant
O=json.load(open('bl_objets.json'))['objs'];z=np.load('bl_gouv.npz');Q=np.stack([z['P'][:,0],z['P'][:,2],-z['P'][:,1]],1).astype(float);K=z['K']
base=dict(TRAIN_AVANT=1.0,TRAIN_AVANT_DIRECTION=0.0,GOUVERNE_DIRECTION=0.5,GOUVERNE_PROFONDEUR=0.5,COMPENSATEUR_DIRECTION=0.5,COMPENSATEUR_PROFONDEUR=0.5)
for k in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE'): base[k]=0.0
def test(mod,noms,cle,vals,nf,**fixe):
    ix=[k for k,o in enumerate(O) if o['nom'] in noms];s=np.isin(K,ix);r=[]
    for v in vals:
        p=dict(base,**fixe);p[cle]=v;T=cKDTree(echant(G(mod,0).prims(p,lambda n:n.startswith(nf))));d,_=T.query(Q[s]);r.append((round(float(np.median(d)*1000),1),round(float(np.percentile(d,95)*1000),1),round(v,4)))
    print(cle,noms,'mediane mm, p95, valeur :',sorted(r)[:4],flush=True);return sorted(r)[0][2]
gd=test('FUSELAGE',('QUEUE_DIRECTION_GOUVERNE',),'GOUVERNE_DIRECTION',(.5,.7857,.1154,.2143,.8846),('QUEUE_DIRECTION',))
gp=test('FUSELAGE',('QUEUE_PROFONDEUR_GAUCHE',),'GOUVERNE_PROFONDEUR',(.5,0.0,.6667,1.0,.3333),('QUEUE_PROFONDEUR_G',))
test('FUSELAGE',('QUEUE_TAB_DIRECTION',),'COMPENSATEUR_DIRECTION',(.5,.6852,.7632,.3148,.2368),('QUEUE_TAB_DIR',),GOUVERNE_DIRECTION=gd)
test('FUSELAGE',('QUEUE_TAB_GAUCHE',),'COMPENSATEUR_PROFONDEUR',(.5,.6667,.625,.3333,.375),('QUEUE_TAB_PROF_G',),GOUVERNE_PROFONDEUR=gp)
test('FUSELAGE',('QUEUE_TAB_DROITE',),'COMPENSATEUR_PROFONDEUR',(.5,.6667,.625,.3333,.375),('QUEUE_TAB_PROF_D',),GOUVERNE_PROFONDEUR=gp)
test('TRAIN',('BAS_FOURCHE','ROUE_PNEU','BAS_COMPAS_BAS'),'TRAIN_AVANT_DIRECTION',(0.0,20/360,340/360),('TRAIN_','ROUE_DETAIL'))
# sens : ou va le bord de fuite dans l'export
for c,v in (('GOUVERNE_DIRECTION',1.0),('GOUVERNE_DIRECTION',0.0),('GOUVERNE_PROFONDEUR',1.0),('GOUVERNE_PROFONDEUR',0.0)):
    n='QUEUE_DIRECTION_MESH' if 'DIR' in c else 'QUEUE_PROFONDEUR_G_MESH';p=[q for q in G('FUSELAGE',0).prims(dict(base,**{c:v}),lambda x:x==n)][0]['P'];p0=[q for q in G('FUSELAGE',0).prims(base,lambda x:x==n)][0]['P'];i=np.argmin(p0[:,2]);print(c,v,'bord de fuite deplace de (x gauche, y haut) m',np.round((p[i]-p0[i])[:2],3))
for v in (20/360,):
    p=[q for q in G('TRAIN',0).prims(dict(base,TRAIN_AVANT_DIRECTION=v),lambda x:x=='ROUE_DETAIL')][0]['P'];p0=[q for q in G('TRAIN',0).prims(base,lambda x:x=='ROUE_DETAIL')][0]['P'];i=np.argmax(p0[:,2]);print('TRAIN_AVANT_DIRECTION +20 deg : avant du pneu deplace de x =',round(float((p[i]-p0[i])[0]),3),'(+ = gauche avion)')
