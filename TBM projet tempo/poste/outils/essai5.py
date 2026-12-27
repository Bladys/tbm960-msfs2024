import planche as P, numpy as np
a=np.array
def v(oo,vi,g,t,**e): return (e,a(oo,float),a(vi,float),g,t)
O=(12.6,22.3,-142.5); Ov=(12.6,12,-118); C=(0,24,-141); Cv=(0,9,-117); S=(3.,14,-128); Sv=(12.3,8.2,-116); PE=(11.4,6,-118); PEv=(11.4,-6,-105)
L=[v(O,Ov,.50,"volant au repos"), v(O,Ov,.50,"pousse",POSTE_VOLANT_TANGAGE=0), v(O,Ov,.50,"tire",POSTE_VOLANT_TANGAGE=100), v(O,Ov,.50,"roulis gauche",POSTE_VOLANT_ROULIS=0),
   v(O,Ov,.50,"roulis droite, tire",POSTE_VOLANT_ROULIS=100,POSTE_VOLANT_TANGAGE=100), v(C,Cv,.62,"les deux volants, roulis droite 60 %",POSTE_VOLANT_ROULIS=80), v(S,Sv,.42,"tube, volant pousse",POSTE_VOLANT_TANGAGE=0), v(S,Sv,.42,"tube, volant tire",POSTE_VOLANT_TANGAGE=100),
   v(PE,PEv,.55,"palonniers au neutre"), v(PE,PEv,.55,"palonnier a gauche",POSTE_PALONNIER=0), v(PE,PEv,.55,"palonnier a droite",POSTE_PALONNIER=100), v(PE,PEv,.55,"freins serres",POSTE_FREIN_G=100,POSTE_FREIN_D=100),
   v((22,-1,-117),(16.4,-6,-105),.45,"pedale gauche de cote, neutre"), v((22,-1,-117),(16.4,-6,-105),.45,"pedale gauche de cote, freinee",POSTE_FREIN_G=100), v((22,-1,-117),(16.4,-6,-105),.45,"pedale gauche en avant",POSTE_PALONNIER=0), v((22,-1,-117),(16.4,-6,-105),.45,"pedale gauche en arriere",POSTE_PALONNIER=100)]
P.planche(L,4,"p4_volants.jpg")
