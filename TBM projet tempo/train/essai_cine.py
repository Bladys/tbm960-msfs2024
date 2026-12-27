import sys, math, numpy as np
sys.path.insert(0,"src"); import cotes_train as K
np.set_printoptions(precision=2, suppress=True)
print("pivot", np.round(K.PIVOT,2), "oeil tige", np.round(K.AXE_VERIN,2), "verin %.2f -> %.2f, rapport %.3f (fabricant 1.422), en D : %.2f %.2f"%(K.L_SORTI,K.L_RENTRE,K.L_SORTI/K.L_RENTRE,K.L_SORTI/2.95,K.L_RENTRE/2.95))
print("bielles", {c:round(v,2) for c,v in K.L_BIELLE.items()}, "course de l'arbre pour fermer", {c:round(v,1) for c,v in K.COURSE.items()}, "repos", {c:round(v,1) for c,v in K._REPOS.items()})
al=np.linspace(0,2*math.pi,361)
print(" phi  comp. | essieu y a | pneu bas haut arriere | galet y a, dist arbre, angle | axe jambe sous l'arbre | phare bas | genou bas")
for phi in (0,60,80,88,92,95,98,101,104,107,110,112,114,115,116,117,118):
    J=K.rx(phi,K.PIVOT); c=K.detente_en_l_air(phi); ax=np.array(K.dt(0,1,0)); e=K._pt(J,np.array(K.t(*K.AXE))+ax*c); g=K.galet(phi)
    P,Q=(K._pt(J,K.t(0,Y,0)) for Y in (20,0)); k=(K.ARBRE[2]-P[2])/(Q[2]-P[2]) if abs(Q[2]-P[2])>1e-6 else 0; yj=P[1]+k*(Q[1]-P[1])
    ph=min(K._pt(J,K.t(K.PHARE_T[0],K.PHARE_T[1]+K.PHARE_R[1]*math.cos(q)*math.cos(math.radians(K.PHARE_INCL)),K.PHARE_T[2]+K.PHARE_R[1]*math.cos(q)*math.sin(math.radians(K.PHARE_INCL))))[1] for q in np.linspace(0,6.28,40))
    G,_,_=K._compas(c); gn=K._pt(J,K.t(0,*G))
    print("%5.1f %5.2f | %6.2f %7.2f | %6.2f %6.2f %7.2f | %6.2f %7.2f %5.2f %6.1f | %6.2f (Y %.1f) | %6.2f | %6.2f a %.1f"%(phi,c,e[1],e[2],e[1]-6.94,e[1]+6.94,e[2]-6.94,g[1],g[2],np.hypot(g[1]-K.ARBRE[1],g[2]-K.ARBRE[2]),math.degrees(math.atan2(g[1]-K.ARBRE[1],g[2]-K.ARBRE[2])),yj,20-20*k,ph,gn[1]-.62,gn[2]))
print("ventre a -60 -70 -80.7 -88.1:",[round(K.y_ventre(a),2) for a in (-60,-70,-80.7,-88.1)])
