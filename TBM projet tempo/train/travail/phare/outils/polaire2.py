from redresse import *
from PIL import ImageDraw,ImageFont
def deroule(uc,vc,r0,r1,ppr=900,na=1440,z=0.0,sources=("06","07","7b","28","3l")):
    A=np.radians(np.arange(na)*360/na); r=r0+(np.arange(int((r1-r0)*ppr))+.5)/ppr; RR,AA=np.meshgrid(r,A); uv=np.stack([uc+(RR*np.cos(AA)).ravel(),vc+(RR*np.sin(AA)).ravel()],1); q=px(de_glace(uv,z)); out=np.zeros((len(uv),3)); fait=np.zeros(len(uv),bool)
    for k in sources:
        im,x0,y0,e,b=capture(k); x,y=(q[:,0]-x0)/e,(q[:,1]-y0)/e; m=~fait&(x>b[0]+1)&(x<b[2]-2)&(y>b[1]+1)&(y<b[3]-2)
        if m.any(): out[m]=lit(im,x[m],y[m]); fait|=m
    return np.clip(out.reshape(na,-1,3),0,255)
def image(P,r0,ppr,f,gr=.1,sub=.05):
    na=P.shape[0]; im=Image.fromarray(P.astype(np.uint8)).transpose(Image.ROTATE_90); d=ImageDraw.Draw(im); F_=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",15); k=math.ceil(r0/sub-1e-6)
    while (k*sub-r0)*ppr<im.height:
        rr=k*sub; y=im.height-(rr-r0)*ppr; d.line((0,y,18 if abs(rr/gr-round(rr/gr))>1e-6 else im.width,y),fill=(0,255,255)); d.text((20,y-16),"%.2f"%rr,fill=(255,255,0),font=F_); k+=1
    for a in range(0,360,30): x=a*na/360; d.line((x,0,x,im.height),fill=(80,255,80)); d.text((x+2,2),str(a),fill=(255,255,0),font=F_)
    im.save(f); print(f,im.size)
if __name__=="__main__":
    S=TR+"/travail/phare/ref/"; P=deroule(.02,.13,1.75,2.55,1100); np.save(S+"pol2.npy",P); image(P,1.75,1100,S+"polaire2.png")
