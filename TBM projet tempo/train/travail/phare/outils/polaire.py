# deroule la face autour d'un centre : ligne = angle, colonne = rayon
from redresse import *
if __name__=="__main__":
    S=TR+"/travail/phare/ref/"; Ch=-R.T@t; I=np.linalg.inv(TH); Ct=I[:3,:3]@Ch+I[:3,3]; d=Ct-O; c=np.array([d@XL,d@YL,d@ZL]); print("camera dans le repere de la glace (u,v,z)",np.round(c,2),"parallaxe par pouce de profondeur (du,dv)",np.round(-c[:2]/c[2],3)); print("camera dans T",np.round(Ct,2))
    ppp=300; uc,vc=0.0,0.0; r0,r1=1.6,2.75; na=1440; A=np.radians(np.arange(na)*.25); r=r0+(np.arange(int((r1-r0)*ppp*1.5))+.5)/(ppp*1.5); RR,AA=np.meshgrid(r,A); uv=np.stack([uc+(RR*np.cos(AA)).ravel(),vc+(RR*np.sin(AA)).ravel()],1); q=px(de_glace(uv)); out=np.zeros((len(uv),3)); fait=np.zeros(len(uv),bool)
    for k in ("06","07","7b","28","3l"):
        im,x0,y0,e,b=capture(k); x,y=(q[:,0]-x0)/e,(q[:,1]-y0)/e; m=~fait&(x>b[0]+1)&(x<b[2]-2)&(y>b[1]+1)&(y<b[3]-2)
        if m.any(): out[m]=lit(im,x[m],y[m]); fait|=m
    P=np.clip(out.reshape(na,-1,3),0,255); np.save(S+"polaire.npy",P); im=Image.fromarray(P.astype(np.uint8)).transpose(Image.ROTATE_90); 
    from PIL import ImageDraw,ImageFont
    im=im.resize((1440,im.height*1)); d=ImageDraw.Draw(im); f_=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",14)
    for rr in np.arange(1.6,2.76,.1): y=im.height-(rr-r0)*ppp*1.5; d.line((0,y,1440,y),fill=(0,255,255) if abs(rr*2-round(rr*2))>1e-6 else (255,0,255)); d.text((2,y-14),"%.1f"%rr,fill=(255,255,0),font=f_)
    for a in range(0,360,30): x=a*4; d.line((x,0,x,im.height),fill=(80,255,80)); d.text((x+2,2),str(a),fill=(255,255,0),font=f_)
    im.save(S+"polaire.png"); print(im.size)
