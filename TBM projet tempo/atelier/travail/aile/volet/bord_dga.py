# -*- coding: utf-8 -*-
"""ecart (px, mm) entre le bord interieur / l'encoche du volet calcules et le bord bleu -> cailloux de la photo DGA. bord_dga.py <volet_i>"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet")
from pose_dga import *
from scipy.ndimage import map_coordinates
im=np.asarray(Image.open(SRC).convert("RGB"),float); tv=float(sys.argv[1]); SI=76.; EB=-10-tv; EA=40+80*(-32-tv)/30; EXP=1.75 if tv<-40 else 2.; R=G.RAIL_I
C=[(16.,s) for s in (-90,-70,-50,-30,-10,10,30,50,68)]+[(t,SI) for t in (10,2,-6)]
COIN=[(76,-8),(78,-16),(83.5,-24),(91,-32),(103,-39.5),(120,-44.5),(142,-47),(170,-49),(205,-52),(240,-55),(270,-58),(300,-60.5),(330,-62)]
C+=[(t,s) for s,t in COIN[1:]]+[(tv,s) for s in (355,380,400)] if tv<-40 else [(tv+EB-EB*np.cos(q)**(2/EXP),SI+EA-EA*np.sin(q)**(2/EXP)) for q in np.radians([82,72,62,52,42,32,22,12])]+[(tv,s) for s in np.arange(SI+EA+10,410,30)]
def pt(t,s): P,q=section_plan(R,t); m=int(q[:,0].argmin()); j=np.argsort(q[:m+1,0]); return np.array([np.interp(s,q[:m+1][j,0],P[:m+1][j,k]) for k in range(3)])
P=np.array([pt(t,s) for t,s in C]); p=px(P); E=[]
for i in range(1,len(C)-1):
    u=p[i+1]-p[i-1]; u=u/max(np.linalg.norm(u),1e-9); n=np.array([u[1],-u[0]]); t,s=C[i]; o=px(pt(t-12,s) if t<15 or s<76 else pt(t,s-12))[0]-p[i]; n=n if n@o>0 else -n; d=np.linspace(-9,9,145); w=np.linspace(-1.5,1.5,7); Z=np.stack([np.array([map_coordinates(im[:,:,j],[(p[i]+v*n+w[:,None]*u)[:,1],(p[i]+v*n+w[:,None]*u)[:,0]],order=1).mean() for v in d]) for j in range(3)],1); b=Z[:,2]-Z[:,0]; hi=np.median(b[d<-5]); lo=np.median(b[d>5]); se=(hi+lo)/2; k=np.nonzero((b[:-1]>se)&(b[1:]<=se))[0]; e=d[k[np.abs(d[k]).argmin()]] if len(k) else np.nan; mm=25.4*np.linalg.norm(G.applique(M34,P[i])-c[:3])/np.exp(c[6]); E.append(e*mm); print("t %5.0f s %4.0f  ecart photo - modele %5.1f px = %5.1f mm (bleu %.0f / %.0f)"%(t,s,e,e*mm,hi,lo))
E=np.array(E); print("bout : moyenne %.1f mm, ecart moyen absolu %.1f mm, maxi %.1f"%(np.nanmean(E),np.nanmean(abs(E)),np.nanmax(abs(E))))
