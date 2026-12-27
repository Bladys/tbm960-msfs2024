# tout le support et le collier dans le repere C du phare (sans roulis) : pose des plans, puis points
from repere import *
BC=U3@base(roulis=0.0); T2C=lambda P:(np.atleast_2d(np.asarray(P,float))-G0)@BC; C2T=lambda P:G0+np.atleast_2d(np.asarray(P,float))@BC.T
print("axes C dans T : x",np.round(BC[:,0],4),"y",np.round(BC[:,1],4),"n",np.round(BC[:,2],4)); camC=T2C(rayon([(0,0)])[0])[0]; print("camera C",np.round(camC,3))
sg=lambda x,y:(1820.5+x/4,3174.2+y/4); sd=lambda x,y:(1960.5+x/4.5,3214.2+y/4.5); g=lambda x,y:(1340.5+728+x/12,3114.2+170+y/12); d=lambda x,y:(1340.5+828+x/12,3114.2+170+y/12)
yC=BC[:,1]
def surC(nom,q,z): P=T2C(sur_plan([q],C2T((0,0,z))[0],BC[:,2]))[0]; print("%-44s z=%.2f : x %+.3f y %+.3f"%(nom,z,P[0],P[1])); return P
def surY(nom,q,y): P=sur_plan([q],C2T((0,y,0))[0],yC); c=T2C(P)[0]; print("%-44s y=%.3f : x %+.3f z %+.3f   T %s"%(nom,y,c[0],c[2],np.round(P[0],3))); return c
f=T2C((1.95,17.09,2.92))[0]; print("dessus du bras, arete avant, dans C",np.round(f,3)); y0=f[1]; zf=f[2]
print("dessous du bras, arete avant",np.round(T2C((1.6,16.822,2.92))[0],3)); y1=T2C((1.6,16.822,2.92))[0][1]
for nom,q in (("dessous du bras, arete ar. g",sg(760,1004)),("  milieu",sd(800,944)),("  bout",sd(1215,934)),("ecrou, avant du dessus",sd(1035,864)),("ecrou coin g (+4 px)",sd(868,887)),("ecrou coin d (+4 px)",sd(1174,887)),("queue du rivet",sg(870,965))): surY(nom,q,y1)
y2=T2C((.33,16.271,2.92))[0][1]; surY("plaque, arete arriere du bas",sg(560,1291),y2)
for z in (zf,):
    for nom,q in (("etrier g : dehors",sd(530,470)),("etrier g : dedans",sd(580,470)),("etrier g : bout du pied",sd(176,668)),("etrier g : dessus du pied",sd(300,641)),("etrier d : dedans",d(1092,420)),("etrier d : dehors",d(1205,420)),("etrier d : dessus du pied",d(700,828)),("etrier d : dessous du pied",d(700,950)),("barrette : bout",d(920,745)),("barrette : dessus",d(800,692)),("barrette : dessous",d(800,802)),("pied droit : bout gauche",g(430,920)),("coude g : centre",sd(470,590)),("coude d, interieur a 45",d(1010,790)),("fil : haut",d(1010,300)),("fil : fin de la gaine",d(985,490)),("fil : bas",d(985,720))): surC(nom,q,z)
for z in (-.05,-.2,-.35):
    for nom,q in (("patte g, haut",g(834,330)),("patte g, bas",g(850,1100)),("patte d, haut",d(310,310)),("patte d, bas",d(290,1045)),("vis, axe",g(1100,810)),("vis, bout g",g(280,820)),("ecrou, haut",g(660,512)),("ecrou, bas",g(680,990)),("ecrou, bord g",g(580,750)),("ecrou, bord d",g(757,750)),("tete, centre",d(430,745)),("tete, dehors",d(545,750)),("tete dedans",d(335,750))): surC(nom,q,z)
for nom,q in (("patte g : coin arriere bas",g(938,1000)),):
    for z in (-.2,-.35,-.5): surC(nom,q,z)
