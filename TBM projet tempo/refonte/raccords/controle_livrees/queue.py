import os,sys,numpy as np
from PIL import Image,ImageDraw
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; os.environ["RS_TRAVAIL"]=T+"/raccords/controle_livrees/travail"
sys.path.insert(0,T+"/livree/outils"); import avion as A, rendu as R
NEW=T+"/livree/sortie/Raystudio_N530VX/texture"
L=A.complet(modules=("TBM960_EMPENNAGE","TBM960_FUSELAGE"),garde=lambda m,n,ma,al: "CLIC" not in ma and "COLLISION" not in ma)
P=L.P.reshape(-1,3); print("bornes empennage", P.min(0), P.max(0))
S=R.Scene(L,nom="q"); W,H=800,520
xm=P[:,0].max(); tip=P[P[:,0]>xm-6]; t=np.array([xm-10,tip[:,1].mean(),tip[:,2].min()+8])
rows=[]
for nom,o,v,ch,so in (("profondeur_gauche",t+np.array([25,30,-70]),t,.2,(.4,.8,-.4)),("derive_direction",np.array([150,90,-520]),np.array([0,60,-400]),.2,(.7,.5,-.5))):
    im,_=R.rendu(S,R.cam(tuple(o),tuple(v),ch),W,H,R.Tex([NEW,R.TEX]),fond=(.95,.95,.95),soleil=so)
    rows.append(Image.fromarray(im)); ImageDraw.Draw(rows[-1]).text((5,5),nom,fill="black")
S.ferme()
o=Image.new("RGB",(1620,H),"blue"); o.paste(rows[0],(0,0)); o.paste(rows[1],(820,0)); o.save("queue.png")
