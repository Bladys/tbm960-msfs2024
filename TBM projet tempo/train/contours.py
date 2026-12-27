# bord de la jante (clair -> noir) et silhouette du pneu (noir -> sol) releves le long de rayons ; ecrit contours.json en pixels d'origine et des images de controle
import sys, json, math, numpy as np; from PIL import Image, ImageDraw; from scipy.ndimage import gaussian_filter, map_coordinates
T=sys.argv[1]; V=sys.argv[2]; out={}
def cherche(nom,im,x0,y0,s,c,rx,ry,h,signe,exclus,sig=1.5):
    I=Image.open(V+"/"+im).convert("RGB"); G=gaussian_filter(np.asarray(I.convert("L"),float),sig); d=ImageDraw.Draw(I); L=[]
    for a in np.arange(0,360,3):
        if any(u<=a<=v for u,v in exclus): continue
        t=math.radians(a); u=np.array([math.cos(t)*rx,math.sin(t)*ry]); R=math.hypot(*u); u/=R; k=np.arange(R-h,R+h,.25); X=c[0]+u[0]*k; Y=c[1]+u[1]*k
        if X.min()<2 or Y.min()<30 or X.max()>I.width-14 or Y.max()>I.height-2: continue
        p=map_coordinates(G,[Y,X],order=1); g=np.gradient(p)*signe; i=int(g.argmax())
        if g[i]<.35 or i<4 or i>len(k)-5: continue
        x,y=X[i],Y[i]; L.append((int(a),float(x0+x/s),float(y0+y/s))); d.ellipse([x-2,y-2,x+2,y+2],outline=(255,0,0))
    I.save(T+"/ctl_"+nom+".jpg"); out[nom]=L; print(nom,len(L))
K=1.0041
cherche("jante1087","g1087_1560_1530_586.jpg",1560,1530,2,(669.5,490),265.5,247,16,-1,[(76,108),(244,300)])
cherche("jante1088","g1088_1640_1690_586.jpg",1640,1690,2*K,(532,481),267,254,16,-1,[(80,112),(246,306)])
cherche("pneu1087","t1087_1250_850_1400.jpg",1250,850,1172/1400,(545,760),233,250,14,1,[(28,180),(255,292)],1.2)
cherche("pneu1088","t1088_1300_1050_1380.jpg",1300,1050,1172/1380,(520,712),235,238,14,1,[(28,152),(255,300)],1.2)
json.dump(out,open(T+"/contours.json","w"))
