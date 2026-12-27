# positions des details du montant avant sur N330KT (camera cam_kt4) et N2PD, dans le plan a = constante
import sys; sys.path.insert(0,".")
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import kt_cam4 as Q; from kt_cam4 import *
q=np.load("cam_kt4.npy")
def kt(u,a):      # u : pixel de n330kt_ml_av
    o,d=rayd(q,cr(*u)); l=(a-o[2])/d[2]; return (o+l*d)[:2]
def n2(p,a): return plan_a(p,a)[:2]
c=lambda x,y:(960+x/2,1180+y/2)      # vues/bo2.jpg -> n330kt_ml_av
e=lambda x,y:(560+x/2,1240+y/2)      # vues/bo1.jpg -> n2_rampe
print("camera",np.round(q,3).tolist())
KT={"vis haut (rondelle)":c(368,140),"b rondelle":c(395,540),"c bande":c(220,555),"d vis basse":c(390,795),"rivet":c(230,735),"rivet bas":c(262,1010),"rivet haut":c(205,62),"platine haut g":c(290,55),"platine haut d":c(460,60),"bord d haut":c(475,100),"bord d bas":c(475,345),"fente haut":c(290,10),"fente milieu":c(302,470),"fente bas":c(305,860),"bas g":c(330,865),"bas d":c(500,860),"joint bord d haut":c(110,60),"joint bord d bas":c(150,600),"habillage bord d (arete claire) haut":c(690,100),"arete claire bas":c(790,700),"crochet anneau":c(500,590),"crochet point":c(525,648),"oblique bas":c(345,1025),"oblique milieu":c(600,890),"oblique haut":c(800,782)}
N2={"b rondelle":e(365,255),"c bande":e(236,268),"d vis basse":e(330,600),"fente haut":e(294,170),"fente bas":e(300,680),"montant bord d haut":e(415,100),"montant bord d":e(425,480),"encoche haut":e(440,690),"encoche bas":e(440,735),"montant bord g":e(55,300),"joint bord d":e(190,300),"crochet":e(600,275),"potence haut g":e(445,515),"potence haut d":e(645,375),"potence bas g":e(425,775),"potence bas m":e(600,660),"potence bas d":e(780,540)}
for t,D,f in (("N330KT",KT,kt),("N2PD",N2,n2)):
    for n,p in D.items(): print("%-7s %-38s"%(t,n)," ".join("a %.2f:(%6.2f;%6.2f)"%(a,*f(p,a)) for a in (-195.7,-195.9,-196.1,-196.3,-196.6)))
