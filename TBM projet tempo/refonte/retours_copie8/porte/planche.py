import sys; from PIL import Image
D=sys.argv[1]; h=900; L=[Image.open(D+"/"+n+".jpg") for n in sys.argv[2:]]; r=Image.open("refonte/retours_copie8/photos/p14.jpg").crop((0,240,909,1765))
L=[r.resize((int(r.width*h/r.height),h))]+[i.resize((int(i.width*h/i.height),h)) for i in L]; o=Image.new("RGB",(sum(i.width for i in L),h)); x=0
for i in L: o.paste(i,(x,0)); x+=i.width
o.save(D+"/planche.jpg",quality=88)
