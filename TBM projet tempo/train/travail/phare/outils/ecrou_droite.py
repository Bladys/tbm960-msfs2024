# position (y,z) de l'ecrou transversal du bas, lue sur la photo prise de la droite (n961), recalee sur les deux boulons du bras a galet
from autres_photos import *
p=camera("n961"); v=VUES["lksn93"]; im=Image.open(TR+"/"+v["fichier"]).convert("L"); e=v["w"]/im.width; A=np.asarray(im,float)
def centre(cx,cy,r=13,n=12):                          # barycentre des pixels sombres autour d'un point (pixels de la vue)
    for _ in range(n):
        x0,y0=int(cx-r),int(cy-r); B=A[y0:y0+2*r+1,x0:x0+2*r+1]; Y,X=np.mgrid[y0:y0+B.shape[0],x0:x0+B.shape[1]]; m=np.hypot(X-cx,Y-cy)<=r; s=np.percentile(B[m],45); w=np.clip(s-B,0,None)*m; cx,cy=(w*X).sum()/w.sum(),(w*Y).sum()/w.sum()
    return np.array([cx,cy])
b=(107,0); g=1.5
noms={"galet haut":(222,468),"galet bas":(250,558),"ecrou phare":(535,478)}
q={n:centre(b[0]+x/g,b[1]+y/g) for n,(x,y) in noms.items()}; print({n:np.round(c,1).tolist() for n,c in q.items()})
def proj(P): return (p([P])[0]-[v["x0"],v["y0"]])/e
G=[(-.85,17.95,-2.55),(-.85,16.45,-2.55)]
d=np.array([q["galet haut"]-proj(G[0]),q["galet bas"]-proj(G[1])]); print("decalage photo - projection aux boulons du galet (px vue)",np.round(d,1).tolist()); d=d.mean(0)
for x in (-.35,-.50):
    o=proj((x,16.4,2.6)); jy=proj((x,17.4,2.6))-o; jz=proj((x,16.4,3.6))-o; M=np.linalg.inv(np.stack([jy,jz],1))
    a=M@(q["ecrou phare"]-o); b_=M@(q["ecrou phare"]-d-o); print("X %.2f : ecrou lu brut y %.2f z %.2f ; recale sur les boulons du galet y %.2f z %.2f"%(x,16.4+a[0],2.6+a[1],16.4+b_[0],2.6+b_[1]),"px/in",round(float(np.linalg.norm(jy)),1))
