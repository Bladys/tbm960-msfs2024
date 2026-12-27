# deroule.py : photo arriere N2PD deroulee le long de lignes du modele (abscisse x, ordonnee ecart vertical en px) -> ref/der.jpg
from zbl import *
from scipy.ndimage import map_coordinates
A=np.asarray(IMG).astype(float); K=10; H=26
def bande(f,x0,x1,n=940):
    x=np.linspace(x0,x1,n); q=px(f(x)); o=np.arange(-H,H,1/K*1.0)[:,None]; Y=q[None,:,1]+o; X=np.broadcast_to(q[None,:,0],Y.shape); b=np.stack([map_coordinates(A[...,c],[Y,X],order=1,mode="nearest") for c in range(3)],-1); im=Image.fromarray(b.clip(0,255).astype(np.uint8)).resize((n,H*2*4)); d=ImageDraw.Draw(im); d.line([(0,H*4),(n,H*4)],fill=(255,0,0))
    for u in range(0,100,10):
        if min(x0,x1)<u<max(x0,x1): t=(u-x0)/(x1-x0)*n; d.line([(t,0),(t,8)],fill=(255,0,0)); d.text((t+2,0),str(u),fill=(255,0,0),font=FO)
    for v in (-20,-10,10,20): d.line([(0,(H+v)*4),(6,(H+v)*4)],fill=(255,0,0)); d.text((8,(H+v)*4-8),str(v),fill=(255,0,0),font=FO)
    return im
g=lambda c,fa,k,s: lambda x: F.applique(M.pose(None,dict(direction=DR,profondeur=PR,tab_dir=0,tab_prof=0))["QUEUE_PROFONDEUR_"+k],np.stack([s*x,M.y_plan(x,fa(x),c) if c else M.milieu_plan(x,fa(x)),fa(x)],-1))
L=[]
for k,s,x0,x1 in (("G",1,97,3),("D",-1,3,97)):
    L+= [("BF "+k,bande(g(0,M.bf_plan,k,s),x0,x1)),("ligne tab dessus "+k,bande(g(1,M.ligne_tab_prof,k,s),x0,x1)),("levre fixe dessous "+k,bande(lambda x:np.stack([s*x,M.y_plan(x,M.levre_bas(x),-1),M.levre_bas(x)],-1),x0,x1))]
o=Image.new("RGB",(1890,3*(H*8+22)),(30,30,30)); d=ImageDraw.Draw(o)
for i,(n,im) in enumerate(L): x,y=(i//3)*950,(i%3)*(H*8+22); o.paste(im,(x,y+18)); d.text((x+4,y),n,fill=(255,255,0),font=FO)
o.save("ref/der.jpg",quality=92); print(o.size)
