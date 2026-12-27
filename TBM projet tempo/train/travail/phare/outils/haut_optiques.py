# haut des optiques, agrandi, avec le gabarit : hexagone, peigne au pas .080 decale de .011
from repere import *
from PIL import ImageDraw
PAS_X,PAS_Y,CX,CY=.9396,.8175,-.005,.023; OPT=[(CX+PAS_X*i,CY+PAS_Y*j) for i,j in ((-1,1),(0,1),(1,1),(-1.5,0),(1.5,0),(-1,-1),(0,-1),(1,-1))]
ppp=1500; w=.50; L=[]
for k in [int(v) for v in sys.argv[1].split(",")]:
    x,y=OPT[k]; im=Image.fromarray(plan(x-w,y-.10,x+w,y+.57,ppp).astype(np.uint8)); d=ImageDraw.Draw(im); f=lambda u,v:((u+w)*ppp,(.57-v)*ppp)
    H=[(.5425*math.sin(math.radians(60*i)),.5425*math.cos(math.radians(60*i))) for i in range(7)]; d.line([f(*p) for p in H],fill=(0,255,60),width=1); d.arc((*f(-.495,.495),*f(.495,-.495)),180,360,fill=(255,0,255),width=1)
    for i in range(-6,7): d.line((*f(.011+.08*i,.57),*f(.011+.08*i,.545)),fill=(255,255,0),width=2); d.line((*f(.011+.08*i,-.08),*f(.011+.08*i,-.10)),fill=(255,255,0),width=2)
    for v in (.4,.3,.2,.1,0): d.line((*f(-.5,v),*f(-.485,v)),fill=(255,255,255),width=2)
    L.append(im)
a,b=L[0].size; n=len(L); im=Image.new("RGB",(a*2+8,(b+8)*((n+1)//2)),(255,255,255))
for i,q in enumerate(L): im.paste(q,((i%2)*(a+8),(i//2)*(b+8)))
im.save(TR+"/travail/phare/vues/"+sys.argv[2],quality=92); print(im.size)
