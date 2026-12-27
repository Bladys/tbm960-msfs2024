import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes")
from puits import *
np.set_printoptions(precision=2,suppress=True)
q=Z["q"]; FR=list(Z["FR"]); k=FR.index(410.0); w=q[6*k:6*k+6]; I=q[-3:]; C=Cam(w,I); print("camera",w.round(2),"I",I.round(3))
N=list(Z["N"]); X=q[66:66+3*len(N)].reshape(-1,3)
print("points :"); 
for n in ("lvE","rRt","rRb","clv1","clv2","clv3","clv4","rLp","rLt","rLb"): p=X[N.index(n)]; print(n,p.round(2),"px",C.px(p)[0].round(1))
c=-1
print("ligne de charniere droite modele : px a -48,-55,-60,-66,-70,-75,-80,-85,-87.3"); print(C.px([ouvre(c,0,0,a) for a in (-48,-55,-60,-66,-70,-75,-80,-85,-87.3)]).round(0).tolist())
print("bord libre modele"); print(C.px([ouvre(c,K.x_charniere(a)-.03,0,a) for a in (-48,-55,-60,-66,-70,-75,-80)]).round(0).tolist())
print("accroche D",C.px(ouvre(c,2.0,1.8,-69.3)).round(1),"levier",C.px(K._bout(c,0)).round(1))
# mesures sur la photo : nappe v donnee
for nom,p in dict(ferrure_coin_hd=(747,519-720+250) ,).items(): pass
