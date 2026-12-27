# essai de valeurs du casier sur la copie d'essai seulement : albedo x a, rugosite = r, occlusion x o
import sys,os,shutil,numpy as np; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src")
from PIL import Image,ImageDraw; Image.MAX_IMAGE_PIXELS=None
C="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/console/essai2/"; J=C+"travail/jeu/"; Q=C+"projet/"
M=Image.new("L",(4096,4096)); D=ImageDraw.Draw(M); k=0
for t in np.load(C+"../repare/uv_casier.npy"): D.polygon([(x*4096,(1-y)*4096) for x,y in t],fill=255,outline=255); k+=1
m=np.array(M)>0; print(k,"triangles",m.sum(),"pixels"); a,r,o=map(float,sys.argv[1:4])
for f,g in (("ALBD",lambda X:X*np.array([a]*3)),("COMP",None)):
    s=J+"texture/CKP_PLANCHE_A_%s.png"%f; X=np.array(Image.open(s)); print(f,X.shape,X[m].mean(0).round(1),np.percentile(X[m],[5,50,95],axis=0).tolist()); Y=X[m].astype(float)
    if f=="ALBD": Y[:,:3]*=a
    else: Y[:,0]*=o; Y[:,1]=Y[:,1]-Y[:,1].mean()+r*255
    X[m]=Y.clip(0,255).round(); d=Q+"texture/CKP_PLANCHE_A_%s.png"%f; Image.fromarray(X).save(d+".neuf","PNG",compress_level=1); os.replace(d+".neuf",d)
