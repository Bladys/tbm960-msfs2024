# photo et rendu dans le meme plan L (glace) : photo | contours du rendu sur la photo | rendu ; compare.py <face|support> [u0 v0 u1 v1 ppp sortie]
from repere import *
from PIL import ImageFilter
MV=json.load(open("mes_vues.json")); S=TR+"/travail/phare/"
def rendu(P,nom,suffixe=""):
    v=MV[nom]; im=np.asarray(Image.open(S+"vues/r_%s%s.png"%(nom,suffixe)).convert("RGB"),float); e=v["w"]/im.shape[1]; q=pxL(P); x,y=(q[:,0]-v["x0"])/e-.5,(q[:,1]-v["y0"])/e-.5; return np.clip(lit(im,x,y),0,255)
def grille_L(u0,v0,u1,v1,ppp,z=0.0):
    W_,H_=int(round((u1-u0)*ppp)),int(round((v1-v0)*ppp)); U,V=np.meshgrid(u0+(np.arange(W_)+.5)/ppp,v1-(np.arange(H_)+.5)/ppp); return np.stack([U.ravel(),V.ravel(),np.full(U.size,z)],1),W_,H_
def contours(r,seuil=26):
    g=Image.fromarray(r.astype(np.uint8)).convert("L").filter(ImageFilter.GaussianBlur(1.0)).filter(ImageFilter.FIND_EDGES); g=np.asarray(g,float); g[:3]=0; g[-3:]=0; g[:,:3]=0; g[:,-3:]=0; return g>seuil
def planche(nom,u0,v0,u1,v1,ppp,sortie,seuil=26,suffixe=""):
    P,W_,H_=grille_L(u0,v0,u1,v1,ppp); a=echant(P).reshape(H_,W_,3); b=rendu(P,nom,suffixe).reshape(H_,W_,3); c=a.copy(); c[contours(b,seuil)]=(0,255,60); im=np.concatenate([a,np.full((H_,8,3),255.),c,np.full((H_,8,3),255.),b],1); Image.fromarray(im.astype(np.uint8)).save(sortie,quality=92); print(sortie,im.shape)
if __name__=="__main__":
    a=sys.argv[1:]; nom=a[0]; u=[float(x) for x in a[1:6]] if len(a)>5 else [-2.6,-2.6,2.6,2.6,230]; planche(nom,*u,S+"vues/"+(a[6] if len(a)>6 else "c_%s.jpg"%nom),float(a[7]) if len(a)>7 else 26)
