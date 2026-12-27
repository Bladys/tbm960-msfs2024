# coordonnees dans le plan de la jambe (x=0 : axe amortisseur ; a : avant ; h : haut depuis l'axe de roue) pour des points image du rendu
import sys, numpy as np
np.set_printoptions(suppress=True,precision=2,linewidth=170)
# f, al(deg), zw  (issus du balayage) ; axe amortisseur a x image 1442.6 ; echelle verticale commune
CAM={1700:(54.69,83.48),1850:(53.28,91.27),1950:(52.47,96.39),2050:(51.75,101.53)}
XS=1442.6; Y0=814.7
def pt(u,v,f,x=0.0):
    """intersection rayon image avec le plan lateral x (pouces, + exterieur) du repere jambe"""
    al,zw=CAM[f]; al=np.radians(al)
    X=np.array([np.sin(al),0,np.cos(al)]); A=np.array([np.cos(al),0,-np.sin(al)])   # exterieur, avant (camera : droite,haut,profondeur)
    S=np.array([(XS-960)/f*zw,0,zw])      # un point de l'axe amortisseur
    r=np.array([(u-960)/f,(540-v)/f,1.])
    # t*r = S + x*X + a*A + h*Y
    M=np.c_[r,-A,-np.array([0,1.,0])]; t,a,h=np.linalg.solve(M,S+x*X); return a,h-(540-Y0)/f*zw
if __name__=='__main__':
    P={'roue centre':(1442.6,814.7),'collier bas (axe)':(1442.6,614.5),'collier haut':(1442.6,554.5),'fut bas':(1442.6,390),
       'fut bague':(1442.6,349),'fut anneau sup':(1442.6,317),
       'bras: racine basse ext (coin 1435,300)':(1435,300),'bras: bord bas a 1530,270':(1530,270),'bras: bord bas 1640,190':(1640,190),'bras bord haut a 1500,240':(1500,240),'bras bord haut 1635,143':(1635,143),
       'bloc avant bas G':(1472,326),'bloc avant bas D':(1531,327),'bloc avant haut D':(1531,303),'bossage vis':(1496,315),
       'compas charn. haut (centre int.)':(1464,361),'compas sommet':(1529,464),'compas charn. bas':(1459,577.5),
       'fenetre coin bas':(1497,240),'fenetre coin haut G':(1485,152)}
    for k,(u,v) in P.items():
        print('%-42s'%k,' | '.join('f%d a=%6.2f h=%6.2f'%((f,)+tuple(pt(u,v,f))) for f in CAM))
