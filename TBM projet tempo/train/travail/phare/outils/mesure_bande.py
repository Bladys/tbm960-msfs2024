# profondeur de la bande du collier, des pattes et des etriers, dans le repere du phare L
from repere import *
sg=lambda x,y:(1820.5+x/4,3174.2+y/4); sd=lambda x,y:(1960.5+x/4.5,3214.2+y/4.5)
g=lambda x,y:(1340.5+728+x/12,3114.2+170+y/12); d=lambda x,y:(1340.5+828+x/12,3114.2+170+y/12)
def cyl(q,R):
    """rayon du pixel q coupe avec le cylindre de rayon R autour de l'axe du phare : point le plus proche de la camera"""
    o,dd=rayon([q]); a=(np.ravel(o)-G0)@BT; b_=(dd@BT)[0]; A=b_[0]**2+b_[1]**2; B_=a[0]*b_[0]+a[1]*b_[1]; C_=a[0]**2+a[1]**2-R*R; D=B_*B_-A*C_
    if D<0: return None
    s=(-B_-math.sqrt(D))/A; return a+s*b_
def L_plan(q,z=0.0): return dans_L([q],z)[0]
cam=T2L(rayon([(0,0)])[0])[0]; print("camera dans L",np.round(cam,3))
print("bas de la bande (arete arriere) : R=2.39 puis 2.41")
for nom,q in [("g1",sg(613,365)),("g2",sg(800,455)),("g3",sg(1030,548)),("g4",sg(1240,605)),("d0",sd(300,370)),("d1",sd(530,447)),("d2",sd(775,495)),("d3",sd(1090,480)),("d4",sd(1290,421)),("d5",sd(1420,385)),("d6",sd(1530,345))]:
    print(nom,[None if p is None else np.round(p,3).tolist() for p in (cyl(q,2.37),cyl(q,2.39),cyl(q,2.41))])
print("coin levre / bande (ligne plus sombre)")
for nom,q in [("g1",sg(700,370)),("g2",sg(900,460)),("g3",sg(1100,535)),("d3",sd(1100,415)),("d4",sd(1300,360)),("d5",sd(1500,290))]:
    print(nom,[None if p is None else np.round(p,3).tolist() for p in (cyl(q,2.37),cyl(q,2.39),cyl(q,2.41))])
print("pattes, plan z = -.05, -.15, -.25")
for nom,q in [("patte g, haut g",g(800,330)),("patte g, haut d",g(868,330)),("patte g, bas g",g(815,1085)),("patte g, bas d",g(880,1110)),("patte g, arriere bas",g(938,1000)),("patte d, haut g",d(275,310)),("patte d, haut d",d(345,310)),("patte d, bas g",d(245,1040)),("patte d, bas d",d(335,1050)),("bout de vis g",g(280,820)),("vis dessus",g(1100,722)),("vis dessous",g(1100,905)),("ecrou haut g",g(565,520)),("ecrou haut d",g(755,505)),("ecrou bas g",g(600,985)),("tete vis, dessus",d(430,530)),("tete vis, bas",d(420,960)),("tete vis, droite",d(545,750)),("fente haut g",g(885,90)),("fente haut d",d(238,75)),("fente bas g",g(855,280)),("fente bas d",d(300,270))]:
    print("%-22s"%nom,[np.round(L_plan(q,z),3).tolist() for z in (0,-.15,-.3)])
print("anneau arriere vu dans la fente")
for nom,q in [("haut",g(1100,300)),("bas",g(1100,395))]: print(nom,[None if p is None else np.round(p,3).tolist() for p in (cyl(q,2.20),cyl(q,2.30),cyl(q,2.36))])
