# poste_origine.py : lumiere du poste avec le script D'ORIGINE (sauvegarde) et le semis6 actuel, dans ens_origine : separe l'effet du script de celui des ecrans
import sys,os,time,importlib.util; T="H:/TBM 980/TBM 960/TBM projet tempo/"; L=T+"refonte/retours_copie6/lumiere/"; sys.dont_write_bytecode=True; sys.path.insert(0,T+"cockpit_d/socle")
from atelier import *; import assemble as AS
s=importlib.util.spec_from_file_location("ens_origine",T+"refonte/porte6/avant_montage/lumiere_copie6/ensemble.py"); EN=importlib.util.module_from_spec(s); s.loader.exec_module(EN); EN.D=T+"cockpit_d"; EN.EXT=T+"cockpit_d/zones/coque/travail/ext_mesh.npz"; EN.SORT=L+"ens_origine512"
AS.fichier=lambda z: L+"zones/"+z+"_bas.blend"; vide(); Z,_=AS.reunit(); EN.cuit(Z,list(Z),2048,512); print("origine terminee",flush=True)
