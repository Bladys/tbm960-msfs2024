from pz import *
from PIL import Image, ImageDraw
C_=json.load(open(W+"/nez3/haut2/cameras.json")); V_=json.load(open(W+"/nez3/haut2/vues.json"))
def vue(v):
    q=V_[v]; c=C_[q["photo"]]; R=np.array(c["R"]); t=np.array(c["t"]); k=1172/q["w"]
    def pj(X): Y=np.atleast_2d(np.asarray(X,float))@R.T+t; return np.c_[(c["c"][0]+c["f"]*Y[:,0]/Y[:,2]-q["x0"])*k,(c["c"][1]+c["f"]*Y[:,1]/Y[:,2]-q["y0"])*k]
    return pj,-R.T@t,c
def lum(im,k=1.3,g=.6): a=np.asarray(im.convert("RGB"))/255.; return Image.fromarray((255*np.clip(a*k,0,1)**g).astype("uint8"))
if __name__=="__main__":
    pj,C,c=vue("28kembv"); print("camera 28kembv en",np.round(C,1),"compression",c["compression"],"braquage",c["braquage"])
    im=Image.open(W+"/train/vues/28kemb.jpg"); print(im.size)
    A=np.array(K.AXE_VERIN); D=2*K.R_VERIN
    S=lum(im,1.4,.55); d=ImageDraw.Draw(S)
    for nom,o,col in (("base",K.VERIN_AR,(255,60,60)),("propose",(-4.3,-16.3,-77.8),(60,255,60)),("y-17.5",(-4.3,-17.5,-78.5),(0,200,255))):
        o=np.array(o,float); u=(A-o)/np.linalg.norm(A-o); L=np.linalg.norm(A-o); print(nom,"pente %.1f deg"%np.degrees(np.arcsin(-u[1])),"L",round(L,2)); e1=np.cross(u,[0,1,0]); e1/=np.linalg.norm(e1); e2=np.cross(u,e1)
        for z,r in ((19.18,.956),(18.2,1.49),(13.7,1.49),(1.25,1.6),(19.18,.225*D),(L-2.7,.225*D)):
            P=[o+u*z+r*(e1*np.cos(t)+e2*np.sin(t)) for t in np.linspace(0,2*np.pi,60)]; q=pj(P); d.line([tuple(p) for p in q],fill=col,width=2)
            print("   z %.1f"%z,"centre",np.round(pj(o+u*z)[0]))
    S.save(W+"/nez3/haut2/img/v28_verin.png"); S.crop((0,380,480,938)).resize((1200,1395),Image.LANCZOS).save(W+"/nez3/haut2/img/v28_verin_z.png")
    lum(im,1.6,.5).crop((0,380,480,938)).resize((1200,1395),Image.LANCZOS).save(W+"/nez3/haut2/img/v28_nu_z.png")
