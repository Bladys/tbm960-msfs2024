# l'ecope sur 98wab3 et N330KT (gauche), N961PG (droite) : contour du modele et reperes de profondeur
from commun import *
def trace(ph,c,larg,marge=1.6,g=1.3):
    D=PC.ECOPE[c]; s0,s1=D["s"]; ss=np.linspace(s0,s1,40); H=np.array([sur(s,PC.bords_ecope(c,s)[0],c) for s in ss]); L=np.array([sur(s,PC.bords_ecope(c,s)[1],c) for s in ss]); Q=proj(ph,np.vstack([H,L]))[:,:2]
    x0,y0=Q.min(0); x1,y1=Q.max(0); e=ech(ph,sur(s1,-7,c)); x0-=marge*e; y0-=marge*e; x1+=marge*2*e; y1+=marge*e; w,h=x1-x0,y1-y0; z=larg/w; im=crop(ph,(x0,y0,w,h),larg,g); d=ImageDraw.Draw(im); T=lambda X:[tuple(q) for q in (proj(ph,np.array(X))[:,:2]-[int(x0),int(y0)])*z]
    d.line(T(H),fill=(0,255,0),width=2); d.line(T(L),fill=(0,255,0),width=2); d.line(T([H[-1],L[-1]]),fill=(0,255,0),width=2)
    for dep,col in ((1.0,(255,255,0)),(2.0,(255,140,0)),(3.0,(255,0,0))):
        for s in (s1+1.0,):
            d.line(T([sur(s,y,c,dep) for y in np.arange(-11.4,-3.3,.5)]),fill=col,width=1)
        for y in range(-11,-3): q=T([sur(s1+1,y,c,dep)])[0]; d.text(q,"%d"%y,fill=col)
    im.save(MOI+"/vues/eco_%s.jpg"%ph,quality=90); print(ph,im.size,"%.1f px/in"%(e*z),"origine",int(x0),int(y0),"zoom %.3f"%z)
if __name__=="__main__":
    trace("wab3",1,1800); trace("n330kt",1,1500); trace("n961pg",-1,1500,g=1.8)
