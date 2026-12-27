# lumiere_poste.py (Blender) -- sortie=<dossier> zones=<a,b> [formes=<copies des *_bas.blend>] [ancien=1 : ecrans de semis6.npz, comme le 26/12 a 17 h 52] [taille=2048] [ech=64] : lumiere d'ensemble du poste dans un AUTRE dossier (essai)
import sys, os, time
T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; opt=dict(x.split("=",1) for x in sys.argv[sys.argv.index("--")+1:]); sys.path.insert(0,T+"cockpit_d/socle")
if "ecrans" in opt: os.environ["TBM_ECRANS"]=opt["ecrans"]
if opt.get("ancien"): os.environ["TBM_ECRANS"]="absent"
from atelier import *; import assemble as AS, ensemble as EN
EN.SORT=opt["sortie"]; os.makedirs(EN.SORT,exist_ok=True)
if "formes" in opt: AS.fichier=lambda z: os.path.join(opt["formes"],z+"_bas.blend")
vide(); t=time.time(); Z,_=AS.reunit(); EN.cuit(Z,opt["zones"].split(",") if "zones" in opt else list(Z),int(opt.get("taille",2048)),int(opt.get("ech",64))); print("lumiere du poste (essai) terminee en %.0f s"%(time.time()-t),flush=True)
