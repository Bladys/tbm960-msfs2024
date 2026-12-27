from mes import *
import calage as C
n=np.array([.857,.515,0]); t=np.array([-.515,.857,0])
def h(P,o): d=P-o; return "(w %.2f; h %.2f)"%(-P[2],d@t)
for dec in (0.,.3):
    o=np.array([11.87,-15.12,0])+dec*n
    print("decalage",dec)
    print(" N2PD haut ", " ".join(h(plan(*px("n4",*q),o,n,dist=False),o) for q in ((205,262),(400,297),(600,333))))
    print(" N2PD bas  ", " ".join(h(plan(*px("n4",*q),o,n,dist=False),o) for q in ((190,503),(400,543),(655,592))))
    print(" N2PD rond ", " ".join(h(plan(*px("n4",*q),o,n,dist=False),o) for q in ((388,338),(388,492),(317,415),(462,400),(590,375),(590,530))))
    print(" N2PD butee, points ", " ".join(h(plan(*px("n4",*q),o,n,dist=False),o) for q in ((233,483),(183,473),(208,455),(229,458),(513,347))))
    E=np.linalg.inv(K.E0)
    for v,L in (("ho_escalier",dict(haut=[(450,505),(560,505.5),(600,506),(720,507)],bas=[(470,603),(600,602),(740,600)],rond=[(556,510),(556,578),(522,543),(590,545)])),("dh_escalier",dict(haut=[(470,502),(560,503),(680,500)],bas=[(490,596),(600,596),(700,594)]))):
        q=C.PH["vues"][v]; cam2=C.PH["cameras"][q["photo"]]; k=1200/q["w"]
        def ry(x,y): X_=np.array([(x/k+q["x0"]-cam2["w"]/2)/cam2["f"],(y/k+q["y0"]-cam2["h"]/2)/cam2["f"],1.])@np.array(cam2["R"]); p0=(E@np.r_[cam2["pos"],1])[:3]; d=E[:3,:3]@X_; s=np.dot(o-p0,n)/np.dot(d,n); return p0+s*d
        for nom,pts in L.items(): print(" ",v,nom," ".join(h(ry(*p),o) for p in pts))
