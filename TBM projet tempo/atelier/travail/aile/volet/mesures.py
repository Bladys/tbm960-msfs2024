# -*- coding: utf-8 -*-
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile")
import numpy as np, cotes_aile as G
np.set_printoptions(suppress=True,precision=2,linewidth=170)
P3=G.P3
for nom in ("fixe_i","volet_i","echancrure_i","echancrure_e","volet_e","fixe_e","aileron_i"):
    print(nom, "x bout haut", [round(float(G.x_bout(nom,a,"h")),2) for a in (-176,-182,-188,-194)], "bas", [round(float(G.x_bout(nom,a,"b")),2) for a in (-172,-180,-190)])
# section au rail I et au rail E dans le plan t : s,h
for k,R,t0 in (("I",G.RAIL_I,35.),("E",G.RAIL_E,-35.),("C",G.RAIL_C,0.)):
    x=float(R.O[0])+t0/25.4
    S=G.section_volet(x)
    # iteration de x pour rester dans le plan t0
    X=np.full(len(S),x)
    for _ in range(6):
        S=np.array([G.section_volet(xx)[i] for i,xx in enumerate(X)]); X=G.x_plan((R,t0),S[:,1],S[:,0])
    P=np.stack([X,S[:,1],S[:,0]],1); q=R.sht(P)
    print("==",k,"plan t",t0,"x",X.min().round(2),X.max().round(2)); print(np.c_[q[:,:2],np.hypot(q[:,0],q[:,1])][:, :].round(1).tolist())
    np.save("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet/sec_%s.npy"%k,q)
# course du bord de fuite
for nom in ("volet_i","volet_e"):
    a=None
    for f in ("h",):
        # coin du bord de fuite dans ce plan
        x=33. if nom=="volet_i" else 200.
        for _ in range(30):
            a=float(G.a_bf(x)); y=G.y_haut(x,a); x=float(G.x_plan(nom,y,a))
        p=P3(x,y,a); q=G.applique(G.tourne_volet(34.),p); print(nom,"BF",p.round(2),"-> 34 deg",q.round(2),"deplacement mm (x,y,a)",((q-p)*25.4).round(1))
