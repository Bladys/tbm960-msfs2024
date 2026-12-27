import planche as P, etats as E, vue as V, numpy as np
from PIL import Image
a=np.array
def v(oo,vi,g,t,lueur=None,**e): return (e,a(oo,float),a(vi,float),g,t,lueur or {})
T=(8.19,6.6,-114.2); O=(12.6,22.3,-142.5); O2=(4.6,9.5,-121)
L=[v(O2,T,.22,"levier DN, voyant eteint"), v(O2,T,.22,"levier en route, voyant allume",{"TBM960_POSTE_LAMPE_TRAIN":1.6},POSTE_TRAIN=50), v(O2,T,.22,"levier UP",POSTE_TRAIN=100), v(O,T,.10,"vu de l'oeil",{"TBM960_POSTE_LAMPE_TRAIN":1.6}),
   v((16.8,17.5,-129),(16.7,12.6,-120.4),.22,"molette neutre"), v((16.8,17.5,-129),(16.7,12.6,-120.4),.22,"X gauche + Y haut",POSTE_TRIM_VOLANT_G_X=0,POSTE_TRIM_VOLANT_G_Y=100), v((16.8,17.5,-129),(16.7,12.6,-120.4),.22,"X droite + Y bas",POSTE_TRIM_VOLANT_G_X=100,POSTE_TRIM_VOLANT_G_Y=0), v((16.8,17.5,-129),(16.7,12.6,-120.4),.22,"debrayage enfonce",POSTE_DISC_VOLANT_G=100)]
L_,H_=420,340; I=Image.new("RGB",(4*L_,2*H_))
for i,(e,oo,vi,g,t,lu) in enumerate(L):
    e=dict(e); e.setdefault("POSTE_TRIM_VOLANT_G_Y",50); D=E.poste(**e,sans=P.CACHE); D.lueur.update(lu); I.paste(P.vignette(D,oo,vi,g,L_,H_,t),(i%4*L_,i//4*H_))
I.save(V.IMG+"/p7_train_molette.jpg",quality=90)
