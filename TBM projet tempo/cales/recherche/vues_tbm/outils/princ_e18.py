"""cales des roues principales de N2PD sur la photo avant droite EBACE 2018"""
import numpy as np, json, sys, io, contextlib
sys.path.insert(0,sys.path[0]); from pose_e18 import coupe,proj
p=json.load(open(sys.path[0]+"/pose_e18.json")); mm=25.4
sol=lambda q:coupe(p,q,[0,1,0],0)[0]
def longueur(nom,a,b,bandes,somm=None):
    A,B=sol(a),sol(b); d=B-A; L=np.linalg.norm(d); u=d/L; print("%s : bord bas avant de %s a %s (po) = %.0f mm, angle avec l'essieu %.1f deg"%(nom,A.round(1),B.round(1),L*mm,np.degrees(np.arctan2(d[2],d[0]))))
    return A,u,L
def disque(nom,A,n,pts):
    """plan vertical de normale n passant par A"""
    n=n/np.linalg.norm(n); u=np.cross([0,1,0],n); X=coupe(p,np.array(pts),n,n@A); U=np.c_[(X-A)@u,X[:,1]]*mm; M=np.c_[2*U,np.ones(len(U))]; s=np.linalg.lstsq(M,(U**2).sum(1),rcond=None)[0]; print("   %s : largeur %.0f, hauteur %.0f mm ; diametre moyen %.0f ; centre a %.0f mm du bord avant, hauteur %.0f mm"%(nom,np.ptp(U[:,0]),np.ptp(U[:,1]),2*np.sqrt(s[2]+s[0]**2+s[1]**2),s[0],s[1])); return n,u
# --- roue droite, cale avant
A,u,L=longueur("roue droite, cale avant",(2730,2656),(2834,2637.5),None)
nD=u # normale de la face d'extremite = axe du bloc
disque("disque",A,nD,[(2691,2625),(2692.5,2617),(2696,2612.8),(2700,2611.5),(2704.5,2614),(2708,2620),(2709.2,2626),(2707.5,2632),(2704,2636.5),(2700,2638.2),(2696,2636),(2692.5,2631)])
# bande sur la face inclinee : plan contenant le bord bas (decale de l'arrondi) et incline de 60 deg vers l'arriere
w=np.cross(u,[0,1,0]); w=w/np.linalg.norm(w); w=w if w[2]<0 else -w   # vers le pneu (arriere)
def face(A,q,deg=60.5,rec=0.0):
    t=np.radians(deg); up=w*np.cos(t)+np.array([0,1,0])*np.sin(t); nf=np.cross(u,up); X=coupe(p,q,nf,nf@(A-w*rec)); return (X-A)@u*mm,(X-A)@up*mm,X[:,1]*mm
# le bord vif de la base est ~20 mm en avant du pied arrondi
q=np.array([(2717,2607),(2720.3,2619),(2826,2588),(2829.5,2600),(2724.5,2606),(2728.5,2613.5)],float)
for rec in (18/mm,):
    a,b,h=face(A,q,rec=rec); print("   bande : coins (le long, le long de la pente, hauteur) mm",[(round(x),round(y),round(z)) for x,y,z in zip(a,b,h)]); print("   longueur bande %.0f mm (haut), %.0f mm (bas) ; largeur %.0f / %.0f mm ; bout blanc %.0f a %.0f mm"%(a[2]-a[0],a[3]-a[1],np.hypot(a[0]-a[1],b[0]-b[1]),np.hypot(a[2]-a[3],b[2]-b[3]),a[4]-a[0],a[5]-a[1]))
# sommet
c=A+w*62/mm; X=coupe(p,np.array([(2811.5,2560),(2740,2571)]),w,w@(A+w*(62/mm))); print("   arete du sommet : hauteurs %s mm, le long %s mm"%((X[:,1]*mm).round(0),((X-A)@u*mm).round(0)))
# --- roue gauche, cale avant
A,u,L=longueur("roue gauche, cale avant",(3838,2460),(3902,2449.5),None)
w=np.cross(u,[0,1,0]); w=w/np.linalg.norm(w); w=w if w[2]<0 else -w
disque("disque",A,u,[(3796.5,2430),(3800,2426.3),(3805,2425),(3810,2427.5),(3814,2432),(3817.5,2438),(3817,2445),(3814,2448.5),(3808,2449),(3803,2446),(3799,2441),(3797,2435)])
disque("anneau (exterieur)",A,u,[(3774,2430),(3776,2427),(3781,2424.5),(3788,2424.3),(3795,2427),(3818,2450),(3817,2455),(3812,2457.5),(3806,2457),(3798,2453),(3786,2443),(3778,2436)])
q=np.array([(3829,2421),(3830,2428.5),(3893,2413.5),(3896,2420),(3832.5,2420.5),(3833,2428),(3857,2417.5),(3859.5,2424.5),(3872.5,2415.5),(3875.5,2422.5)],float); a,b,h=face(A,q,rec=18/mm); print("   bande rouge : (le long, pente, hauteur)",[(round(x),round(y),round(z)) for x,y,z in zip(a,b,h)])
X=coupe(p,np.array([(3870,2389.5),(3825,2394)]),w,w@(A+w*(62/mm))); print("   arete du sommet : hauteurs %s mm, le long %s"%((X[:,1]*mm).round(0),((X-A)@u*mm).round(0)))
