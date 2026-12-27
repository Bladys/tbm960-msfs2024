import planche as P, numpy as np
a=np.array
def v(oo,vi,g,t,**e): return (e,a(oo,float),a(vi,float),g,t)
G=(8.6,13,-128); Gv=(9.2,6.6,-114.4); FP=(12.6,11,-126); FPv=(12.6,5.3,-114.8); Q=(2.,16,-134); Qv=(0,3.2,-119.6); S=(0,6,-137); Sv=(0,-1.5,-123)
L=[v(G,Gv,.26,"train DN",sans=P.CACHE+("POSTE_VOLANT_G",)), v(G,Gv,.26,"train 10 % (tire)",POSTE_TRAIN=10,sans=P.CACHE+("POSTE_VOLANT_G",)), v(G,Gv,.26,"train 50 %",POSTE_TRAIN=50,sans=P.CACHE+("POSTE_VOLANT_G",)), v(G,Gv,.26,"train UP",POSTE_TRAIN=100,sans=P.CACHE+("POSTE_VOLANT_G",)),
   v(FP,FPv,.22,"frein de parc ON",sans=P.CACHE+("POSTE_VOLANT_G",)), v(FP,FPv,.22,"frein de parc relache",POSTE_FREIN_PARC=0,sans=P.CACHE+("POSTE_VOLANT_G",)), v(Q,Qv,.42,"gaz IDLE, volets UP"), v(Q,Qv,.42,"gaz MAX, volets TO",POSTE_GAZ=100,POSTE_VOLETS=50),
   v(Q,Qv,.42,"gaz REV, gachette levee, volets LDG",POSTE_GAZ=0,POSTE_GACHETTE=100,POSTE_VOLETS=100), v((-6,9,-128),(0,3.6,-119),.30,"gaz IDLE, de droite"), v((-6,9,-128),(0,3.6,-119),.30,"gaz IDLE, gachette levee",POSTE_GACHETTE=100), v((-6,9,-128),(0,3.6,-119),.30,"gaz REV",POSTE_GAZ=0,POSTE_GACHETTE=100),
   v(S,Sv,.30,"selecteur L"), v(S,Sv,.30,"selecteur R",POSTE_SELECTEUR=50), v(S,Sv,.30,"selecteur OFF",POSTE_SELECTEUR=100), v(Q,(1.4,3.9,-116),.16,"GND FEATHER : garde ouverte, ON",POSTE_GND_FEATHER_GARDE=100,sans=P.CACHE[:4])]
P.planche(L,4,"p3_planche.jpg")
