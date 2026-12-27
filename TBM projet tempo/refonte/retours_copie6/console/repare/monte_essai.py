# projet de vue : liens vers l'avion assemble, poste remplace par l'export d'essai ; bord du plafond passe par borde_plafond.py. Rien n'est ecrit dans integration/
import os,shutil,subprocess,sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; F=T+"cockpit_d/integration/final/projet/"; C=T+"refonte/retours_copie6/console/"; J=C+"essai2/travail/jeu/"; Q=C+"essai2/projet/"
shutil.rmtree(Q,ignore_errors=True)
for d in ("model","texture"):
    os.makedirs(Q+d); 
    for x in os.listdir(F+d):
        if os.path.isfile(F+d+"/"+x): os.link(F+d+"/"+x,Q+d+"/"+x)
def pose(a,b):
    if os.path.exists(b): os.remove(b)       # retire le lien, pas l'original
    shutil.copy2(a,b)
for x in os.listdir(J+"model"): pose(J+"model/"+x,Q+"model/"+x)
for x in os.listdir(J+"texture"): pose(J+"texture/"+x,Q+"texture/"+x)
print(subprocess.run([sys.executable,"-X","utf8","-B",C+"borde_plafond.py",Q+"model/TBM960_COCKPIT_LOD0.gltf",Q+"texture/CKP_COQUE_ALBD.png",Q+"texture/CKP_COQUE_COMP.png",Q+"texture"],capture_output=True,text=True,encoding="utf-8"))
