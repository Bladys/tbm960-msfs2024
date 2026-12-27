import planche as P, numpy as np
a=np.array
def v(oo,vi,g,t,**e): return (e,a(oo,float),a(vi,float),g,t)
O=(12.6,22.3,-142.5); import vue as V; Ov=V.direction(a(O),-5.4,6); C=(0,24,-142); Cv=(0,28.5,-127)
L=[v(O,Ov,.45,"pilote : pare-soleil releves"), v(O,Ov,.45,"pilote : pare-soleil a 50 %",POSTE_PARE_SOLEIL_G=50), v(O,Ov,.45,"pilote : pare-soleil abaisse",POSTE_PARE_SOLEIL_G=100), v(C,Cv,.62,"centre : releves"),
   v(C,Cv,.62,"centre : abaisses",POSTE_PARE_SOLEIL_G=100,POSTE_PARE_SOLEIL_D=100), v((40,-3,-118),(12,-5,-105),.42,"pedales de cote, neutre",fuselage=False), v((40,-3,-118),(12,-5,-105),.42,"pedales de cote, gauche en avant",fuselage=False,POSTE_PALONNIER=0), v((40,-3,-118),(12,-5,-105),.42,"pedales de cote, freins",fuselage=False,POSTE_FREIN_G=100,POSTE_FREIN_D=100),
   v((5,9,-108),(0,4.2,-118),.30,"manette vue de l'avant, IDLE",fuselage=False), v((5,9,-108),(0,4.2,-118),.30,"manette vue de l'avant, gachette levee",fuselage=False,POSTE_GACHETTE=100), v((-9,8,-122),(-3,3,-120),.42,"volets UP, de cote",fuselage=False), v((9,9,-124),(3.2,1.4,-117.4),.42,"molette de profondeur",fuselage=False)]
P.planche(L,4,"p5_soleil.jpg")
