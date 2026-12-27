# -*- coding: utf-8 -*-
"""ligne d'horizon du nez du volet (sorti a 34 deg) : calculee d'apres cotes_aile, comparee au bord de la peau bleue sur la photo DGA, le long de l'envergure. option : fichier de cotes modifie (dos=...)"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet")
from pose_dga import *
from scipy.ndimage import map_coordinates
if len(sys.argv)>1 and sys.argv[1].startswith("dos="): G._DOS[:]=eval(sys.argv[1][4:]); print("dos",G._DOS)
im=np.asarray(Image.open(SRC).convert("RGB"),float); IN=25.4
def coupe(x):
    S=G.nez_volet(x,161)[::-1]; al=float(G.LEVRE(x)); ah=np.linspace(al-6,al-.26,20); H=np.stack([ah,G.y_haut(np.full(20,x),ah)],1); C=np.concatenate([H,S]); return np.stack([np.full(len(C),x),C[:,1],C[:,0]],1)
L=[]
for x in (40,48,56,64,72,82,92,102,112,122,132,142,152,162,172,182,190,196):
    P=coupe(x); q=px(P); a,b=px(coupe(x-1.5)),px(coupe(x+1.5)); u=(b-a)[60]; u/=np.linalg.norm(u); n=np.array([-u[1],u[0]]); lip=proj(c,G.peau(x,float(G.LEVRE(x)),"h"))[0]
    if (lip-q[10])@n<0: n=-n                                  # n : vers la levre
    k=int((q@n).argmax()); h=q[k]; d=np.linspace(-14,14,113); w=np.linspace(-9,9,37); pr=np.zeros(len(d)); lu=np.zeros(len(d))
    for i,v in enumerate(d):
        z=h+v*n+w[:,None]*u; A=np.stack([map_coordinates(im[:,:,j],[z[:,1],z[:,0]],order=1) for j in range(3)],1); pr[i]=np.mean(A[:,2]-A[:,0]); lu[i]=A.mean()
    base=pr[d<-8].mean(); bas=np.percentile(pr[d>0],10); s=(base+bas)/2; i=np.nonzero((pr[:-1]>s)&(pr[1:]<=s)&(d[:-1]>-8))[0]; e=float(d[i[0]]+(pr[i[0]]-s)/(pr[i[0]]-pr[i[0]+1])*(d[1]-d[0])) if len(i) else float("nan")
    Q=G.sht(P[k:k+1])[0]; R0=float(np.hypot(Q[0],Q[1])); ce=np.linalg.norm(G.applique(M34,P[k])-c[:3]); mmpx=IN*ce/np.exp(c[6]); L.append((x,e,e*mmpx,(lip-h)@n))
    print("x %5.0f  horizon : s %5.0f h %4.0f r %4.0f (levre r %4.0f)  photo - calcul : %5.1f px = %5.1f mm   (bleu %3.0f, fond %3.0f ; levre a %4.1f px)"%(x,Q[0],Q[1],R0,G.rayon_levre(x)*IN,e,e*mmpx,base,bas,(lip-h)@n))
e=np.array([l[2] for l in L]); print("moyenne %.1f mm, mediane %.1f"%(np.nanmean(e),np.nanmedian(e)))
