# capot factice, pour MES rendus seulement : tole tiree de K.CAPOT, percee par GPU_TROU ; jamais livre
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np, tolerie as T, mouv_fus_coffre as K, pieces_fus_coffre as P
def pieces():
    t = K.CAPOT.flanc([(q[2], q[1]) for q in P.GPU_TROU]); C = T.serre([(-7.2, -65.4), (10.8, -65.4), (10.8, -73.1), (-7.2, -73.1)], .9, 2.5)
    return [dict(p=P.tole_plate(K.CAPOT, C, [t], -.14, 0, (1.3, 2.8), "fuselage_ext", "primaire_vert", "primaire_vert"), nom="CAPOT_INF", os_="FUSELAGE", libelle="Capot factice", ref="", eclate=(0, 0, 0), atlas="D")]
