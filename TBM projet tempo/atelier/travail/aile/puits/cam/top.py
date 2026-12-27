import numpy as np
from PIL import Image
im=Image.open(r"H:\TBM 980\TBM 960\TBM projet tempo\ailes\recherche\photos_videos\officiel_tbm960_dessus_v1.png")
a=np.asarray(im)[:,:,3]
print(a.shape)
m=a>128
ys,xs=np.nonzero(m)
print('bbox',xs.min(),xs.max(),ys.min(),ys.max())
# orientation: find widths
W=xs.max()-xs.min()+1; H=ys.max()-ys.min()+1
print(W,H,W/H, 12.833/10.736, 10.736/12.833)
im2=im.convert('RGB').resize((im.width//3,im.height//3)); im2.save(r"H:\TBM 980\TBM 960\TBM projet tempo\ailes\recherche\train_puits\vues\rendu_dessus_reduit.jpg",quality=90)
