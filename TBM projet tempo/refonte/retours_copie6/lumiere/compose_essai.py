# compose_essai.py <sortie> : COMP d'essai des planches C, P, G : occlusion neuve (essai sans l'ancien poste) x relief des cuirs de la copie 6 ; vert et bleu de la copie 6
import sys, os, numpy as np
from PIL import Image; from scipy import ndimage as N; Image.MAX_IMAGE_PIXELS=None
B="refonte/porte6/montage/fus/"; L="refonte/retours_copie6/lumiere/"; S=sys.argv[1]; os.makedirs(S,exist_ok=True)
for l,nom,mat in (("C","parois","TBM960_CABINE_PAROIS"),("G","meubles","TBM960_CABINE_MEUBLES"),("P","portes_int","TBM960_PORTES_INT")):
    c=np.array(Image.open("refonte/avion/projet/texture/"+mat+"_COMP.png").convert("RGB")); n=c.shape[0]; lis=lambda f,k=n: np.asarray(Image.open(f).convert("L").resize((k,k),Image.BOX if 1 else 0),np.float32)/255
    a=lis(L+"fus/"+nom+"_ao.png")
    if os.path.exists(B+nom+"_ao_cuite.png"): q=lis(B+nom+"_ao_cuite.png"); a=a*np.where(q>.35,np.clip(lis(B+nom+"_ao.png")/np.maximum(q,.02),0,1.05),1)      # ou l'ancienne ombre etait noire, le relief ne se lit plus : on ne l'invente pas
    plein=np.asarray(Image.open(B+nom+"_couleur.png").convert("RGB").resize((n,n),Image.NEAREST)).max(2)>0; y,x=N.distance_transform_edt(~plein,return_distances=False,return_indices=True); a=np.clip(a,0,1)[y,x]
    c[...,0]=np.clip((.12+.88*a)*255+.5,0,255); Image.fromarray(c).save(S+"/"+mat+"_COMP.png",compress_level=4); print(mat,n,"rouge moyen",c[...,0].mean())
