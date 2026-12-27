# construction d'essai avec les trous de la nervure la ou les photos les montrent ; ne modifie que la memoire
import sys, runpy
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src"); sys.dont_write_bytecode=True
import cotes_train as K
a=[x for x in sys.argv if x.startswith("trous=")][0][6:].split(","); K.NERVURE_PHARE=dict(K.NERVURE_PHARE,trous_y=(float(a[0]),float(a[1])),trous_z=float(a[2])); sys.argv.remove([x for x in sys.argv if x.startswith("trous=")][0]); print("essai",K.NERVURE_PHARE)
runpy.run_path(W+"/train/src/construire_train.py",run_name="__main__")
