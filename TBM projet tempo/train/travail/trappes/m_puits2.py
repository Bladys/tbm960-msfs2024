import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes")
from puits import *
np.set_printoptions(precision=2,suppress=True)
q=Z["q"]; FR=list(Z["FR"]); k=FR.index(410.0); w=q[6*k:6*k+6]; I=q[-3:]; C=Cam(w,I)
def P(n,L):
    print(n)
    for m,p in L.items(): r=C.plan(p,(1,0,0),(-6.5,0,0)); s=C.sur_porte(p,-1,0.1); print("   %-26s px %s  plan x=-6,5 : y %.2f a %.2f   | porte (u,a) %s"%(m,p,r[1],r[2],None if s is None else s.round(2)))
P("charniere arriere",dict(axe_bout_ar=(1070,201),axe_bout_av=(928,262),plaque_haute_ar=(1068,155),plaque_haute_av=(924,235),lame_bas_ar=(1070,232),lame_bas_av=(948,293)))
P("porte",dict(coin_ar_haut=(1168,134),entaille=(1200,158),fin_entaille=(1262,212),bord_libre_a=(1265,455),bord_libre_b=(830,524),bord_libre_c=(640,547)))
P("poutre",dict(C_ar=(930,275),C_av=(741,385),B_ar=(741,400),B_av=(655,447),charn_mil_ar=(655,447),charn_mil_av=(630,466)))
P("plateau",dict(marche_haut=(820,403),marche_bas=(836,488),tampon=(1048,438),tampon2=(1120,435),bas_plateau_1=(836,488),bas_plateau_2=(1000,455),bas_plateau_3=(1265,420),haut_1=(870,335),haut_2=(940,300),haut_3=(700,455)))
P("ferrure",dict(coin_ar_bas=(670,493),coin_ar_haut=(669,460),bout_languette=(655,488),boulon_languette=(645,468)))
