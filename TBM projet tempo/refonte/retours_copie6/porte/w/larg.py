import sys,numpy as np; sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"]; sys.dont_write_bytecode=True
import peau as K, pickle
c=K.C("vitre_porte"); po=K.C("porte_pilote"); IN=25.4; E=np.array([.32,.566,-3.62])/.0254
ph=K.C("porte_haut") if 0 else None
print("L",c.longueur_mm)
for x in range(230,620,20):
    q=c.a(x); n=c.normale(x); l,d=po.proche(q); P=K.point(q)[0]; Nq=K.normale(q)[0]
    # largeur : avance le long de n jusqu'au bord de porte
    t=np.arange(0,140,1.); Q=q+n*(t[:,None]/IN); dd=po.proche(Q)[1]; w=t[np.argmax(dd>-2)] ; Pw=K.point(Q[int(w)][None])[0]
    s=(P-E)/np.linalg.norm(P-E); pe=K.exterieur(q,9.2)[0]; mid=K.point((q+n*w/2/IN))[0]; Nm=K.normale(q+n*w/2/IN)[0]; sm=(mid-E)/np.linalg.norm(mid-E)
    print(x,"P",P.round(2),"larg",w,"corde",round(np.linalg.norm(Pw-P)*IN,1),"dist oeil mm",round(np.linalg.norm(P-E)*IN),"incid S milieu %.0f"%np.degrees(np.arcsin(-(sm@Nm))),"bord %.0f"%np.degrees(np.arcsin(-(s@Nq))), "ep S-glace %.0f"%(np.linalg.norm(pe-P)*IN))
