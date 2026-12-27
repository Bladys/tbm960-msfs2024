# -*- coding: utf-8 -*-
"""cercles de station a constante sur la photo, repere helice (pose trouvee par les pales)"""
from profil import *
def cadre(k,ech=1.0):
    C=cam_hel(k); az,el,r,d=reglage(C["pos"],(0,0,0),1500,1500); V=vcam(az,el,r,(0,0,0),1500,1500); V["f"]=1500/2/(50/d); return C,V,d
def dessine(k,boite,ech,cercles,m=2000,ep=1):
    """cercles : liste (a, R, couleur) ; boite en px du cadre 1500 (15 px/in)"""
    C,V,d=cadre(k); im=redresse(k,V,boite,ech,C); D_=ImageDraw.Draw(im); t=np.linspace(0,2*np.pi,m)
    for a,R,c in cercles:
        X=np.stack([R*np.cos(t),R*np.sin(t),0*t+a],1); N=np.stack([np.cos(t),np.sin(t),0*t],1); vis=((V["o"]-X)*N).sum(1)>0; q=(vproj(V,X)-[boite[0],boite[1]])*ech
        for i in range(m-1):
            if vis[i] and vis[i+1]: D_.line([tuple(q[i]),tuple(q[i+1])],fill=c,width=ep)
    return im
