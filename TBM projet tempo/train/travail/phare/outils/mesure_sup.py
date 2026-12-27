# points du support lus dans les agrandissements -> repere T, par hypothese de plan
from repere import *
sg=lambda x,y:(1820.5+x/4,3174.2+y/4); sd=lambda x,y:(1960.5+x/4.5,3214.2+y/4.5)
g=lambda x,y:(1340.5+728+x/12,3114.2+170+y/12); d=lambda x,y:(1340.5+828+x/12,3114.2+170+y/12)
def avant(nom,q,Z): P=sur_plan([q],(0,0,Z),(0,0,1))[0]; print("%-46s Z=%.2f : X %+.3f Y %.3f"%(nom,Z,P[0],P[1])); return P
def dessous(nom,q,Y): P=sur_plan([q],(0,Y,0),(0,1,0))[0]; print("%-46s Y=%.3f : X %+.3f Z %.3f"%(nom,Y,P[0],P[2])); return P
def cote(nom,q,X): P=sur_plan([q],(X,0,0),(1,0,0))[0]; print("%-46s X=%.3f : Y %+.3f Z %.3f"%(nom,X,P[1],P[2])); return P
print("camera",np.round(rayon([(0,0)])[0],2))
for Zf in (2.92,3.05):
    print("--- face avant du support a Z",Zf)
    avant("nervure : bord droit de l'avion",sg(246,700),Zf); avant("joint nervure / plaque",sg(464,700),Zf); avant("plaque : bord interieur (haut)",sg(613,560),Zf); avant("plaque : bord interieur (bas)",sg(618,1100),Zf)
    avant("plaque : bas du front",sg(540,1196),Zf)
    a=avant("bras : dessus, pres de la plaque",sg(700,774),Zf); avant("bras : dessus, bout",sd(1180,683),Zf); b=avant("bras : dessous, pres de la plaque",sg(760,908),Zf); c=avant("bras : dessous, bout",sd(1200,835),Zf); avant("bras : bout",sd(1251,760),Zf)
    dessous("bras : arete arriere du dessous, gauche",sg(760,1004),b[1]); dessous("bras : arete arriere du dessous, milieu",sd(800,944),(b[1]+c[1])/2); dessous("bras : arete arriere du dessous, bout",sd(1215,934),c[1])
    p=avant("plaque : bas",sg(560,1196),Zf); dessous("plaque : arete arriere du bas",sg(560,1291),p[1])
    dessous("ecrou nylstop : arete avant du dessus",sd(1035,864),c[1]); dessous("ecrou : coin gauche",sd(868,905),c[1]); dessous("ecrou : coin droit",sd(1174,905),c[1])
    dessous("rivet du bras (centre de la tete)",sg(870,960),b[1])
    avant("etrier gauche : dehors, haut",sd(530,470),Zf); avant("etrier gauche : dedans, haut",sd(580,470),Zf); avant("etrier gauche : bout du pied",sd(176,668),Zf); avant("etrier gauche : dessus du pied",sd(300,641),Zf)
    avant("etrier droit : dedans, haut",d(1092,420),Zf); avant("etrier droit : dehors, haut",d(1205,420),Zf); avant("etrier droit : dessus du pied",d(700,828),Zf); avant("etrier droit : dessous du pied",d(700,950),Zf)
    Q=avant("etrier droit : dessous, arete avant",d(850,950),Zf); dessous("etrier droit : dessous, arete arriere",d(850,1190),Q[1]); Q=avant("etrier droit : flanc, avant",d(1205,600),Zf); cote("etrier droit : flanc, arriere",d(1296,600),Q[0])
    avant("lame int. gauche, bord g",g(275,600),Zf); avant("lame int. gauche, bord d",g(368,600),Zf); avant("lame int. droite, bord g",d(970,400),Zf); avant("lame int. droite, bord d",d(1050,400),Zf); avant("barrette : bout",d(920,745),Zf); avant("barrette : dessus",d(800,692),Zf); avant("barrette : dessous",d(800,802),Zf)
    avant("pied droit : bout gauche",g(430,920),Zf)
