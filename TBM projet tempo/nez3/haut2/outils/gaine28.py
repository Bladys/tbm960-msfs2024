from gaine import *
pj28,C,c=vue("28kembv"); im=lum(Image.open(S0+"train/vues/28kemb.jpg"),1.5,.5); x0,y0,x1,y1=640,260,1080,720; k=2.2
z=im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS); w=z.copy(); d=ImageDraw.Draw(w)
for s in (-.32,0,1.2,2.4,L(G0)): d.line([tuple((pj28(p)[0]-(x0,y0))*k) for p in anneau(s,G0)],fill=(0,255,255),width=2)
o=Image.new("RGB",(z.width*2+10,z.height),"white"); o.paste(z,(0,0)); o.paste(w,(z.width+10,0)); o.save(S0+"nez3/haut2/img/gaine_28.png"); print(o.size)
