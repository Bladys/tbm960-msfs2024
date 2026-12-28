from PIL import Image
D="refonte/retours_copie8/porte/"; a=Image.open(D+"neuf_fhp.jpg"); b=Image.open(D+"neuf_p34.jpg"); x=a.crop((90,50,310,430)).resize((660,1140)); y=a.crop((556,50,776,430)).resize((660,1140)); u=b.crop((80,40,480,520)).resize((950,1140)); v=b.crop((882,40,1282,520)).resize((950,1140)); o=Image.new("RGB",(660*2+950*2+18,1140)); X=0
for i in (x,y,u,v): o.paste(i,(X,0)); X+=i.width+6
o.resize((o.width*2//3,760)).save(D+"prise_quatre.jpg",quality=90)
