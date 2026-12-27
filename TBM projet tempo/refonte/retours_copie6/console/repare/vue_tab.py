# vue_ciel.py avec la tablette ; modeles de la tablette d'essai/tab (fourreau couche), poses dans essai2 a la place des liens
import os,shutil; T_="H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; Q=T_+"retours_copie6/console/essai2/projet/model/"
for e in (".gltf",".bin"):
    f=Q+"TBM960_TABLETTE_LOD0"+e; os.remove(f); shutil.copy2(T_+"retours_copie6/console/essai/tab/TBM960_TABLETTE_LOD0"+e,f)
s=open(T_+"porte6/vue_ciel.py",encoding="utf-8").read().replace('"CABINE","COCKPIT"]','"CABINE","COCKPIT","TABLETTE"]'); exec(compile(s,"vue_tab","exec"))
