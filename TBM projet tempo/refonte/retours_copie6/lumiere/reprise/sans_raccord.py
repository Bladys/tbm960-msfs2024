import sys,os; sys.path[:0]=["cockpit_d/socle"]; import ensemble as EN, numpy as np; from PIL import Image
T="refonte/retours_copie6/lumiere/"; EN.SORT=T+"reprise/poste"; a=np.array(Image.open("refonte/porte6/avant_montage/retours6_casquette/texture/CKP_COQUE_COMP.png").convert("RGB")); n=a.shape[0]
r=a[...,0].astype(np.float32); s=T+"reprise/sr_"
for k,f in (("sans",EN.facteur("coque",n,raccord=False)),("propre",1.)): b=a.copy(); b[...,0]=np.clip(r*f,0,255).astype(np.uint8); Image.fromarray(b).save(s+k+".png")
