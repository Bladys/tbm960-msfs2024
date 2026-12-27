import sys; sys.dont_write_bytecode=True; sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, file_attente, numpy as np, cotes_aile as G, pieces_aile_volet as V
M=G.tourne_volet(34.); SU=V.SU; S=np.arange(10.,400.,4.); o={}
for k,t in (("E",V.VE-.6),("C",V.T0["C"]+50.),("I",V.T0["I"]+56.)):
    sb=SU.s_bf(t); s=S[S<sb-1]; o["s"+k]=s
    for n,d in (("bas",0.),("bas20",-20.)): o[n+k]=G.applique(M,V.vers_h([[x,SU.bas(x,t)+d,t] for x in s]))
    o["ep"+k]=np.array([SU.haut(x,t)-SU.bas(x,t) for x in s]); o["bf"+k]=G.applique(M,V.vers_h([[sb,SU.bas(sb-.5,t),t]]))
np.savez(sys.argv[-1],**o); print("OK",{k:np.shape(v) for k,v in o.items()})
