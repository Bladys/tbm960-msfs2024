from pz import *
print("VERIN_AR",K.VERIN_AR,"ARBRE",K.ARBRE,"AXE_VERIN",np.round(K.AXE_VERIN,2),"PIVOT",np.round(K.PIVOT,2))
for n,(pj,ra,C) in CAMS.items():
    print("==",n,"C",np.round(C,1))
    for nom,p in dict(oeil_ar=K.VERIN_AR,propose=(-4.3,-16.3,-77.8),y17_5=(-4.3,-17.5,-78.5),oeil_tige=K.AXE_VERIN,arbre_d=(K.ARBRE_X[0],K.ARBRE[1],K.ARBRE[2]),arbre_m=(0,K.ARBRE[1],K.ARBRE[2]),bout_levD=K.bout_manivelle(-1,0),bout_levG=K.bout_manivelle(1,0),accD=K._pt(K.m_porte(-1,K.OUVERT_D),K.accroche(-1)),accG=K._pt(K.m_porte(1,K.OUVERT_G),K.accroche(1)),pivotD=(-5.95,K.PIVOT[1],K.PIVOT[2])).items(): print("  %-10s"%nom,np.round(pj(p)[0],1),np.round(p,2))
    for x in (-4.0,-4.3,-4.6): print("   oeil (683,140) au plan x",x,np.round(auplan(n,683,140,0,x),2))
