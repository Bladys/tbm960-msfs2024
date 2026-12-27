# -*- coding: utf-8 -*-
"""profils de luminance a travers la fente cone/capot, repere fuselage (camera du capot), cadre 3000 px"""
from cote import *
def cadre_fus(k,n=3000):
    C=cam(k); az,el,r,d=reglage(C["pos"],(0,0,0),n,n); V=vcam(az,el,r,(0,0,0),n,n); return C,V,az,el,d
def bande(k,boite,ech=2.0):
    C,V,az,el,d=cadre_fus(k); im=redresse(k,V,boite,ech,C); return V,np.asarray(im.convert('L')).astype(float),az,el,d
