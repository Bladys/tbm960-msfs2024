import sys, math, numpy as np
sys.path.insert(0,"src"); import cotes_train as K
np.set_printoptions(precision=2, suppress=True)
print("verin %.2f -> %.2f, rapport %.3f (fabricant 1.422), en D : %.2f %.2f"%(K.L_SORTI,K.L_RENTRE,K.L_SORTI/K.L_RENTRE,K.L_SORTI/2.95,K.L_RENTRE/2.95)); print("bielles",{c:round(v,2) for c,v in K.L_BIELLE.items()},"course",{c:round(v,1) for c,v in K.COURSE.items()},"repos",{c:round(v,1) for c,v in K._REPOS.items()})
d=math.hypot(K.A_PUITS_AR-K.PIVOT[2],K.y_ventre(K.A_PUITS_AR)-K.PIVOT[1]); e=math.hypot(27.2+K.DETENTE,1.6-.286); print("passage du pneu au bord arriere : jeu %.2f"%(d-e-K.R_LIBRE))
print(" phi  comp arbre porteG porteD | essieu | pneu bas, jeu/trappe | galet dans le repere de l'arbre (y,a) r | sous l'arbre : axe jambe, jeu tube | phare bas - interieur trappe")
for phi in (0,70,85,92,94,96.5,99.3,101.7,104,106.3,107.4,108.5):
    J=K.rx(phi,K.PIVOT); c=K.detente_en_l_air(phi); sg=K.angle_arbre(phi); g,dr=K.angle_porte(1,sg),K.angle_porte(-1,sg); E=K._pt(J,np.array(K.t(*K.AXE))+np.array(K.dt(0,1,0))*c); jm=9
    for cc,ang in ((1,g),(-1,dr)):                                         # distance du pneu (cylindre |x|<2.46, rayon 6.94) a la face interieure de la trappe, panneau de .45
        M=K.m_porte(cc,ang)
        for a in np.linspace(-74,-90,33):
            for u in np.linspace(.3,6.5,32):
                if a<K.A_ARRIERE: continue
                drop=max(0,(K.A_JOINT_PORTE-a))*math.tan(math.radians(K.PLI_PORTE)) if u>K.FENTE_PORTE else 0; ep=1.0 if u<1.8 else .45
                q=K._pt(M,(cc*(K.x_charniere(a)-u),K.y_ventre(a)-drop+ep,a))
                if abs(q[0])<2.46: jm=min(jm,math.hypot(q[1]-E[1],q[2]-E[2])-6.94)
    q=K._pt(K.rx(sg,K.ARBRE),K.galet(phi))-np.array(K.ARBRE); P,Q=(K._pt(J,K.t(0,Y,0)) for Y in (20,0)); k=(K.ARBRE[2]-P[2])/(Q[2]-P[2]); yj=P[1]+k*(Q[1]-P[1])
    ph=min(K._pt(J,K.t(K.PHARE_T[0],K.PHARE_T[1]+K.PHARE_R[1]*math.cos(w)*math.cos(math.radians(K.PHARE_INCL)),K.PHARE_T[2]+K.PHARE_R[1]*math.cos(w)*math.sin(math.radians(K.PHARE_INCL))))[1] for w in np.linspace(0,6.28,40))
    print("%5.1f %5.2f %5.1f %5.1f %5.1f | %6.2f %7.2f | %6.2f %5.2f | %5.2f %5.2f r %.2f ang %.0f | %6.2f %.2f | %.2f"%(phi,c,sg,g,dr,E[1],E[2],E[1]-6.94,jm,q[1],q[2],math.hypot(q[1],q[2]),math.degrees(math.atan2(q[1],q[2])),yj,K.ARBRE[1]-K.R_ARBRE-yj-.95,ph-(K.y_ventre(-59)+.45)))
for k in (0,.25,.5,.75,1): 
    M=K.etat(k,None); print("k",k,"angle %.1f"%K.angle_jambe(k),"arbre %.1f"%K.angle_arbre(K.angle_jambe(k)))
T=lambda q: np.array(K.h(*q))
ang=lambda M,d: math.degrees(math.acos(np.clip((np.trace(M[:3,:3])-1)/2,-1,1)))*d
print("points H : liaison D",K.bout_liaison(-1).round(2),"G",K.bout_liaison(1).round(2),"V2",K.BIELLE_DIR_AV.round(2),"relais b",K.RELAIS_B,"a",K.RELAIS_A,"L bielle dir %.2f"%np.linalg.norm(K.BIELLE_DIR_AV-K.RELAIS_B))
for b in (-28,-20,-10,-3,0,3,10,20,28):
    M=K.etat(1,0,b); g=K.angle_leviers(b); r=M["LEVIER_RELAIS"]; dr=math.degrees(math.atan2(r[0,2],r[0,0])); dx=(K._pt(M["BIELLE_RESSORT"],K.RELAIS_A)-K.RELAIS_A); t0=K._pt(M["AMORT_CORPS"],K.t(*K.AMORT["fixe"])); t1=K._pt(M["AMORT_TIGE"],K.t(*K.AMORT["mobile"]))
    # galet qui ne pousse pas : ecart avec le bord arriere de la came
    jeux=[]
    for c,n in ((1,"G"),(-1,"D")):
        q=T(K._pt(M["LEVIER_GALET_"+n],K.t(c*K.DIR_GALET["x"],30.2,K.DIR_GALET["z"]))); w=math.radians(b); zl=q[0]*math.sin(w)+q[2]*math.cos(w); xl=q[0]*math.cos(w)-q[2]*math.sin(w); jeux.append((round(float(xl),2),round(float(K.DIR_CAME["z_ar"]-zl-K.DIR_GALET["r"]),3)))
    print("braquage %4d : leviers %6.1f, relais %6.1f, tube a ressort %.2f %.2f %.2f, amortisseur %.2f, galets (x, jeu) G %s D %s"%(b,g,dr,*dx,np.linalg.norm(t0-t1),jeux[0],jeux[1]))
# passage de la tete de jambe sous la bielle de liaison (barre horizontale de rayon .32) pendant le relevage : points du repere T qui tournent avec la jambe
L=np.array([K.DIR_LIAISON["y"],K.DIR_ARBRE["z"]+K.DIR_LIAISON["bras"]]); P=np.array(K.PIVOT_T[1:]); jm={}
for nom,pts in dict(tete=[(29.15,2.10),(28.2,2.1),(29.15,-2.1)],bague=[(29.97,2.12),(29.17,2.12)],came_pied=[(30.22,1.95),(29.97,1.95)],came_bras=[(30.22,.75),(29.97,.75)],came_oreille=[(29.0,.75),(29.0,.3)],bras=[(28.4,1.75+1.1),(27.3,2.85),(26.2,2.6),(28.4,.65)],axe_chrome=[(22.5,3.2)]).items():
    m=9
    for f in np.linspace(0,K.RENTREE,220):
        q=math.radians(f); c,s_=math.cos(q),math.sin(q)
        for Y,Z in pts:
            d=np.array([Y,Z])-P; r=np.array([c*d[0]-s_*d[1], s_*d[0]+c*d[1]]); m=min(m,np.linalg.norm(P+r-L)-.32)
    jm[nom]=round(float(m),2)
print("jeu de la bielle de liaison avec la jambe pendant le relevage :",jm,"distance au pivot %.2f"%np.linalg.norm(L-P))
# recentrage : position du bord avant des bras de came, train rentre
for z in (K.DIR_CAME["z_av"],):
    q=K._pt(K.rx(K.RENTREE,K.PIVOT),K.t(-4.9,30.1,z)); print("bras de came rentre, bord avant : H",q.round(2)," tole de recentrage",K.PATTE_RECENTRAGE)
print(K.profil_came(9))
