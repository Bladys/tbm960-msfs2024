import sys, json; from PIL import Image, ImageDraw, ImageFont
L=[json.load(open(f)) for f in sys.argv[2:]]; C=[(255,90,90),(90,200,255),(120,255,120),(255,210,80),(230,120,255),(255,150,60),(160,220,220),(200,200,120),(150,150,255),(255,255,255),(120,180,90),(255,130,180)]; F=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",15); I=[]
for d in L:
    u0,u1,v0,v1=d["cadre"]; k=min(1100/(u1-u0),900/(v1-v0)); im=Image.new("RGB",(int((u1-u0)*k)+330,int((v1-v0)*k)),(18,18,22)); g=ImageDraw.Draw(im); X=lambda u:(u-u0)*k; Y=lambda v:(v1-v)*k; st=1 if u1-u0>5 else .25 if u1-u0>1.5 else .1
    n=int(u0/st)
    while n*st<=u1: g.line((X(n*st),0,X(n*st),im.height),fill=(48,48,56)); g.text((X(n*st)+2,2),"%g"%round(n*st,2),fill=(150,150,150),font=F); n+=1
    n=int(v0/st)-1
    while n*st<=v1: g.line((0,Y(n*st),(u1-u0)*k,Y(n*st)),fill=(48,48,56)); g.text((2,Y(n*st)),"%g"%round(n*st,2),fill=(150,150,150),font=F); n+=1
    for i,(nom,S) in enumerate(sorted(d["R"].items())):
        c=C[i%len(C)]
        for s in S: g.line((X(s[0]),Y(s[1]),X(s[2]),Y(s[3])),fill=c,width=2)
        g.text(((u1-u0)*k+8,8+18*i),nom,fill=c,font=F)
    g.text(((u1-u0)*k+8,im.height-24),d["titre"],fill=(255,255,255),font=F); I.append(im)
o=Image.new("RGB",(max(i.width for i in I),sum(i.height+6 for i in I))); y=0
for i in I: o.paste(i,(0,y)); y+=i.height+6
o.save(sys.argv[1],quality=92); print(o.size)
