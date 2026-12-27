# k87.py : bandes redressées le long de la lèvre du dessous, photo et rendu l'un sous l'autre (vues p2_long / bl_long rendues seules)
import numpy as np, sys
from PIL import Image, ImageDraw
from sansblender import E
from k39 import cam, ech, SRC, VU
H=[]
for v,s,x0,x1 in (("p2_long",1,3.6,45),("p2_long",1,45,90),("bl_long",1,3.6,90)):
    n=VU[v]["photo"]; P,_=cam(n); A=np.asarray(Image.open("../../recherche/empennage/photos/"+SRC[n]).convert("RGB")).astype(float); x=np.linspace(x0,x1,300); a=E.levre_bas(x); L=P(np.stack([s*x,E.y_plan(x,a,-1),a],1)); k=np.argsort(L[:,0]); X=np.linspace(L[:,0].min(),L[:,0].max(),1900); cy=np.interp(X,L[k,0],L[k,1]); z=7; T=np.arange(-10,8,1/z); G=ech(A,np.broadcast_to(X,(len(T),1900)),cy[None]+T[:,None]); im=Image.fromarray((255*(G/255)**.6).clip(0,255).astype(np.uint8)); D=ImageDraw.Draw(im); D.line([(0,10*z),(1900,10*z)],fill=(255,0,0))
    for xi in range(5,90,5): u=np.interp(xi,x,L[:,0]); i=(u-X[0])/(X[-1]-X[0])*1900; D.line([(i,0),(i,10)],fill=(255,255,0)); D.text((i+2,0),str(xi),fill=(255,255,0))
    H.append(im); B=np.asarray(Image.open("vues/r_%s.png"%v).convert("RGB")).astype(float); q=VU[v]; kr=B.shape[1]/q["w"]; G=ech(B,np.broadcast_to((X-q["x0"])*kr-.5,(len(T),1900)),(cy[None]+T[:,None]-q["y0"])*kr-.5); im=Image.fromarray((255*(G/255)**.8).clip(0,255).astype(np.uint8)); ImageDraw.Draw(im).line([(0,10*z),(1900,10*z)],fill=(255,0,0)); H.append(im)
o=Image.new("RGB",(1900,sum(i.height+5 for i in H))); y=0
for i in H: o.paste(i,(0,y)); y+=i.height+5
o.save("ref/q5.jpg",quality=92); print(o.size)
