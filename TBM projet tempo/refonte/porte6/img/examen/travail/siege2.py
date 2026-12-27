import sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=T+"cockpit_d/integration/final/projet/"; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene, rend, regarde
from PIL import Image
S=Scene(["CABINE"],{},livree=None,niveau=0,dossier=PR+"model",q=2048)
c=S.P.mean(1); g=np.array([any(k in p["mat"] for k in ("SIEGES","BANDES","COUTURES")) for p in S.pieces])[S.M]&(c[:,0]>0.0)&(c[:,2]<-5.3)
D=T+"refonte/porte6/img/examen/"
#rend(S,regarde((.16,.34,-5.52),(.40,-.07,-5.98),.3),800,600,D+"z_jonction.jpg",soleil=(.5,.6,.5),choix=g,etiquettes=False,verres=False)
rend(S,regarde((-.05,.30,-5.40),(.06,.05,-5.92),.3),800,600,D+"z_accoudoir.jpg",soleil=(.5,.6,.5),etiquettes=False,verres=False,choix=np.array(["SIEGES" in p["mat"] for p in S.pieces])[S.M]&(np.abs(c[:,0])<.2)&(c[:,2]<-5.3))
S2=Scene(["COCKPIT"],{},livree=None,niveau=0,dossier=PR+"model",q=2048)
g2=np.array([p["noeud"].startswith("SIE_005_01") or p["noeud"].startswith("SIE_00") and p["noeud"].endswith("_01") or p["noeud"] in("SOL_001","SOL_002","COCKPIT_SIEGES") or "MOQUETTE" in p["mat"] for p in S2.pieces])[S2.M]&((S2.P.mean(1)[:,0]>0.02))
rend(S2,regarde((1.3,.30,-3.20),(.32,-.08,-3.45),.34),900,620,D+"z_base_pilote.jpg",soleil=(.6,.6,.3),choix=g2,etiquettes=False,verres=False)
M=Image.new("RGB",(2500,620),(255,255,255)); M.paste(Image.open(D+"z_jonction.jpg"),(0,0)); M.paste(Image.open(D+"z_accoudoir.jpg"),(800,0)); M.paste(Image.open(D+"z_base_pilote.jpg"),(1600,0)); M.save(D+"travail/z.jpg")
for p in S2.pieces:
    if p["noeud"].startswith(("SIE_005_01","COCKPIT_SIEGES")):
        s=slice(p["deb"],p["deb"]+p["n"]); d=S2.dens[s]*2048/1000; A=S2.A[s]; print(p["noeud"],p["mat"],p["n"],"aire <1px/mm: %.2f/%.2f m2"%(A[d<1].sum(),A.sum()))
