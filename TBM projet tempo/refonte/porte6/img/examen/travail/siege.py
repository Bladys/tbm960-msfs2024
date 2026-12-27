# siege passager arriere gauche isole (matieres de siege seulement, x>0, z<-5.3)
import sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=T+"cockpit_d/integration/final/projet/"; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene, rend, regarde
S=Scene(["CABINE"],{},livree=None,niveau=0,dossier=PR+"model",q=2048)
c=S.P.mean(1); garde=np.array([any(k in p["mat"] for k in ("SIEGES","BANDES","COUTURES")) for p in S.pieces])[S.M]&(c[:,0]>0.0)&(c[:,2]<-5.3)
for n,o,t,f in [("sg_cote",(1.25,.30,-5.55),(.25,.02,-5.88),.36),("sg_face",(.62,.55,-5.05),(.25,.02,-5.92),.36),("sg_allee",(-.55,.50,-5.20),(.22,.0,-5.90),.36)]:
    rend(S,regarde(o,t,f),800,620,T+"refonte/porte6/img/examen/%s.jpg"%n,soleil=(.5,.6,.5),mode="jeu",choix=garde)
from PIL import Image
M=Image.new("RGB",(2400,620))
for i,n in enumerate(("sg_cote","sg_face","sg_allee")): M.paste(Image.open(T+"refonte/porte6/img/examen/%s.jpg"%n),(800*i,0))
M.save(T+"refonte/porte6/img/examen/travail/sg.jpg")
