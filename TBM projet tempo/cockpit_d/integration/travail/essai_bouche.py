import sys,json,glob,numpy as np; sys.path[:0]=['outils','../socle']; import porte, gltf_ecrit, morceaux as MO, cabine, lieux
J='travail/essai_bouche'; print('possible',porte.bouche_possible(J)); print('retires',porte.retire(J,("POR_013","GAU_034","GAU_034_CADRE"))); porte.axe_seul(J); print('suit',porte.suit(J+'/model')); print('assoit',porte.assoit(J)); print('encore',porte.assoit(J))
for f in sorted(glob.glob(J+'/model/*LOD*.gltf')):
    d=gltf_ecrit.Doc(f); N={n['name']:n for n in d.j['nodes']}; t=MO.positions(d); print(f[-9:-5],[k for k in N if k.startswith(('POR_','GAU_034'))],'mesh' in N.get('POR_013',{}),t.get('GAU_034'),[a['name'] for a in d.j.get('animations',[]) if a['name'].startswith(('POR','GAU_034'))])
cabine.BOUCHE=porte.bouche_possible(J); print(cabine.BOUCHE)
for q in range(5):
    b=cabine.tout(q,cabine.SRC+'model','travail/essai_bouche/cab',False); print(q,{k:v for k,v in b['noeuds'].items() if 'buse' in k},[cabine.verifie(q,cabine.SRC+'model','travail/essai_bouche/cab',m)[:5] for m in b['modeles']])

import croquis as C, shutil
C.MOD='travail/essai_bouche/vue/'; import os; os.makedirs(C.MOD,exist_ok=True)
for m,o in (('FUSELAGE','travail/essai_bouche/cab'),('COCKPIT',J+'/model')):
    for x in ('gltf','bin'): shutil.copyfile('%s/TBM960_%s_LOD0.%s'%(o,m,x),C.MOD+'TBM960_%s_LOD0.%s'%(m,x))
L=[q for q in C.charge(['FUSELAGE','COCKPIT'],set()) if q[0] in ('PORTE_PILOTE_MESH','GAU_034','PP_LEVIER_INT_MESH','PP_BOUTON_MESH','VITRE_PILOTE')]
C.tire(L,np.array((18.,9.,-126.5)),np.array((22.2,5.6,-119.)),.55,700,600,'bouche_neuve.jpg'); C.tire(L,np.array((12.6,22.3,-142.5)),np.array((22.5,6.,-124.)),.35,900,600,'bouche_du_siege.jpg')
