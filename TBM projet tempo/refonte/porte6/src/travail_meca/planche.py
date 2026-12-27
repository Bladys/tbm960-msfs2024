import sys; from PIL import Image
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/img/mecanisme/"; o=sys.argv[1]; L=[[Image.open(D+f+".jpg").convert("RGB") for f in r.split(",")] for r in sys.argv[2:]]
W=Image.new("RGB",(max(sum(i.width for i in r) for r in L),sum(max(i.height for i in r) for r in L))); y=0
for r in L:
    x=0
    for i in r: W.paste(i,(x,y)); x+=i.width
    y+=max(i.height for i in r)
W.save(D+o+".jpg",quality=88); print(W.size)
