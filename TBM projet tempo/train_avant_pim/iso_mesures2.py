import math
k=math.sqrt(2/3); D=2*8.546; c30=math.cos(math.radians(30)); th=math.radians(14.9)
ax=(math.sin(th),-math.cos(th)); axle=(78.0,459.92)
def pos(p,l=0.0):
    dx,dy=p[0]-axle[0],p[1]-axle[1]; f=l-dx/(c30*k); u=(l+f)*0.5-dy/k
    return -(f*ax[0]+u*ax[1])/D, (f*(-ax[1])+u*ax[0])/D
for nm,p in [("axe transversal avant, milieu des deux oreilles",(80.8,431.85)),("oreille droite",(79.3,431.0)),("oreille gauche",(82.3,432.7))]:
    print(nm, "hauteur %.2f D, avant %.2f D"%pos(p))
# axe transversal : decalage lateral des oreilles si le milieu est dans le plan de la jambe
print("ecart des oreilles %.2f D" % (math.hypot(3.0,1.7)/k/D))
print("diametre de l'axe transversal %.3f D" % (1.36/D))
# ergot lateral gauche au niveau de la jupe
print("ergot gauche : longueur visible %.2f D, bout rond diametre %.3f D" % (math.hypot(1.8,1.11)/k/D, 1.16/D))
# bras de fourche : decalage lateral de l'axe du bras
def arm(xa,ya):
    t=(axle[0]-85.59)/(axle[1]-422.72)      # pente de l'axe de jambe sur la page
    # xa = axe(ya-0.5*k*d)+c30*k*d
    d=(xa-(axle[0]+t*(ya-axle[1])))/(c30*k-t*0.5*k); return d/D
print("bras de fourche, decalage a gauche %.3f D" % arm(82.1,457.5))
print("bout d'essieu, distance au plan de roue %.3f D" % ((math.hypot(2.51,1.40)+math.hypot(3.31,1.91)/2)/k/D))
# cadre rouge de direction
print("cadre rouge : largeur %.2f D" % (math.hypot(11.84,6.30)/k/D), "hauteur le long de la jambe %.2f D" % abs(pos((79.53,420.65))[0]-pos((78.13,425.65))[0]))
mh=pos((85.45,423.80)); mb=pos((84.1,428.85)); print("milieu cote haut", [round(v,2) for v in mh], "milieu cote bas", [round(v,2) for v in mb])
for Dmm in (346.7,353.7,360.7): print("D=%.0f mm :"%Dmm, {n:round(v*Dmm) for n,v in dict(haut=2.43,tourillons=2.24,axe_avant=1.89,jupe=1.32,collier=1.16,bague_fourche=0.71,tube_visible=0.45,envergure_tourillons=0.87,d_haut=0.30,d_corps=0.247,d_tube=0.139,d_bras=0.131,offset_bras=0.267,bout_essieu=0.343).items()})
