# -*- coding: utf-8 -*-
"""bord arriere du cone et bord avant du capot : lignes de niveau de part et d'autre de la fente noire, repere fuselage"""
from bordar import *
def fente(k,ys,x0,x1,ech=4,sens=1,larg=26):
    """pour chaque y (px du cadre 3000) : minimum de la fente entre x0(y) et x1(y), puis mi-hauteur de chaque cote. sens=1 : cone a gauche"""
    C,V,az,el,d=cadre_fus(k); b=(int(min(x0)-40),int(min(ys)-3),int(max(x1)+40),int(max(ys)+4)); im=np.asarray(redresse(k,V,b,ech,C).convert('L')).astype(float); R=[]
    for y,a,c in zip(ys,x0,x1):
        i=int((y-b[1])*ech); r=im[max(0,i-2):i+3].mean(0); xs=b[0]+(np.arange(len(r))+.5)/ech; m=(xs>=a)&(xs<=c); j=np.where(m)[0][r[m].argmin()]; mi=r[j]
        def cote_(s):
            n=int(larg*ech); idx=[j+s*q for q in range(n) if 0<=j+s*q<len(r)]; seg=r[idx]; h=np.median(seg[int(10*ech):int(18*ech)]) if len(seg)>int(12*ech) else seg.max(); t=(mi+h)/2
            for q in range(1,len(seg)):
                if seg[q]>=t: f=(t-seg[q-1])/(seg[q]-seg[q-1]+1e-9); return xs[j]+s*(q-1+f)/ech,h
            return np.nan,h
        g,hg=cote_(-1); dr,hd=cote_(1); R.append((y,g,dr,mi,hg,hd))
    return V,np.array(R)
