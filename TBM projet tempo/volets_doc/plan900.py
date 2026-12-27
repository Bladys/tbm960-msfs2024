import numpy as np
from PIL import Image
C="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
for f in ('cal900.npy','lignes900.npy'):
    a=np.load(C+f,allow_pickle=True); print(f,a)
B=np.array(Image.open(C+'src_guide900_p31.png').convert('L')).astype(float); I=np.clip((B-90)/165.,0,1)
print(B.shape, B.min(), B.max())
im=Image.open(C+'src_guide900_p31.png').convert('L'); im.resize((im.width*2,im.height*2),Image.LANCZOS).save('volets_doc/p31x2.png')
