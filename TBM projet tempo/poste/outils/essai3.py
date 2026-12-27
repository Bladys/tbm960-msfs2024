import planche as P, numpy as np
o=np.array([3.,24.5,-137.5]); m=lambda x,y=31.45:(x,y,-131.3-.59*(y-30.2))
def v(x,g,**e): t=e.pop("t"); oo=e.pop("o",o); return (e,oo if x>-6 else oo+(-6,0,0),m(x),g,t)
L=[v(.1,.20,t="repos : barre haute, SOURCE OFF, GEN OFF"), v(.1,.20,t="SOURCE BATT, GEN MAIN",POSTE_SOURCE=50,POSTE_GENERATRICE=50), v(.1,.20,t="SOURCE GPU, GEN ST-BY",POSTE_SOURCE=100,POSTE_GENERATRICE=100), v(.1,.20,t="barre basse",POSTE_BARRE_SECOURS=0),
   v(-3.6,.20,t="garde fermee, OFF",o=np.array([-1.,24.5,-137.5])), v(-3.6,.20,t="garde ouverte, OFF",POSTE_CAPOT_MOTEUR=100,o=np.array([-1.,24.5,-137.5])), v(-3.6,.20,t="garde ouverte, RUN, AUX ON",POSTE_CAPOT_MOTEUR=100,POSTE_MODE_MOTEUR=100,POSTE_AUX_BP=50,sans=P.LAMPES[1:2]+P.LAMPES[2:3],o=np.array([-1.,24.5,-137.5])), v(-3.6,.20,t="garde fermee, RUN, AUX AUTO, STARTER ON",POSTE_MODE_MOTEUR=100,POSTE_AUX_BP=100,POSTE_DEMARREUR=100,sans=P.LAMPES[0:1]+P.LAMPES[3:4],o=np.array([-1.,24.5,-137.5])),
   v(-7.6,.20,t="STARTER ON, AP/TRIMS ON",POSTE_DEMARREUR=100,POSTE_AP_TRIMS=100), v(-7.6,.20,t="AP OFF",POSTE_AP_TRIMS=50),
   v(8.6,.24,t="feux OFF",o=np.array([8.,24.5,-137.5])), v(8.6,.24,t="PULSE ON NAV ON STROBE ON, LDG",POSTE_PULSE=100,POSTE_NAV=100,POSTE_ECLATS=100,POSTE_FEUX_EXT=100,o=np.array([8.,24.5,-137.5])),
   v(9.6,.24,t="TAXI, TEST presse",POSTE_FEUX_EXT=45,POSTE_TEST=100,o=np.array([8.,24.5,-137.5])), v(5.,.24,t="PANEL 0, CABIN ON",POSTE_LUM_CABINE=100,o=np.array([6.,24.5,-137.5])), v(5.,.24,t="PANEL 100, ACCESS ON",POSTE_LUM_PANNEAU=100,POSTE_LUM_ACCES=100,o=np.array([6.,24.5,-137.5])), v(5.,.24,t="PANEL 50",POSTE_LUM_PANNEAU=50,o=np.array([6.,24.5,-137.5]))]
P.planche(L,4,"p2_plafond.jpg")
