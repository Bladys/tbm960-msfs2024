from bande_ba import *
import json
L=[("n330kt",0,'av'),("n330kt",3,'ar'),("n330kt",4,'av'),("n960dh",0,'av'),("n960dh",3,'ar'),("n960dh",4,'av'),("fhahf651",0,'av'),("fhahf651",3,'ar'),("fhahf651",4,'av'),("fhahf554",0,'av'),("fhahf554",3,'ar'),("fhahf554",4,'av'),("n961pg",2,'av'),("n961pg",0,'ar'),("n961pg",1,'av'),("oeemh",0,'av'),("oeemh",3,'av'),("oeemh",4,'av')]
T=[]
for k,num,face in L:
    J,R_,S=deroule(k,num,face,9.5,26,24,x0=-2,x1=12); im=montre(J,R_,S,24,1.7,lig=False); d=ImageDraw.Draw(im)
    for r in range(10,27,2): d.line([(0,(R_[0]-r)*24),(8,(R_[0]-r)*24)],fill=(255,0,0)); d.text((10,(R_[0]-r)*24-5),str(r),fill=(255,0,0))
    P=[];Q=[]
    for r in np.arange(9.8,26,.2):
        ex,inn=K.section(r,60); a=ex[0]; f=(ex[-1]+inn[-1])/2; P.append((2*24,(R_[0]-r)*24)); Q.append(((np.hypot(*(f-a))+2)*24,(R_[0]-r)*24))
    d.line(P,fill=(0,255,0)); d.line(Q,fill=(0,255,0)); d.text((60,im.height-13),"%s %d %s"%(k,num,face),fill=(255,255,0)); T.append(im)
n=9; w,h=T[0].size; I=Image.new("RGB",((w+4)*n,(h+4)*((len(T)+n-1)//n)),(255,0,255))
for i,t in enumerate(T): I.paste(t,((i%n)*(w+4),(i//n)*(h+4)))
I.save("pieds_tous.png"); print(I.size)
