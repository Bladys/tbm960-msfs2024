import numpy as np
from PIL import Image; from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
L="refonte/retours_copie6/lumiere/"; P="cockpit_d/integration/final/projet/texture/"
for n in ("CKP_COQUE","CKP_PLANCHE_A","CKP_PLANCHE_B","CKP_CONSOLE","CKP_VOLANTS","CKP_PLAFOND","CKP_SIEGES","TBM960_CABINE_PAROIS","TBM960_CABINE_MEUBLES","TBM960_PORTES_INT"):
    a=np.asarray(Image.open(P+n+"_COMP.png").convert("RGB"))[...,0].astype(np.int16)[::2,::2]; b=np.asarray(Image.open(L+"essai/final9/"+n+"_COMP.png").convert("RGB").resize((a.shape[1]*2,a.shape[0]*2)))[...,0].astype(np.int16)[::2,::2]
    u=(a!=b)|(a<250); d=b-a
    print("%-24s assombri>0.10 %5.1f %%  eclairci>0.10 %5.1f %%  eclairci>0.30 %5.1f %%  (sur les pixels changes ou < 0.98)"%(n,100*(d[u]<-25).mean(),100*(d[u]>25).mean(),100*(d[u]>76).mean()))
