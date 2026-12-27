# construit le module avec d'autres cotes communes, sans toucher a cotes_train.py : bord arriere et fond reculés de 1,2 in, decoupe de la cloison elargie a gauche
import sys, runpy
sys.dont_write_bytecode=True; R="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"; sys.path.insert(0,R)
import cotes_train as K
K.A_PUITS_AR=-93.0; K.CAISSON=[(-75.2,-8.9),(-91.6,-8.9),(-93.3,-10.4),(-93.15,-25.6)]; K.RESSORT=dict(K.RESSORT,trou=(-4.40,-23.00,-93.2))
D=K.DECOUPE_CLOISON; K.DECOUPE_CLOISON=[(4.5,-8.85),(4.5,-13.9),(7.1,-13.9),(7.1,-18.5),(4.5,-18.5)]+D[1:]
sys.argv=["blender","--","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/soute","brut","modules=soute","nom=essai_K.blend"]
runpy.run_path(R+"/construire_train.py",run_name="__main__")
