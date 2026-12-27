import os,sys,numpy as np
from PIL import Image,ImageDraw
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; os.environ["RS_TRAVAIL"]=T+"/raccords/controle_livrees/travail"
sys.path.insert(0,T+"/livree/outils"); import avion as A, rendu as R
NEW=T+"/livree/sortie/Raystudio_N530VX/texture"; OLD=A.PROJET+"/texture.RAYSTUDIO_N530VX"
L=A.complet(modules=("TBM960_AILE_GAUCHE",),garde=lambda m,n,ma,al: "CLIC" not in ma and "COLLISION" not in ma)
S=R.Scene(L,nom="pr"); W,H=800,520
vues=[("radar",(225,25,-70),(182,-3,-128),.16,(.6,.7,.6)),("radar_cote",(120,5,-100),(182,-3,-129),.14,(-.6,.6,.6)),("meches",(245,30,-215),(222,0,-172),.14,(.5,.7,-.6)),("meches_dessous",(245,-35,-215),(222,0,-172),.14,(.5,-.6,-.6))]
rows=[]
for nom,o,v,ch,so in vues:
    K=R.cam(o,v,ch); ims=[];X=None
    for d in (OLD,NEW):
        im,X=R.rendu(S,K,W,H,R.Tex([d,R.TEX]),fond=(.95,.95,.95),soleil=so,passes=X); ims.append(Image.fromarray(im))
    b=Image.new("RGB",(1620,H),(255,0,255)); b.paste(ims[0],(0,0)); b.paste(ims[1],(820,0)); ImageDraw.Draw(b).text((5,5),nom+" avant / apres",fill="black"); rows.append(b)
S.ferme()
o=Image.new("RGB",(1620,H*len(rows)+10*len(rows)),"blue")
for i,b in enumerate(rows): o.paste(b,(0,i*(H+10)))
o.save("pres.png")
