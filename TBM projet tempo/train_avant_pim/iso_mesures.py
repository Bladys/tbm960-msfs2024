# Mesures dans la vue isometrique de la jambe (figure 7.4.4, manuel TBM 980). Unite : diametre du pneu dessine, D = 2 x 8.546 pt
import numpy as np, math
k = math.sqrt(2/3); D = 2*8.546
c30, s30 = math.cos(math.radians(30)), 0.5
def proj(f,l,u): return np.array([(l-f)*c30*k, ((l+f)*s30-u)*k])        # avant, gauche, haut -> page (x droite, y bas)
def inv(dx,dy,l=0.0):                                                      # page -> avant, haut pour un ecart lateral connu
    f = l - dx/(c30*k); u = (l+f)*s30 - dy/k; return f,u
top = np.array([85.59,422.72]); axle_near = np.array([79.66,460.88]); axle_far = axle_near-np.array([3.31,1.91]); axle = (axle_near+axle_far)/2
print("axe roue, plan median", axle.round(2))
f,u = inv(*(axle-top)); L = math.hypot(f,u); th = math.degrees(math.atan2(f,-u))
print("haut du corps -> axe de roue : %.2f D, inclinaison %.1f deg vers l'avant en bas" % (L/D, th))
def tilt(p,q):
    f,u = inv(q[0]-p[0], q[1]-p[1]); return math.degrees(math.atan2(f,-u))
for nm,p,q in [("corps, bord gauche avion",(85.79,432.56),(85.09,436.07)),("tube, bord",(82.67,442.00),(81.27,449.23)),("tube, autre bord",(79.66,445.01),(78.86,448.73)),
               ("bras de fourche int.",(81.67,454.55),(80.56,459.97)),("bras de fourche ext.",(83.88,454.95),(82.37,460.98))]:
    print("%-26s inclinaison %.1f deg" % (nm, tilt(p,q)))
def width(p1,q1,p2):
    d = np.array(q1)-np.array(p1); d = d/np.linalg.norm(d); w = np.array(p2)-np.array(p1); return abs(d[0]*w[1]-d[1]*w[0])
print("diametre haut du corps %.3f D" % (2*2.563/D))
print("diametre corps milieu %.3f D" % (width((85.79,432.56),(85.09,436.07),(80.97,435.17))/D))
print("diametre tube coulissant %.3f D" % (width((82.67,442.00),(81.27,449.23),(79.66,445.01))/D))
print("diametre bras de fourche %.3f D" % (width((83.88,454.95),(82.37,460.98),(81.67,454.55))/D))
print("largeur bande de roulement %.3f D" % (math.hypot(3.31,1.91)/k/D))
print("cercle interieur (jante dessinee) %.3f D ; bout d'essieu %.3f D" % (2*5.220/D, 2*1.173/D))
ax = np.array([math.sin(math.radians(th)), -math.cos(math.radians(th))])   # avant, haut, vers le bas de la jambe
def onleg(p, l=0.0):
    f,u = inv(p[0]-axle[0], p[1]-axle[1], l); along = -(f*ax[0]+u*ax[1]); off = f*(-ax[1]) + u*ax[0]
    return along/D, off/D                                                   # hauteur au-dessus de l'axe de roue le long de la jambe, decalage vers l'avant
def mid(a,b): return ((a[0]+b[0])/2,(a[1]+b[1])/2)
for nm,a,b in [("tourillons, bouts droit et gauche",(78.3,423.1),(88.9,429.05)),("charniere haute du compas",(78.5,439.5),(82.4,441.3)),("genou du compas",(76.5,445.9),(78.0,446.6)),("charniere basse du compas",(75.8,450.15),(79.65,451.8))]:
    m = mid(a,b); h,o = onleg(m); w = math.hypot(b[0]-a[0],b[1]-a[1])/k/D
    print("%-36s hauteur %.2f D, decalage avant %.2f D, largeur laterale %.2f D" % (nm,h,o,w))
for nm,p in [("haut du corps",top),("bas de la jupe",(82.0,439.8)),("bas du collier tournant",(82.3,441.95)),("bague haute de la fourche",(80.35,449.0))]:
    print("%-36s hauteur %.2f D, decalage %.2f D" % ((nm,)+onleg(p)))
