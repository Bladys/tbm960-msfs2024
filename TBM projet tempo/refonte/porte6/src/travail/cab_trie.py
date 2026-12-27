import sys,json,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); import peau as K
TE=dict(pilote=(.32,.566,-3.62),pilote_haut=(.05,.80,-3.70),pilote_avant=(.25,.55,-3.05),pilote_droit=(.10,.60,-3.35),copilote=(-.32,.566,-3.62),derriere_pilote=(.25,.70,-4.05),photo21=(.25,.78,-3.60),allee_av=(0,.60,-4.60),passager_g=(.33,.35,-5.30),passager_d=(-.33,.35,-5.30))
for f in sys.argv[1:]:
    R=json.load(open(f)); n=v=0; print(f[-30:],len(R))
    for d in sorted(R,key=lambda d:-d["cm2"]):
        P=np.array(d["point"])/.0254
        o=np.array(TE[d["tete"]])/.0254; L=o+(P-o)*np.linspace(.3,1.15,80)[:,None]; q,e=K.vers_carte(L); i=np.argmin(np.abs(e)); qq,ee=q[i:i+1],e[i]
        if abs(ee)<12 and any(K.dans(qq,K.C(h).q)[0] for h in ("F1","F2","F3","R1","R2","R3","R4")) : v+=1; continue
        if P[2]>-150: n+=1; continue
        print("  ",d["cm2"],"cm2",d["epais_mm"],"x",d["long_mm"],"mm",d["tete"],d["dir"],"a %.1f y %.1f x %.1f"%(P[2],P[1],P[0]),"S",qq[0].round(1),round(float(ee)))
    print("  dans un hublot",v,"; poste (a > -150)",n)
