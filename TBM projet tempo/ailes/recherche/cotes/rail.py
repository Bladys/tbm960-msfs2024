"""cercle de la glissiere courbe dans la figure 7.2.5 detail C redressee (dossier volets_documents) : unites de la figure"""
import numpy as np
from PIL import Image
im=np.asarray(Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/volets_documents/redresse_detail_C_num.png").convert('RGB'),float); print(im.shape)
k=im.shape[1]/2000.   # facteur image d'origine / affichage 2000
noir=(im.max(-1)<110)
# axes : trouver les graduations bleues
bleu=(im[...,2]>150)&(im[...,0]<90)&(im[...,1]<90)
rows=np.where(bleu[:, :int(26*k)].any(1))[0]; g=[r for r in np.split(rows,np.where(np.diff(rows)>3)[0]+1) if len(r)<8*k]; ys=[r.mean() for r in g]; 
cols=np.where(bleu[int(1030*k):int(1048*k)].any(0))[0]; h=[c for c in np.split(cols,np.where(np.diff(cols)>3)[0]+1) if len(c)<8*k]; xs=[c.mean() for c in h]
print('graduations y',len(ys),np.round(np.array(ys)/k,1)[:4],'...',' x',len(xs),np.round(np.array(xs)/k,1)[:4])
sx=np.polyfit(np.arange(-30,-30+10*len(xs),10),xs,1); sy=np.polyfit(50-10*np.arange(len(ys)),ys,1); print('echelle px/unite',sx/k,sy/k)
U=lambda u,v:((u-sx[1])/sx[0],(v-sy[1])/sy[0])
def trace(x0,x1,y0,y1,pas=6):       # suit une courbe entre deux points d'affichage : premier trait noir au voisinage de l'interpolation donnee
    P=[]; X=np.arange(x0*k,x1*k,pas*k)
    return X
def suit(guide,h=9):
    g=np.array(guide,float)*k; P=[]
    for u in np.arange(g[0,0],g[-1,0],8*k):
        v=np.interp(u,g[:,0],g[:,1]); c=noir[int(v-h*k):int(v+h*k)+1,int(round(u))]; j=np.where(c)[0]
        if len(j): 
            s=np.split(j,np.where(np.diff(j)>1)[0]+1); b=min(s,key=lambda q:abs(q.mean()-h*k)); P.append((u,int(v-h*k)+b.mean(),len(b)))
    return np.array(P)
def cercle(P):
    x,y=P[:,0],P[:,1]
    for _ in range(6):
        A=np.c_[2*x,2*y,np.ones(len(x))]; s=np.linalg.lstsq(A,x*x+y*y,rcond=None)[0]; R=np.sqrt(s[2]+s[0]**2+s[1]**2); e=np.hypot(x-s[0],y-s[1])-R; m=abs(e)<max(3*np.median(abs(e)),.4); x,y=x[m],y[m]
    return s[0],s[1],R,abs(e).max(),len(x)
G=dict(haut=[(1290,505),(1400,514),(1500,533),(1600,565),(1700,610),(1780,655),(1850,703)],bas=[(1300,552),(1400,566),(1500,593),(1600,634),(1700,686),(1815,760)],ext=[(1380,463),(1500,492),(1600,527),(1700,574),(1800,630),(1880,680)])
for n,g in G.items():
    P=suit(g); q=np.array([U(u,v) for u,v,_ in P]); c=cercle(q); print('%-5s n %d  centre %.1f %.1f  rayon %.1f  ecart max %.2f (%d pts)'%(n,len(P),*c),' extremites',np.round(q[0],1),np.round(q[-1],1))
