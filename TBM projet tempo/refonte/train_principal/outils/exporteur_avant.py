# l'exporteur d'avant ma retouche (train_principal/avant/exporter.py), arrete des que les masques des faces vues sont ecrits : preuve que les autres pieces ne changent pas
import sys, os, runpy, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.environ["CO"]); garde = np.savez_compressed
def sauve(f, *a, **k):
    garde(f, *a, **k)
    if "visibles_" in str(f): print("masques ecrits :", f, flush=True); os._exit(0)
np.savez_compressed = sauve; runpy.run_path("H:/TBM 980/TBM 960/TBM projet tempo/refonte/train_principal/avant/exporter.py", run_name="__main__")
