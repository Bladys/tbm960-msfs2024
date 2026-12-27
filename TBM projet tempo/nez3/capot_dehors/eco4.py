# bord arriere de la fente : triangulation wab3 / N330KT / JU-CO (s et profondeur sous la peau du modele)
from commun import *
OR={"wab3":(3960,2340,2.25),"n330kt":(1094,2300,1800/560)}
Lw=np.array([(1560,100),(1537,250),(1500,490),(1470,690),(1437,900)],float)/2.25+[3960,2340]
Lk=np.array([(1537,165),(1533,300),(1527,450),(1522,600)],float)/(1800/560)+[1094,2300]
for ph in ("wab3","n330kt","juco"):
    for y in (-5,-8):
        a=proj(ph,sur(22.35,y,1)[None])[0,:2]; ds=proj(ph,sur(23.35,y,1)[None])[0,:2]-a; dd=proj(ph,sur(22.35,y,1,1.0)[None])[0,:2]-a; print(ph,y,"s+1",np.round(ds,1),"prof+1",np.round(dd,1),"rapport %.2f"%(dd[0]/ds[0]))
def ligne(L,v): return np.interp(v,L[:,1],L[:,0])
for y in (-4.5,-5.5,-6.5,-7.5,-8.5,-9.5,-10.5):
    def f(v):
        P=sur(22.35,y,1); Q=np.array(PC.pt(22.35+v[0],PC.abscisse(22.35+v[0],y=y),1,v[1]),float); a=proj("wab3",Q[None])[0]; b=proj("n330kt",Q[None])[0]; return [(a[0]-ligne(Lw,a[1]))/46,(b[0]-ligne(Lk,b[1]))/24]
    r=least_squares(f,[0,.3],diff_step=1e-3); print("y %.1f : s %.2f, profondeur %.2f, residu %.3f"%(y,22.35+r.x[0],r.x[1],np.abs(r.fun).max()))
# JU-CO : agrandissement autour de la fente
e=ech("juco",sur(22,-7)); q=np.array([proj("juco",sur(s,y)[None])[0,:2] for s in (19,25) for y in (-3,-12)]); x0,y0=q.min(0); x1,y1=q.max(0); w=x1-x0; im=crop("juco",(x0,y0,w,y1-y0),1200,1.3); d=ImageDraw.Draw(im); z=1200/w
for s,c in ((22.35,(0,255,0)),(23.35,(255,255,0))): d.line([tuple((proj("juco",sur(s,y)[None])[0,:2]-[int(x0),int(y0)])*z) for y in np.arange(-11.2,-3.2,.5)],fill=c,width=1)
im.save(MOI+"/vues/eco_juco.jpg",quality=90); print("juco %.1f px/in"%(e*z),im.size)
