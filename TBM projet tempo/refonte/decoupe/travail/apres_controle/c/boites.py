from raster import *
for st in ({}, dict(PORTE_CABINE=1, PORTE_PILOTE=1, PORTE_COFFRE=1, ISSUE_SECOURS=1, TRAPPE_GPU=1)):
    s = Scene(newg(), st); print(st)
    for nd in ("PORTE_CABINE_MESH","PORTE_PILOTE_MESH","PORTE_SOUTE_MESH","ISSUE_MESH","ESCALIER_MESH","ESC_MARCHE_BAS_MESH","MP_BAS_MESH","GPU_TRAPPE_MESH","RAMPE_MESH"):
        i = s.node == nd
        if i.any(): print("  ", nd, s.lo[i].min(0).round(2), s.hi[i].max(0).round(2))
    print(" tout", s.lo.min(0).round(3), s.hi.max(0).round(3))
