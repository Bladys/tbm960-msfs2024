import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, json, vue
from avion import noeud, trs
from gltf_np import Modele
m=Modele(vue.MODELES+'/TBM960_TRAIN_LOD0.gltf'); g=json.load(open(vue.MODELES+'/TBM960_TRAIN_LOD0.gltf',encoding='utf-8')); n=[x for x in g['nodes'] if 'CALES' in x.get('name','')]; print(n)
for t in (6.67,9.0,10.0,10.958,11.24,12.0,13.33):
    R=noeud('TBM960_TRAIN','TRAIN_ROUE',{'TRAIN_AVANT':t})[:3,3]/.0254; A=noeud('TBM960_TRAIN','TRAIN_COULISSANT',{'TRAIN_AVANT':t})@trs((0,-.3820,.0648)); o=A[:3,3]/.0254; s='t %.3f essieu a %.3f y %.3f contact (6.40) %.3f | ancien : origine y %.3f a %.3f tangage %.2f'%(t,R[2],R[1],R[1]-6.40,o[1],o[2],np.degrees(np.arctan2(A[1,2],A[2,2])))
    try: B=noeud('TBM960_TRAIN','CALES_POINT',{'TRAIN_AVANT':t}); b=B[:3,3]/.0254; s+=' | CALES_POINT : y %.3f a %.3f tangage %.2f ; ecart au contact y %+.3f a %+.3f'%(b[1],b[2],np.degrees(np.arctan2(B[1,2],B[2,2])),b[1]-(R[1]-6.40),b[2]-R[2])
    except Exception as e: s+=' | CALES_POINT absent '+repr(e)[:60]
    print(s)
