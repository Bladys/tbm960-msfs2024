# -*- coding: utf-8 -*-
"""luminosite moyenne de la photo DGA le long de la corde du volet (sorti a 34 deg), moyennee en envergure : cherche une marche a l'aplomb de la levre"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet")
from pose_dga import *
from scipy.ndimage import map_coordinates, gaussian_filter1d
A=np.asarray(Image.open(SRC).convert("RGB"),float); 
def bande(R,t0,t1,n=60):
    out=[]
    for t in np.linspace(t0,t1,n):
        P,q=section_plan(R,t,121,60); k=np.arange(0,140); uv=px(P[k]); s=q[k,0]; v=np.stack([map_coordinates(A[:,:,c_],[uv[:,1],uv[:,0]],order=1) for c_ in range(3)],1); out.append((s,v,uv))
    s=np.linspace(-90,260 if R is G.RAIL_E else 370,(350 if R is G.RAIL_E else 460)//5+1); V=np.array([[np.interp(s,o[0][::-1],o[1][::-1,c_]) for c_ in range(3)] for o in out]); return s,np.median(V,0),V
F=Image.new("RGB",(1500,900),(255,255,255)); d=ImageDraw.Draw(F)
for i,(n,R,t0,t1) in enumerate((("ext",G.RAIL_E,-600,-80),("int",G.RAIL_I,120,700),("int2",G.RAIL_I,750,1250))):
    s,m,V=bande(R,t0,t1); y=m.mean(0); print(n,"s :",s[::4].astype(int).tolist()); print("   lum :",y[::4].round(0).astype(int).tolist()); g=np.gradient(gaussian_filter1d(y,1.2),s); j=np.argsort(-np.abs(g))[:6]; print("   plus fortes pentes a s =",s[j].astype(int).tolist(),(g[j]).round(2).tolist())
    P=[(60+(a+90)*3,850-280*(2-i)-b*1.0) for a,b in zip(s,y)]; d.line(P,fill=(0,0,200),width=2); d.text((10,850-280*(2-i)-150),n,fill=(0,0,0)); sl=float(R.sht(G.peau(200. if R is G.RAIL_E else 33.,float(G.LEVRE(200. if R is G.RAIL_E else 33.)),"h")[0])[0]); d.line([(60+(sl+90)*3,850-280*(2-i)-250),(60+(sl+90)*3,850-280*(2-i))],fill=(255,0,0))
F.save(O+"ref/profil_dga.png"); 
