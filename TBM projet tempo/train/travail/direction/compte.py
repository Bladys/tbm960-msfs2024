import sys, runpy
sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0, W + "/train/src"); sys.path.insert(0, W + "/train/travail/direction")
import bpy, numpy as np
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import pieces_train_direction as M
from geo import *
I = np.eye(4)
def tp(p): return sum(len(f) - 2 for f in p.f)
def to(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
for n, f in (("chape_liaison", lambda: M.chape_liaison(I)), ("chape_u", lambda: M.chape_u(I)), ("chape_ressort", lambda: M.chape_ressort(I)), ("chape_arriere", lambda: M.chape_arriere(I))):
    try: print("%-18s %d" % (n, to(f())))
    except Exception as e: print(n, e)
for n, p in (("axe_chape", M.axe_chape(.46)), ("contre_ecrou", M.contre_ecrou(1, .5, .17, .27, .23)), ("filetage 0.6", M.filetage(0, .6, .25)), ("goupille", M.goupille_v2(0, .25)), ("creneaux", M.creneaux(0, .25, .1, "visserie")), ("rondelle", M.rondelle(0, .2)), ("roulement", M.roulement(I, .2)), ("sertissage", M.sertissage(I, .2, .45)), ("bille", M.bille(I)), ("cage", M.cage(I, .165, .43)), ("frein", M.boulon(1, ecrou_="frein")), ("six_pans", six_pans(.4, .1))):
    print("%-18s %d" % (n, tp(p)))
