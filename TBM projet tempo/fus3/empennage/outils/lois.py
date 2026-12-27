# importe les pieces de l'empennage hors de Blender : lois(src) -> E, M, S, F, T
import sys, os
D = os.path.dirname(os.path.abspath(__file__)); W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; SRC = os.environ.get("SRC_EMP", W + "/fus3/empennage/src")
sys.path[:0] = [D + "/stubs", SRC]; sys.dont_write_bytecode = True
import numpy as np
import pieces_fus_empennage as E, cotes_fuselage as F, surface_fuselage as S, tolerie as T, mouv_fus_empennage as M
