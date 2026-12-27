from PIL import Image, ImageDraw, ImageFont
f=ImageFont.truetype("arial.ttf",26)
for k,T,titre in (("c",".56 .62 .66 .70 .74 .78 .82 .86 .90 .94 .97 1".split(),"cabine"),("p",".62 .68 .71 .74 .77 .80 .83 .86 .89 .92 .96 1".split(),"pilote")):
    I=[Image.open("vues/pos/%s_%s.png"%(k,t)).convert("RGB") for t in T]; w,h=I[0].size; o=Image.new("RGB",(4*w+18,3*h+12),"white")
    for i,(t,im) in enumerate(zip(T,I)):
        d=ImageDraw.Draw(im); d.rectangle((0,0,190,36),fill=(0,0,0)); d.text((8,4),"%s %s"%(titre,t),font=f,fill="white"); o.paste(im,((i%4)*(w+6),(i//4)*(h+6)))
    o.save("vues/positions_%s.jpg"%titre,quality=88); print(o.size)
