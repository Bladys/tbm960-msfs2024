import sys; from PIL import Image
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/cabine/"; o,c,*L=sys.argv[1:]; c=int(c); I=[Image.open(D+n+".jpg").resize((900,600)) for n in L]; r=-(-len(I)//c); p=Image.new("RGB",(900*c,600*r))
for i,x in enumerate(I): p.paste(x,(900*(i%c),600*(i//c)))
p.save(D+o+".jpg",quality=88)
