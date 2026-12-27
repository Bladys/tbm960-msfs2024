# -*- coding: utf-8 -*-
"""Essai de vrillage supplementaire au pied et au bout : contours du modele tordu sur les photos."""
from cote import *
def tordu(k1=0.0,k2=0.0,ep=1.0,ra=30.0,r1=10.0,r2=45.5,puiss=1.0):
    """k1 = degres ajoutes a R=r1 (croit de ra vers r1), k2 = degres ajoutes au bout ; ep = facteur d'epaisseur"""
    z=LOC[:,2]; d=np.where(z<ra,k1*(np.clip((ra-z)/(ra-r1),0,1.2))**puiss,k2*np.clip((z-ra)/(r2-ra),0,1)); a=np.radians(d); c,s=np.cos(a),np.sin(a); x,y=LOC[:,0],LOC[:,1]*np.where(z>7.5,ep,1); return np.stack([x*c-y*s,x*s+y*c,z],1)
def contours(k,boite,ech,var,n=1500,demi=50.0,pales=range(5),b=None,trait=1):
    """var = liste de (LOC', couleur, b) ; repere fuselage avec la pose ajustee"""
    C,V=vue_zoom(k,n,demi); p=POSE[k]; im=np.asarray(redresse(k,V,boite,ech,C)).copy()
    for L,coul,bb in var:
        m=None
        for q in pales:
            X=pose_pts(pale(p[0]+72*q,bb,L),p); mm=masque(V,X,PF,boite,ech); m=mm if m is None else m|mm
        im[contour(m,trait)]=coul
    return Image.fromarray(im)
