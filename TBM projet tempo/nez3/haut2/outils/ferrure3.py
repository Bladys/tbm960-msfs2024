from ferrure2 import *
T=[]
for v,p in (("3l95vt",(344,793)),("7b222a",(230,516))):
    im=Image.open(W+"/train/"+V_[v]["fichier"]).convert("RGB"); print(v,im.size); k=im.width/1172; x,y=p[0]*k,p[1]*k; r=150*k
    if v=="7b222a": r=230*k
    z=lum(im.crop((int(x-r),int(y-r),int(x+r),int(y+r))),1.5,.5).resize((900,900),Image.LANCZOS); d=ImageDraw.Draw(z); d.ellipse((442,442,458,458),outline=(0,255,255),width=2)
    p2=vue(v)[0]; e=(p2(lev)[0]-p2(o)[0]); d.line((450,450,450+e[0]*900/(2*r/k),450+e[1]*900/(2*r/k)),fill=(0,255,255),width=1); T.append(z)
g=Image.new("RGB",(1810,900),"white"); g.paste(T[0],(0,0)); g.paste(T[1],(910,0)); g.save(W+"/nez3/haut2/img/ferrure.png")
