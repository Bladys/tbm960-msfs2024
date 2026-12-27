# mobiles_essai.py (Blender) : la VRAIE lumiere en deux cuissons de console/lumiere_mobiles.py (non modifie), avec l'ensemble.py actuel, sur les formes de la copie 6, dans reprise/poste
import sys, os, time; T="H:/TBM 980/TBM 960/TBM projet tempo/"; L=T+"refonte/retours_copie6/lumiere/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"cockpit_d/socle",T+"refonte/retours_copie6/console"]; os.environ["TBM_ECRANS"]=L+"fus/ecrans6.npz"
from atelier import *; import assemble as AS, ensemble as EN, lumiere_mobiles as LM
EN.SORT=L+"reprise/poste"; AS.fichier=lambda z:L+"zones/"+z+"_bas.blend"; vide(); t=time.time(); Z,_=AS.reunit()
for z in ("planche_centre","console"): LM.fait(Z,z,2048,32,EN,EN.cuit)
print("lumiere d'ensemble en deux cuissons terminee en %.0f s"%(time.time()-t),flush=True)
