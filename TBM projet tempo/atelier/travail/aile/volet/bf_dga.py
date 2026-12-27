# -*- coding: utf-8 -*-
"""bord de fuite du volet sorti a 34 deg : calcule contre photo DGA, le long de l'envergure (pixels et mm, + = photo plus loin vers l'arriere)"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet")
from pose_dga import *
from scipy.ndimage import map_coordinates
im=np.asarray(Image.open(SRC).convert("RGB"),float); IN=25.4; E=[]
for x in (36,44,56,70,84,100,122,136,150,164,178,190,196):
    f=lambda x:G.peau(x,float(G.a_bf(x)),"h")[0]; h=px(f(x))[0]; u=px(f(x+1.5))[0]-px(f(x-1.5))[0]; u/=np.linalg.norm(u); n=np.array([-u[1],u[0]]); lip=proj(c,G.peau(x,float(G.LEVRE(x)),"h"))[0]
    if (lip-h)@n>0: n=-n
    d=np.linspace(-14,14,113); w=np.linspace(-9,9,37); pr=np.zeros(len(d))
    for i,v in enumerate(d): z=h+v*n+w[:,None]*u; pr[i]=np.mean(map_coordinates(im[:,:,2],[z[:,1],z[:,0]],order=1)-map_coordinates(im[:,:,0],[z[:,1],z[:,0]],order=1))
    base=pr[d<-5].mean(); bas=np.median(pr[d>7]); s=(base+bas)/2; i=np.nonzero((pr[:-1]>s)&(pr[1:]<=s))[0]; e=float(d[i[-1]]) if len(i) else float("nan"); mm=IN*np.linalg.norm(G.applique(M34,f(x))-c[:3])/np.exp(c[6]); E.append(e*mm); print("x %4.0f  photo - calcul %5.1f px = %5.1f mm (bleu %.0f fond %.0f)"%(x,e,e*mm,base,bas))
print("moyenne %.1f mm"%np.nanmean(E))
for deg in (33.,34.,35.):
    P=G.peau(100.,float(G.a_bf(100.)),"h")[0]; N=G.nez_volet(100.,161); q=proj(c,G.applique(G.tourne_volet(deg),np.stack([np.full(161,100.),N[:,1],N[:,0]],1))); print(deg,"BF",px(P,deg)[0],"horizon y min",q[:,1].min())
