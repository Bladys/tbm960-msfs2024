# -*- coding: utf-8 -*-
"""bords de la fente cone/capot par ligne, canal vert, mi-hauteur"""
from axe_moi import *
def ligne(k,y,xa,xb,sens=1,h=2):
    """xa..xb encadre la fente ; sens=1 cone a gauche. renvoie x bord cone, x bord capot"""
    im=photo(k)[...,1]; l=im[int(y)-h:int(y)+h+1,:].mean(0); xs=np.arange(int(xa),int(xb)); s=l[xs]; j=s.argmin(); m=s[j]
    def cherche(d):
        seg=[s[j]]; q=j
        while 0<=q+d<len(s): q+=d; seg.append(s[q])
        seg=np.array(seg); hh=np.percentile(seg,80); t=(m+hh)/2
        for i in range(1,len(seg)):
            if seg[i]>=t: return xs[j]+d*(i-1+(t-seg[i-1])/(seg[i]-seg[i-1]+1e-9)),hh
        return np.nan,hh
    a,ha=cherche(-1); b,hb=cherche(1); return (a,b,m,ha,hb)
if __name__=="__main__":
    print("n330kt")
    for y in range(2012,2236,16):
        x0=np.interp(y,[2018,2048,2077,2107,2136,2166,2192,2240],[939,951.6,959.5,964.5,968.4,970.9,972,972.8]); r=ligne("n330kt",y,x0-16,x0+16); print(y,np.round(r,1),"larg",round(r[1]-r[0],1))
    print("fhahf651")
    for y in range(1104,1236,8):
        x0=np.interp(y,[1091,1116.7,1130,1140,1150,1160,1170,1180,1190,1200,1210,1220,1230,1240],[550.6,544.8,543.7,543.1,542.8,542.7,543.1,543.6,544,544.6,545.4,546.4,547.9,549.4]); r=ligne("fhahf651",y,x0-7,x0+7,h=1); print(y,np.round(r,1),"larg",round(r[1]-r[0],2))
    print("fhahf554")
    for y in range(1052,1184,8):
        x0=np.interp(y,[1050,1060,1070,1080,1090,1100,1110,1120,1130,1140,1150,1160,1170,1180],[468.1,466.7,465,463.6,462.9,462.6,462.6,462.7,463.1,464.1,465.2,466.3,468,470]); r=ligne("fhahf554",y,x0-7,x0+7,h=1); print(y,np.round(r,1),"larg",round(r[1]-r[0],2))
    print("n961pg")
    for y in range(1872,1936,8):
        x0=np.interp(y,[1868,1886,1904,1922,1937],[5277,5272,5268.7,5266.5,5265.5]); r=ligne("n961pg",y,x0-10,x0+10); print(y,np.round(r,1),"larg",round(r[1]-r[0],2))
    print("n960dh")
    for y in range(1240,1288,6):
        r=ligne("n960dh",y,664,678,h=1); print(y,np.round(r,1),"larg",round(r[1]-r[0],2))
    print("oeemh")
    for y in range(1546,1636,6):
        x0=np.interp(y,[1542,1554,1562,1571,1580,1589,1597,1606,1615,1624,1632],[947,960,968.5,975,979.7,983,985.6,987.5,988.2,988.5,987.7]); r=ligne("oeemh",y,x0-7,x0+7,h=1); print(y,np.round(r,1),"larg",round(r[1]-r[0],2))
