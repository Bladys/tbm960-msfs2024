import numpy as np
from PIL import Image
C="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
def load(p):
    a=np.array(Image.open(C+p).convert('L')).astype(float); return np.clip((a-90)/165.,0,1)
A=load('src_guide900_p30.png'); B=load('src_guide900_p31.png')
# vue de face : p31 (demi vue droite), extremite du winglet et axe de symetrie
b=B>.5
print('taille face',B.shape)
# trait vertical de cote de l envergure (x max long trait vertical)
col=b[660:920].sum(0); xs=np.argsort(col)[-6:]; print('colonnes les plus pleines',sorted([(int(x),int(col[x])) for x in xs]))
# axe : cercles et helice
for y in range(596,612,2):
    r=np.where(b[y,:200])[0]; print('y',y,r[:14])
# symetrie de l avant : largeur du fuselage a plusieurs hauteurs
for y in (655,660,665,670,675,700,705,710,715,720,725,730):
    r=np.where(b[y,0:140])[0]; print(y,r)
