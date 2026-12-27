# photo et rendu dans les pixels de la photo (cadrage support ou large) : photo | contours du rendu | rendu
from repere import *
from PIL import ImageFilter
MV=json.load(open("mes_vues.json")); S=TR+"/travail/phare/"
def photo(q,sources=("06","07","7b","28","3l")):
    out=np.zeros((len(q),3)); fait=np.zeros(len(q),bool)
    for k in sources:
        im,x0,y0,e,b=capture(k); x,y=(q[:,0]-x0)/e,(q[:,1]-y0)/e; m=~fait&(x>b[0]+1)&(x<b[2]-2)&(y>b[1]+1)&(y<b[3]-2)
        if m.any(): out[m]=lit(im,x[m],y[m]); fait|=m
    return np.clip(out,0,255)
def planche(nom,x0,y0,x1,y1,g,sortie,seuil=26,sources=("06","07","7b","28","3l")):
    v=MV[nom]; W_,H_=int((x1-x0)*g),int((y1-y0)*g); X,Y=np.meshgrid(x0+(np.arange(W_)+.5)/g,y0+(np.arange(H_)+.5)/g); q=np.stack([X.ravel(),Y.ravel()],1); a=photo(q,sources).reshape(H_,W_,3)
    im=np.asarray(Image.open(S+"vues/r_%s.png"%nom).convert("RGB"),float); e=v["w"]/im.shape[1]; b=np.clip(lit(im,(q[:,0]-v["x0"])/e-.5,(q[:,1]-v["y0"])/e-.5),0,255).reshape(H_,W_,3)
    r=Image.fromarray(b.astype(np.uint8)).convert("L").filter(ImageFilter.GaussianBlur(1.0)).filter(ImageFilter.FIND_EDGES); r=np.asarray(r,float).copy(); r[:3]=0; r[-3:]=0; r[:,:3]=0; r[:,-3:]=0; c=a.copy(); c[r>seuil]=(0,255,60)
    im=np.concatenate([a,np.full((H_,8,3),255.),c,np.full((H_,8,3),255.),b],1); Image.fromarray(im.astype(np.uint8)).save(sortie,quality=92); print(sortie,im.shape)
if __name__=="__main__":
    a=sys.argv[1:]; nom=a[0]; v=MV[nom]; f=[float(x) for x in a[1:5]] if len(a)>4 else [0,0,1,1]; g=float(a[5]) if len(a)>5 else 2.4
    planche(nom,v["x0"]+f[0]*v["w"],v["y0"]+f[1]*v["h"],v["x0"]+f[2]*v["w"],v["y0"]+f[3]*v["h"],g,S+"vues/"+(a[6] if len(a)>6 else "c_%s.jpg"%nom),float(a[7]) if len(a)>7 else 26,a[8].split(",") if len(a)>8 else ("06","07","7b","28","3l"))
