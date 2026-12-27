"""Vues au trait ombre d'une piece : planche face / cote / dessus."""
import sys
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/collisions/outils"]
import numpy as np
from PIL import Image, ImageDraw
from vue import prof, VUES
from coupes import triangles
C = np.array([[190,190,190],[220,90,70],[80,110,220],[60,160,80],[210,150,40],[150,80,190],[60,180,190],[230,130,180],[130,130,60],[90,90,90]])
def planche(sortie, spec, cadre, seul=None, vues=("gauche","face","dessous"), W=620, H=620, pas=5):
    P,N,noms=[],[],[]
    for s in spec:
        T,n,no=triangles(s); P.append(T); N.append(n+len(noms)); noms+=no
    P,N=np.concatenate(P),np.concatenate(N); c=np.array(cadre[:3],float); demi=cadre[3]
    if seul: ok=np.array([any(k in x[0] for k in seul) for x in noms])[N]; P,N=P[ok],N[ok]
    ux=sorted({noms[i][0] for i in np.unique(N)}); co=np.array([ux.index(x[0]) if x[0] in ux else 0 for x in noms])
    im=Image.new("RGB",(W*len(vues),H),"white")
    for q,v in enumerate(vues):
        d,t=prof(P.reshape(-1,9),v,c,demi,W,H,True); f=np.where(t>=0,co[N[t]]%len(C),-1); I=np.where(f[...,None]>=0,C[f],255).astype(float)
        z=np.where(np.isfinite(d),d,1e3); g=np.zeros_like(z); g[:,1:]=np.abs(np.diff(z,axis=1)); g[1:]=np.maximum(g[1:],np.abs(np.diff(z,axis=0))); I*=(1-.65*(g>.4))[...,None]
        i=Image.fromarray(I.astype(np.uint8)); dr=ImageDraw.Draw(i); e=H/2/demi; dd,hh=VUES[v]; r=np.cross(dd,hh)
        for ax,nom in ((0,"x"),(1,"y"),(2,"a")):
            for g in np.arange(np.floor((c[ax]-demi*1.5)/pas)*pas,c[ax]+demi*1.5,pas):
                if abs(r[ax])>.5: x=W/2+(g-c[ax])*r[ax]*e; (0<=x<W) and (dr.line([x,0,x,H],fill="#9c9"),dr.text((x+1,H-11),"%g"%g,fill="#060"))
                if abs(hh[ax])>.5: y=H/2-(g-c[ax])*hh[ax]*e; (0<=y<H) and (dr.line([0,y,W,y],fill="#9c9"),dr.text((1,y),"%g"%g,fill="#060"))
        dr.text((W/2-20,2),v,fill="#a00"); im.paste(i,(q*W,0))
    im.save(sortie); print(sortie, ux[:30])
if __name__=="__main__":
    T="H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail/"
    planche(T+"p_train_av.png",["TBM960_TRAIN:0:TRAIN_AVANT=11.24"],(0,-38,-58,22))
    planche(T+"p_train_g.png",["TBM960_TRAIN_GAUCHE:0:TRAIN_PRINCIPAL_G=0,AMORTISSEUR_PRINCIPAL_G=1.3336"],(74,-36,-158,24))
