from rec import *
L=[("n330kt",(800,1560,905,1690),7),("n961pg",(5290,2350,5360,2440),9),("fhahf554",(410,860,475,960),8),("fhahf651",(485,920,532,975),14),("n960dh",(608,972,650,1030),13),("fhahf22",(5140,2110,5380,2420),3)]
T=[]
for k,b,e in L:
    im=rec(k,b,e,1.3,0,True); T.append((k,im)); print(k,im.size)
W=sum(i.width for _,i in T)+10*len(T); H=max(i.height for _,i in T)+20
o=Image.new("RGB",(W,H),(90,90,90)); d=ImageDraw.Draw(o); x=0
for k,i in T: o.paste(i,(x,20)); d.text((x+3,3),k,fill=(255,255,0)); x+=i.width+10
o.save("logos_a.png"); print(o.size)
