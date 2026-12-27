import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes")
from puits import *
np.set_printoptions(precision=2,suppress=True)
q=Z["q"]; FR=list(Z["FR"]); k=FR.index(410.0); w=q[6*k:6*k+6]; I=q[-3:]; C=Cam(w,I)
g=lambda x,y:((1160+x/71.0*40)/1.5,(200+(y-35)/71.0*40)/1.5)          # pixel de q6gymc -> pixel de z1ljcq (1280)
def P(n,L,v=.14):
    print(n)
    for m,p in L.items():
        p=g(*p); r=[C.sur_porte(p,-1,v,d) for d in (74,78,82,86)]
        print("   %-22s px (%.0f,%.0f)  "%(m,*p)+"  ".join("?" if s is None else "%.2f %.2f"%tuple(s) for s in r))
P("fente",dict(gauche=(1000,160),milieu=(1055,143),droite=(1108,131),droite_bas=(1108,143)))
P("bande",dict(haut_g=(770,175),haut_d=(1050,35),bord_1=(1090,68),bord_2=(1140,105),bord_3=(1180,140),bord_4=(1225,180),bord_5=(1260,200)))
P("lame",dict(bas_g=(487,465),bas_d=(800,305),haut_g=(425,378),haut_d=(735,197),coin_d=(800,262),axe_ar=(780,213)))
P("rampe",dict(crete_g=(430,500),crete_m=(800,340),crete_d=(1100,190),pied_g=(430,540),pied_m=(800,390),pied_d=(1100,250)))
P("latte",dict(bout=(420,430),bas=(395,465)))
