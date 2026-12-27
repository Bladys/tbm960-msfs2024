import sys; exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v5/c2/rouge.py").read().split("res={}")[0])
A,L=arbres(0)
def vis(E):
    return visible(A,L,H(E))
e1=n(Mc-(Mc@ax)*ax); e2=n(Wg-(Wg@ax)*ax-(Wg@e1)*e1)
print("lignes : angle dans la section depuis la normale cabine M vers le milieu de la glace (deg) ; colonnes : elevation le long du montant (- = depuis le bas) ; %% du creux visible, a 0,7 m")
els=[-60,-45,-30,-15,0,15,30,45,60]
print("      "+" ".join("%5d"%e for e in els))
for th in (-20,0,10,20,30,35,40,45,55,65,75):
    r=[]
    for el in els:
        t,p=math.radians(th),math.radians(el); d=(e1*math.cos(t)+e2*math.sin(t))*math.cos(p)+ax*math.sin(p)
        r.append(vis(c0+d*.7/I))
    print("%5d "%th+" ".join("%5.1f"%x for x in r))
def ang(E):
    d=n(E-c0); return math.degrees(math.atan2(d@e2,d@e1)), math.degrees(math.asin(d@ax))
for k,E in (("oeil pilote",oeil),("rang 2 gauche",oeil+np.array([0,0,-1.0])/I),("zoom2",c0+n(n(Mc)*.6+np.array([0,-.55,0])-np.array([0,0,.45]))*.70/I),("ouv_photo",c0+n(n(Mc)*.85+np.array([0,-.35,0])-n(np.array([0,0,1]))*.15)*.75/I)):
    print(k,"angle %.0f, elevation %.0f"%ang(E),"distance %.2f m"%(np.linalg.norm(E-c0)*I))
    Ew=mat_porte(1.0)@H(E); print("    porte ouverte, meme vue liee a la porte : position monde (modele m x,y,z) =",np.round([Ew.x,Ew.z,-Ew.y],2))
