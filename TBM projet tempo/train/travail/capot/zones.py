from base import *
f=lambda P: np.round(np.asarray(P,float),2)
print("BIELLE_DIR_AV",f(K.BIELLE_DIR_AV),"RELAIS a,b,p",f(K.RELAIS_A),f(K.RELAIS_B),f(K.RELAIS_P),"PEDALES",f(K.PEDALES_LOIN))
print("LIAISON D",f(K.bout_liaison(-1)),"G",f(K.bout_liaison(1)))
print("DIR_ARBRE",K.DIR_ARBRE,"DIR_V2",K.DIR_V2,"DIR_LIAISON",K.DIR_LIAISON)
# course de la bielle de direction : braquage de -28 a 28
for b in (-28,-14,0,14,28):
    M=K.etat(1,0,b,0); p=K._pt(M["LEVIER_GALET_D"],K.BIELLE_DIR_AV); q=K._pt(M["LEVIER_RELAIS"],K.RELAIS_B); l=K._pt(M["LEVIER_GALET_D"],K.bout_liaison(-1)); g=K._pt(M["LEVIER_GALET_G"],K.bout_liaison(1)); print(b,"bielle",f(p),f(q),"liaison D",f(l),"G",f(g))
for a in (-45,-50,-55,-60,-65,-70,-73): print("peau y(0,7,11,13,15,17)",a,f([yp(x,a) for x in (0,7,11,13,15,17)]),"charniere",round(K.x_charniere(a),2),"paroi",round(K.paroi_puits(a),2))
print({k:getattr(K,k) for k in dir(K) if k.startswith(("RELAIS","RESSORT","AMORT","PALIER","ARBRE","TETE","PIVOT"))})
