# porte cabine vue de dedans, fermee puis ouverte (escalier)
import sys
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=T+"cockpit_d/integration/final/projet/"; S0=T+"refonte/porte6/img/examen/"; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene, rend, regarde
from scene import OUVERT
for nom,temps,o,t,c in [("pc_ouverte",{"PORTES":{"PORTE_CABINE":6.67}},(-.30,.60,-5.05),(.75,-.45,-5.85),.65)]:
    S=Scene(["FUSELAGE","PORTES","CABINE"],temps,livree=None,niveau=0,dossier=PR+"model",q=2048)
    rend(S,regarde(o,t,c),1000,680,S0+nom+".jpg",soleil=(.5,.8,-.2),mode="jeu",etiquettes=True)
    print(nom,flush=True)
