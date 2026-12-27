from bande_mod import *
T=[]
for k,num,mod in (("n330kt",0,True),("n960dh",0,True),("fhahf651",0,False),("fhahf554",0,False),("n961pg",2,True)):
    J,R_,S=deroule(k,num,'av',20,45.5,50,x0=-.6,x1=3.2); im=montre(J,R_,S,50,1.5); d=ImageDraw.Draw(im); d.rectangle([60,1255,190,1275],fill=(0,0,0)); d.text((62,1258),k,fill=(255,255,255)); T.append(im)
    if mod:
        J,R_,S=deroule_mod(k,num,'av',20,45.5,50,x0=-.6,x1=3.2); im=montre(J,R_,S,50,1.5); d=ImageDraw.Draw(im); d.rectangle([60,1255,190,1275],fill=(0,0,0)); d.text((62,1258),"MODELE "+k,fill=(255,255,255)); T.append(im)
I=Image.new('RGB',(sum(i.width for i in T)+8*len(T),max(i.height for i in T)),(255,0,255)); x=0
for i in T: I.paste(i,(x,0)); x+=i.width+8
I.save('strips.png'); print(I.size)
