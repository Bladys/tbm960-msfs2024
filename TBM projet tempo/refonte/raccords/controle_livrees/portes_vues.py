import os,sys,numpy as np
from PIL import Image,ImageDraw
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; os.environ["RS_TRAVAIL"]=T+"/raccords/controle_livrees/travail"
sys.path.insert(0,T+"/livree/outils"); import avion as A, rendu as R
NEW=T+"/livree/sortie/Raystudio_N530VX/texture"; OLD=A.PROJET+"/texture.RAYSTUDIO_N530VX"
rows=[]
for nom,y,a,large in (("PORTE_CABINE_MESH",6,-218,64),("PORTE_PILOTE_MESH",9,-130,44)):
    L=A.complet(modules=("TBM960_PORTES",),sans=(),garde=lambda m,n,ma,al,nom=nom: n==nom)
    S=R.Scene(L,nom="pv"); W,H=800,900
    K=R.cam((-600,y,a),(0,y,a),-large/2*H/W)
    ims=[]; X=None
    for d in (OLD,NEW):
        im,X=R.rendu(S,K,W,H,R.Tex([d,R.TEX]),fond=(.3,.45,.7),plat=True,passes=X); ims.append(Image.fromarray(im))
    S.ferme()
    b=Image.new("RGB",(1620,900),"white"); b.paste(ims[0],(0,0)); b.paste(ims[1],(820,0)); ImageDraw.Draw(b).text((5,5),"avant / apres (vu de l'interieur, couleur seule) "+nom,fill="white"); rows.append(b)
o=Image.new("RGB",(1620,1810),"white"); o.paste(rows[0],(0,0)); o.paste(rows[1],(0,910)); o.save("portes_interieur.png")
