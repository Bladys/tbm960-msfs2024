from camgen import *
# demi-largeur en fonction de la hauteur dans la cabine (vue de face)
dep=np.array([.01,.053,.097,.141,.185,.229,.273,.317,.361,.405,.449,.493,.537,.581,.625,.67,.98,1.15,1.20,1.62])
hw=np.array([.291,.351,.415,.476,.509,.541,.578,.597,.605,.618,.625,.640,.648,.657,.661,.662,.662,.650,.650,.30])
def skin(z,x=6.): return np.interp(1.01-z,dep,hw)*np.interp(x,[4.3,4.75,6.25,6.5,6.75,7.0,7.25],[.93,1,1,.985,.962,.943,.906])
def side(MM,uv):
    y=.66
    for _ in range(60):
        A=np.array([[MM[0,0],MM[2,0]],[MM[0,1],MM[2,1]]]); x,z=np.linalg.solve(A,np.array(uv)-MM[3]-MM[1]*y); y=.5*y+.5*skin(z,x)
    return x,z,y
P=[('pointe',(22,881),(.58,0,0)),('pb centre av',(517,512),(3.57,0,.49)),('pb centre ar',(618,389),(4.24,0,.89)),('pb G ext av',(652,574),(3.79,.60,.42)),('pb G ext ar',(724,437),(4.37,.47,.86)),
('vitre bas av',(710,555),(4.08,.655,.42)),('vitre bas ar',(817,478),(4.79,.655,.52)),('vitre haut ar',(806,413),(4.79,.56,.82)),('W1',(879,400),(5.175,.655,.60)),('W2',(980,343),(5.785,.655,.60)),('debut arete',(1135,74),(7.29,0,.99))]
M,s,r=fit_sim(P); print('echelle',round(s,3)); show(P,r)
M2,r2=fit_aff(P); show(P,r2)
Q=[('PORTE CABINE haut av',(989,248)),('haut av arrondi',(1001,230)),('haut ar arrondi',(1137,150)),('haut ar',(1166,153)),('bord av mi',(1023,320)),('bord av bas',(1036,480)),('coin bas av',(1045,498)),('marche',(1057,496)),('pointe bas',(1068,519)),('bas ar',(1166,398)),('bord ar mi',(1201,280)),('bord ar bas',(1199,357)),('encoche',(1133,419)),
('hublot porte centre',(1090,285)),('W2 bord ar',(1009,345)),('poignee av haut',(1077,359)),('poignee ar haut',(1134,329)),('poignee ar bas',(1135,343)),('poignee av bas',(1078,374)),
('PORTE PILOTE av bas',(705,650)),('av mi',(693,545)),('haut av',(750,416)),('haut ar',(806,397)),('ar mi',(832,478)),('ar bas',(808,575)),('bas ar',(771,615)),('poignee av',(769,548)),('poignee ar haut',(803,511)),('poignee ar bas',(806,527)),
('SOUTE av haut',(545,695)),('soute ar haut',(612,662)),('soute av bas',(542,775)),('soute ar bas',(607,750)),
('raccord aile ar',(1072,543)),('raccord av',(733,682))]
for nm,MM in (('sim',M),('aff',M2)):
    print(nm)
    for n,uv in Q:
        x,z,y=side(MM,uv); print(f'  {n:24s} arm {x:.2f} z {z:+.2f} y {y:.2f}')
