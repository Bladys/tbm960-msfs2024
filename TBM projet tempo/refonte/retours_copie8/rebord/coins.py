from PIL import Image, ImageOps
R="refonte/retours_copie8/"; f=lambda p,b,z,c=.5: (lambda i:i.resize((int(i.width*z),int(i.height*z)),3))(ImageOps.autocontrast(Image.open(p).convert("RGB").crop(b),cutoff=c))
A=[f("refonte/porte6/refs/04_n964bl_face_interieure_entiere.jpg",(960,60,1260,460),2.4),f(R+"photos/p14.jpg",(480,1080,760,1400),3.0),f("refonte/porte6/refs/04_n964bl_face_interieure_entiere.jpg",(230,330,640,720),2.4)]
h=max(i.height for i in A); W=Image.new("RGB",(sum(i.width for i in A)+12,h)); x=0
for i in A: W.paste(i,(x,0)); x+=i.width+6
W.save(R+"rebord/coins.jpg",quality=92); print(W.size)
