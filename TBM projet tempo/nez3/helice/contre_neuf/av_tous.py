from bande_mod import *
T=[]
for k,num,mod in (("n330kt",0,1),("n960dh",0,0),("fhahf651",0,0),("fhahf554",0,0),("n961pg",2,0),("n961pg",3,0),("oeemh",3,0)):
    J,R_,S=deroule(k,num,'av',22.5,32,60,x0=2.5,x1=8.5); im=montre(J,R_,S,60,1.6); d=ImageDraw.Draw(im); d.rectangle([60,im.height-20,190,im.height],fill=(0,0,0)); d.text((62,im.height-17),"%s p%d"%(k,num),fill=(255,255,255)); T.append(im)
    if mod:
        J,R_,S=deroule_mod(k,num,'av',22.5,32,60,x0=2.5,x1=8.5); im=montre(J,R_,S,60,1.4); d=ImageDraw.Draw(im); d.rectangle([60,im.height-20,190,im.height],fill=(0,0,0)); d.text((62,im.height-17),"MODELE",fill=(255,255,255)); T.append(im)
n=4; w=T[0].width+8; h=T[0].height+8; I=Image.new('RGB',(w*n,h*((len(T)+n-1)//n)),(255,0,255))
for i,im in enumerate(T): I.paste(im,((i%n)*w,(i//n)*h))
I.save('av_tous.png'); print(I.size)
