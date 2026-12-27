# -*- coding: utf-8 -*-
"""bords de la plaque externe et interne (intrados, extrados) dans H, volet a 34 degres -> bords_34.npz"""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, file_attente, numpy as np, cotes_aile as G, pieces_aile_volet as V
M=G.tourne_volet(34.); SU=V.SU; S=np.arange(10.,331.,4.); o={}
for k,t in (("E",V.VE-.6),("I",V.VI+.6)):
    sb=SU.s_bf(t); s=S[S<sb-1]; o["s"+k]=s; o["bas"+k]=G.applique(M,V.vers_h([[x,SU.bas(x,t),t] for x in s])); o["bas20"+k]=G.applique(M,V.vers_h([[x,SU.bas(x,t)-20,t] for x in s])); o["haut"+k]=G.applique(M,V.vers_h([[x,SU.haut(x,t),t] for x in s])); o["ep"+k]=np.array([SU.haut(x,t)-SU.bas(x,t) for x in s]); o["sbf"+k]=sb
o["visE"]=G.applique(M,V.vers_h([[s,SU.bas(s,V.VE)+d,V.VE-.6] for s,d in V.VIS_E])); np.savez(sys.argv[-1],**o); print("OK",{k:np.shape(v) for k,v in o.items()}); print("epaisseur E",[(int(s),round(float(e),1)) for s,e in zip(o["sE"],o["epE"])][::5],"BF",o["sbfE"])
