# deroule la photo et le modele dans le plan Y = y du repere T : rayon (vertical) contre angle (0 devant, + a gauche)
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_jambe/scripts")
from cam import *
from PIL import Image, ImageDraw
from scipy import ndimage as ND
def unwrap(v,f,y,r0,r1,a0,a1,nr=400,na=900,os_="JAMBE"):
    im=np.asarray(Image.open(f).convert("RGB")).astype(float); V=Vue(v); R=np.linspace(r1,r0,nr); A=np.radians(np.linspace(a0,a1,na)); rr,aa=np.meshgrid(R,A,indexing="ij"); P=np.stack([rr*np.sin(aa),np.full(rr.shape,y),rr*np.cos(aa)],-1).reshape(-1,3); u=V.px(P,os_); k=im.shape[1]/1172
    return np.stack([ND.map_coordinates(im[...,c],[u[:,1]*k,u[:,0]*k],order=1,mode="constant").reshape(nr,na) for c in range(3)],-1).astype(np.uint8)
def planche(v,fs,y,r0,r1,a0,a1,out,**k):
    L=[unwrap(v,f,y,r0,r1,a0,a1,**k) for f in fs]; nr,na=L[0].shape[:2]; o=Image.new("RGB",(na,(nr+8)*len(L)),(255,0,255)); 
    for i,q in enumerate(L):
        g=Image.fromarray(q); d=ImageDraw.Draw(g)
        for r in np.arange(math.ceil(r0*10)/10,r1,.1):
            yy=(r1-r)/(r1-r0)*nr; d.line([(0,yy),(12 if round(r*10)%5 else 30,yy)],fill=(0,200,255)); 
            if round(r*10)%5==0: d.text((32,yy-6),"%.1f"%r,fill=(255,0,0))
        for a in range(int(math.ceil(a0/10)*10),int(a1),10):
            xx=(a-a0)/(a1-a0)*na; d.line([(xx,0),(xx,10)],fill=(0,200,255)); d.text((xx+2,0),str(a),fill=(255,0,0))
        o.paste(g,(0,i*(nr+8)))
    o.save(out); print(out,o.size)
if __name__=="__main__":
    P=W+"/train/vues/6prd11.jpg"; M=W+"/final/travail/p_6prd11.png"
    planche("6prd11",[P,M],14.50,1.3,2.75,-100,100,W+"/nez3/train_jambe/pol1.png")
