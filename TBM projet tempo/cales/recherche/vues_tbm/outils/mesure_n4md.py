import sys,json,numpy as np; sys.path.insert(0,sys.path[0])
from pose_n4md import *
p=json.load(open(sys.path[0]+"/pose_n4md.json"))
sol=lambda *P: coupe(p,P,[0,1,0],0)
def bloc(nom,bl,br,fr,tops,far_top=None,hub=None):
    """bl, br : coins bas de la face de bout proche ; fr : coin bas du bout loin (meme arete que br) ; tops : points du haut de la face de bout"""
    B=sol(bl,br,fr); w=np.linalg.norm(B[0]-B[1]); L=np.linalg.norm(B[2]-B[1]); u=(B[2]-B[1])/L; v=(B[0]-B[1])/w
    n=u; T=coupe(p,tops,n,B[1]@n)     # plan de la face de bout, suppose perpendiculaire a la longueur
    cap=np.degrees(np.arctan2(u[2],u[0])); ang=np.degrees(np.arccos(np.clip(u@v,-1,1)))
    print(f"{nom}: base {w*25.4:.0f} mm, longueur {L*25.4:.0f} mm, angle base/longueur {ang:.0f} deg, orientation de la longueur {cap:.0f} deg de l'axe d'essieu")
    for t,q in zip(tops,T): print("    point haut",t," hauteur %.0f mm, position %.0f mm depuis l'arete br"%(q[1]*25.4,((q-B[1])@v)*25.4))
    if hub is not None:
        d=(B[:2]-hub); print("    aretes de base par rapport au moyeu (mm, vers l'avant) :",(d[:,2]*25.4).round(0)," lateral :",((B-hub)[:,0]*25.4).round(0))
    print("    echelle locale %.2f mm/px"%(25.4*np.linalg.norm((B[1]-np.array(p[4:7])))/p[0]))
bloc("principal droit, cale avant",(2715.5,2851),(2747.5,2857),(2866.5,2836),[(2719,2815),(2731,2811),(2743,2816),(2747.5,2826)],hub=np.array([-76.26,0,-160.85]))
bloc("principal droit, cale arriere",(2559,2822),(2582,2829),(2640,2829),[(2561,2796),(2570,2786),(2580,2793),(2586,2802)],hub=np.array([-76.26,0,-160.85]))
bloc("nez, cale avant",(4406,2914),(4440,2919.5),(4538,2909),[(4405,2885),(4420,2873),(4433,2876),(4442,2888)],hub=np.array([0,0,-45.45]))
bloc("nez, cale arriere",(4259,2888),(4294,2895),(4342,2890),[(4259,2848),(4275,2842),(4285,2842),(4294,2866)],hub=np.array([0,0,-45.45]))
bloc("principal gauche, cale avant",(3696.5,2724),(3741,2728),(3800,2718),[(3701,2699),(3712,2694)],hub=np.array([76.26,0,-160.85]))
