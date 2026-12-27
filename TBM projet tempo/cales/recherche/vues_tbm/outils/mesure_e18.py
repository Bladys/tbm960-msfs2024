"""mesure des cales avant de N2PD (EBACE 2018 BL7C0504) : le bas de la face d'extremite est sur le sol -> plan vertical de la face -> tout le reste"""
import numpy as np, json, sys
sys.path.insert(0,sys.path[0]); from pose_e18 import coupe,proj
p=json.load(open(sys.path[0]+"/pose_e18.json")); mm=25.4
def ell(pts):
    P=np.array(pts,float); c=P.mean(0); Q=P-c; D=np.c_[Q[:,0]**2,Q[:,0]*Q[:,1],Q[:,1]**2,Q[:,0],Q[:,1]]; s=np.linalg.lstsq(D,np.ones(len(P)),rcond=None)[0]; return c,s
def bloc(nom,basG,basD,pts,disque,dx=0,dy=0):
    d=np.array([dx,dy]); g=coupe(p,np.array(basG)+d,[0,1,0],0)[0]; r=coupe(p,np.array(basD)+d,[0,1,0],0)[0]; u=r-g; L=np.linalg.norm(u); u/=L; n=np.cross(u,[0,1,0]); k=n@g; lac=np.degrees(np.arctan2(u[0],u[2]))
    out={"base_px_mm":L*mm,"direction_deg":lac}
    print("%s : pied G %s, pied D %s (po) ; largeur entre ces deux points %.0f mm ; direction de la face %.1f deg par rapport a l'axe avion"%(nom,g.round(2),r.round(2),L*mm,lac))
    for nm,q in pts.items():
        X=coupe(p,np.array(q)+d,n,k)[0]; print("   %-26s le long %.0f mm, hauteur %.0f mm"%(nm,(X-g)@u*mm,X[1]*mm))
    X=coupe(p,np.array(disque)+d,n,k); U=np.c_[(X-g)@u,X[:,1]]*mm
    A=np.c_[2*U,np.ones(len(U))]; s=np.linalg.lstsq(A,(U**2).sum(1),rcond=None)[0]; R=np.sqrt(s[2]+s[0]**2+s[1]**2); e=np.hypot(U[:,0]-s[0],U[:,1]-s[1])-R
    print("   disque : diametre %.1f mm, centre le long %.0f mm, hauteur %.0f mm, ecart au cercle max %.1f mm ; largeur %.0f x hauteur %.0f"%(2*R,s[0],s[1],np.abs(e).max(),np.ptp(U[:,0]),np.ptp(U[:,1])))
    return g,u,n,k
# contours releves sur la loupe (coin haut gauche du pixel -> pas de demi-pixel ajoute)
arD=[(4315,2648),(4316.5,2640),(4321,2632.5),(4327,2628.8),(4334,2627.6),(4342,2628.8),(4348,2632.5),(4353.5,2639),(4357,2646),(4358,2652),(4357,2659),(4353,2665.5),(4347,2670),(4340,2671.8),(4332,2670.3),(4325,2666),(4319.5,2660),(4316,2653.5)]
avD=[(4555,2670),(4557,2662),(4561,2658),(4567,2655.3),(4572,2655.2),(4579,2657.3),(4585,2662),(4588.8,2668),(4590.2,2675),(4588.5,2682),(4584,2687.5),(4578,2690.3),(4573,2690),(4566,2687),(4560,2682),(4556,2676)]
print("--- cale arriere de la roue avant (disque lisse)")
bloc("arriere",(4303,2676.0),(4372,2681.3),{"sommet":(4338,2601),"sommet gauche":(4331.5,2602.5),"sommet droit":(4346,2604),"flanc G mi-hauteur":(4314,2631),"flanc D bande haut":(4361.5,2630.5),"flanc D bande bas":(4367,2642.5),"coin bas G (point extreme)":(4297.5,2664),"coin bas D (point extreme)":(4380.7,2670)},arD)
print("--- cale avant de la roue avant (disque a bossage)")
bloc("avant",(4537,2699.8),(4609,2704.5),{"sommet":(4567,2612.5),"coin bas G (point extreme)":(4524.5,2688),"coin bas D (vu)":(4616,2699),"bossage haut":(4574,2664.2),"bossage bas":(4576,2680),"bossage G":(4564.5,2672),"bossage D":(4581,2672)},avD)
# pneu
print("largeur du pneu avant sur la photo : 206.3 px pour 14 po a", np.round(np.linalg.norm(np.array(p[4:7])-[0,6.1,-45.45]),1),"po")
