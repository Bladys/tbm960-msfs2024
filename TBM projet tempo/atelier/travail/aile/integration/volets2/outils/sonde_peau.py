import sys; sys.dont_write_bytecode=True
W0="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W0+"commun",W0+"aile"]
import numpy as np, cotes_aile as G, pieces_aile_peau as P
np.set_printoptions(suppress=True,precision=2,linewidth=240)
t,A=P.rangs_logement(); C,D=P.coupe_logement(t,A); print("NC",P.NC,"C",C.shape,"DB",P.DB)
i=int(np.argmin(np.abs(C[:,P.NC//2,0]-147.15)))
for k in range(i-2,i+3): print("rang",k,"x",C[k,P.NC//2,0].round(2)); print("  a",C[k,:,2]); print("  y",C[k,:,1]); print("  ep",D[k,:])
for x in (147.2,149.66,155.,170.,196.): print("x",x,"spoiler AV",float(G.SPOILER_AV(x)),"AR",float(G.SPOILER_AR(x)),"longeron",float(G.LONGERON_AR(x)),"levre",float(G.LEVRE(x)),"y haut en -173.34",float(P.y_haut(x,-173.34)))
print("encoche",G.ENCOCHE_SPOILER)
for x in (230.,236.,237.74,238.55,239.): print("x",x,"aileron B0",float(G.AILERON_B0(x)),"longeron",float(G.LONGERON_AR(x)),"y bas en -161.25",float(P.y_bas(x,-161.25)))
print("saumon b",[float(G.x_bout("saumon",a,"b")) for a in (-161.3,-160.,-158.,-156.)], "saumon h",[float(G.x_bout("saumon",a,"h")) for a in (-161.3,-160.,-158.,-156.)])
