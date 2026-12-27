# contour exact des fenetres dans le plan de joint : points communs a deux au moins des trois copies tournees de 120 degres
import sys, math, numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,sys.argv[1])
from vecteur import *
from scipy.spatial import cKDTree
def dense(L,z,rmin,rmax,pas=.01):
    out=[]
    for q in L:
        u,v=q[:,0],q[:,1]+math.sqrt(2)*z; s=np.r_[0,np.cumsum(np.hypot(np.diff(u),np.diff(v)))]
        if s[-1]<1e-6: continue
        t=np.linspace(0,s[-1],max(2,int(s[-1]/pas)+1)); P=np.c_[np.interp(t,s,u),np.interp(t,s,v)]; r=np.hypot(*P.T); out.append(P[(r>rmin)&(r<rmax)])
    return np.concatenate(out)
def rot2(P,a): a=math.radians(a); c,s=math.cos(a),math.sin(a); return P@np.array([[c,s],[-s,c]])
def commun(nom,z,centre,rmin,rmax,tol=.010,nb=2):
    """fenetre centree sur l'angle centre (degres) : ramenee a 0 degre (axe x), points vus sur nb copies au moins"""
    L=traits(nom); P=dense(L,z,rmin,rmax); C=[rot2(P,-(centre+120*k)) for k in range(3)]; C=[c[np.abs(np.degrees(np.arctan2(c[:,1],c[:,0])))<32] for c in C]; T=[cKDTree(c) for c in C]; G=[]
    for k,c in enumerate(C):
        n=sum((T[j].query(c)[0]<tol).astype(int) for j in range(3) if j!=k); G.append(c[n>=nb-1])
    return np.concatenate(G)
def par_angle(G,cx,n=72):
    """contour moyen vu du point (cx,0)"""
    a=np.degrees(np.arctan2(G[:,1],G[:,0]-cx)); d=np.hypot(G[:,1],G[:,0]-cx); out=[]
    for k in range(n):
        m=np.abs((a-(k*360/n)+180)%360-180)<180/n
        if m.any(): out.append((k*360/n,np.median(d[m]),d[m].min(),d[m].max(),int(m.sum())))
    return out
if __name__=='__main__':
    im=[]
    for nom,z,cs in (('roue_fus',-.10,(45,105)),('roue_frein',-1.63,(45,105))):
        for c in cs:
            G=commun(nom,z,c,1.3,3.72); W,H=900,1000; I=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(I); X=lambda x:(x-1.3)*360; Y=lambda y:H/2-y*280
            for k in range(-20,21): d.line([0,Y(k*.1),W,Y(k*.1)],fill=(190,215,255) if k%5==0 else (232,240,255)); d.line([X(1.3+(k+20)*.1),0,X(1.3+(k+20)*.1),H],fill=(190,215,255) if (k+20+13)%5==0 else (232,240,255)); d.text((X(1.3+(k+20)*.1)+1,1),'%.1f'%(1.3+(k+20)*.1),fill=(30,70,200)); d.text((1,Y(k*.1)),'%.1f'%(k*.1),fill=(30,70,200))
            for x,y in G: d.ellipse([X(x)-1,Y(y)-1,X(x)+1,Y(y)+1],fill=(0,0,0))
            d.text((400,20),'%s %d'%(nom,c),fill=(200,0,0)); im.append(I); np.save(sys.argv[1]+'/mes/cont_%s_%d.npy'%(nom,c),G)
    S=Image.new('RGB',(1800,2000)); [S.paste(i,(900*(k%2),1000*(k//2))) for k,i in enumerate(im)]; S.save(sys.argv[1]+'/ref/contours.png')
