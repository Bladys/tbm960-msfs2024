# TBM 960 (AOPA nov. 2024, photo de face exacte 6590x4472) : positions laterales et hauteurs des pieces du train principal
import numpy as np
np.set_printoptions(suppress=True,precision=2,linewidth=170)
k=7.404; t=np.arctan((2750.9-2734.6)/(3888.9-2762.0))   # echelle px/po (voie officielle 152.52 po), roulis de l'image
U=np.array([np.sin(t),-np.cos(t)]); X=np.array([np.cos(t),np.sin(t)])
W={'G':np.array([3890.1,2695.5]),'D':np.array([2760.8,2679.2])}; S={'G':1,'D':-1}
sol=7.5
def m(c,p): d=np.array(p,float)-W[c]; return S[c]*(d@X)/k,(d@U)/k   # exterieur +, hauteur au dessus de l'axe de roue
g12=lambda cx,cy:(3855+cx/12,2485+cy/12); d12=lambda cx,cy:(2715+cx/12,2470+cy/12)
g5=lambda cx,cy:(3830+cx/5.6,2450+cy/5.6); d5=lambda cx,cy:(2670+cx/5.6,2440+cy/5.6)
P=[('bas du fut, coin interieur',g12(210,1140),d12(785,1135)),('fut bord interieur (milieu)',g12(222,780),d12(775,780)),('fut bord exterieur (milieu)',g12(540,700),d12(462,680)),
('chrome bord interieur',g12(288,1210),d12(690,1260)),('chrome/compas bord exterieur',g12(510,1240),d12(490,1230)),('collier haut, coin interieur',g12(225,1350),d12(765,1365)),('collier bas, coin interieur',g12(215,1580),d12(755,1605)),
('oeil de tige: bord exterieur extreme',g12(725,410),d12(295,400)),('oeil de tige: haut',g12(600,300),d12(360,315)),('tige verin au ras du fut (axe)',g12(195,372),d12(800,373)),('tige verin plus a l interieur (axe)',g5(0,358),d5(880,331)),
('peau aile, point bas, cote interieur',g12(170,222),d12(840,228)),('peau aile, cote porte',g12(960,150),d12(40,105)),
('porte jambe haut, face ext',g5(592,265),d5(268,240)),('porte jambe bas, face ext',g5(672,1405),d5(165,1385)),('porte jambe bas, face int',g5(640,1405),d5(208,1370)),('porte jambe bas, arete la plus basse',g5(660,1425),d5(180,1405)),
('porte basse haut, face ext',g5(583,940),d5(285,940)),('porte basse milieu, face ext',g5(592,1300),d5(256,1250)),('porte basse bas, face ext',g5(597,1520),d5(240,1490)),('porte basse, arete la plus basse',g5(560,1535),d5(280,1510)),
('biellette porte, bout interieur',g12(670,1060),d12(325,1025)),('biellette porte, bout exterieur',g12(945,1245),d12(35,1250)),
('durite haute (noire), axe',g12(680,650),d12(318,650)),('durite basse devant fourche, axe',g5(490,1040),d5(350,1000)),
('fourche: face ext pres du haut',g5(500,1000),d5(305,960)),('bas du frein',g5(480,1525),d5(360,1500)),('pneu haut',g5(320,990),d5(515,965)),('pneu bas',g5(305,1685),d5(525,1650))]
if __name__=='__main__':
    print('roulis image %.2f deg'%np.degrees(t))
    print('%-40s   gauche (ext, h)      droite (ext, h)      moyenne   h au dessus du sol'%'piece')
    for n,a,b in P:
        A=m('G',a); B=m('D',b); M=(np.array(A)+np.array(B))/2; print('%-40s %6.2f %6.2f     %6.2f %6.2f     %6.2f %6.2f   %6.2f'%(n,*A,*B,*M,M[1]+sol))
    for nm,i,j in (('porte de jambe',13,14),('porte basse',17,19)):
        for c,z in (('G',1),('D',2)):
            a=m(c,P[i][z]); b=m(c,P[j][z]); print('inclinaison',nm,c,'%.1f deg (pied vers exterieur)'%np.degrees(np.arctan2(b[0]-a[0],a[1]-b[1])))
