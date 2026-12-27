import sys,math,numpy as np
sys.path.insert(0,"."); sys.dont_write_bytecode=True
import cotes_train as K
np.set_printoptions(precision=2,suppress=True)
for c in (1,-1):
    print("cote",c,"rayon %.2f angle repos %.1f bielle %.2f"%K.MANIVELLE[c])
    for s in np.linspace(0,K.COURSE_ARBRE,7): P=K.axe_manivelle(c,s); A=K._pt(K.m_porte(c,K.angle_porte(c,s)),K._accroche(c)); print("  sigma %5.1f manivelle"%s,P,"accroche",A,"porte %.1f"%K.angle_porte(c,s))
print("bras de came : repos incl %.1f deg, fin %.1f ; distance galet-arbre a l'engagement et a la fin"%(K._incl_came(K.ENGAGE),K._incl_came(K.RENTREE)))
for phi in (82,85,90,95,100,105,109.5):
    g=K._pt(K.rx(phi,K.PIVOT),K.t(*K.GALET_T)); print(phi,np.round(g,2),"dist %.2f"%np.hypot(g[1]-K.ARBRE[1],g[2]-K.ARBRE[2]),"arbre %.1f"%K.angle_arbre(phi))
# encombrement jambe rentree : points de T -> H
J=K.rx(K.RENTREE,K.PIVOT); D=-K.DETENTE
for n,X in [("phare centre",K.PHARE_T),("phare bas",(1.82,19.23-2.35,4.62+.6)),("phare haut",(1.82,19.23+2.3,4.62-.5)),("genou",(0,)+tuple(K._compas(D)[0])),("jupe av",(0,K.Y_JUPE,2.5)),("collier av",(0,13,3.0)),("axe verin",K.AXE_VERIN_T),("sommet",(0,K.Y_SOMMET,0)),("sommet av",(0,K.Y_SOMMET,2.1)),("sommet ar",(0,K.Y_SOMMET,-2.1)),("bras tourillon",K.PIVOT_T),("tete fourche ar",(0,8+D,-2)),("tete fourche av",(0,8+D,3)),("coude fourche",(4.6,8+D,0)),("bout essieu",(4.95,D,.29)),("jupe ar",(0,15,-2.7)),("galet",K.GALET_T)]:
    P=K._pt(J,K.t(*X)); print("%-18s"%n,P,"ventre %.2f"%K.y_ventre(P[2]))
