from bande_ba import *
T=[]
for k,num in (("n330kt",3),("n960dh",3),("fhahf651",3),("fhahf554",3),("n961pg",0)):
    J,R_,S=deroule(k,num,'ar',19,46,34,x1=10.8); im=montre(J,R_,S,34,1.7); d=ImageDraw.Draw(im); d.rectangle([60,im.height-20,190,im.height],fill=(0,0,0)); d.text((62,im.height-17),k,fill=(255,255,255)); T.append(im)
I=Image.new('RGB',(sum(i.width for i in T)+8*len(T),max(i.height for i in T)),(255,0,255)); x=0
for i in T: I.paste(i,(x,0)); x+=i.width+8
I.save('ar_tous.png'); print(I.size)
