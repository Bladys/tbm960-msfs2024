import sys,os,time; sys.path[:0]=[p for p in ("H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage","H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src")]
import pieces_fus_porte_pilote as P, numpy as np
for f in (P.levier_int,P.cadre,P.habillage,P.seuil,P.details_porte,P.details_cadre,P.etiquettes):
    t=time.time(); L=f(); print(f.__name__,"%.1f s"%(time.time()-t),[(d["nom"],len(getattr(d["p"],"f",[]))) for d in L],flush=True)
