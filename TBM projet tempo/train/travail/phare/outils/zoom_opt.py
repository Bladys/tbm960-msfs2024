# une optique a la fois, agrandie, brute et avec un gabarit : hexagone .5425, cercles .44 .48 .52, cannelures au pas .0845
from repere import *
from PIL import ImageDraw
S=TR+"/travail/phare/vues/"; PAS_X,PAS_Y,CX,CY=.9396,.8175,-.005,.023
OPT=[(CX+PAS_X*i,CY+PAS_Y*j) for i,j in ((-1,1),(0,1),(1,1),(-1.5,0),(1.5,0),(-1,-1),(0,-1),(1,-1))]
ppp=900; r=.62; L=[]
for k in [int(x) for x in sys.argv[1].split(",")]:
    x,y=OPT[k]; im=plan(x-r,y-r,x+r,y+r,ppp); a=Image.fromarray(im.astype(np.uint8)); b=a.copy(); d=ImageDraw.Draw(b); f=lambda u,v:((u+r)*ppp,(r-v)*ppp)
    H=[(.5425*math.sin(math.radians(60*i)),.5425*math.cos(math.radians(60*i))) for i in range(7)]; d.line([f(*p) for p in H],fill=(0,255,60),width=2)
    for R_,c in ((.11,(255,80,80)),(.44,(255,220,0)),(.48,(0,255,255)),(.52,(255,0,255))): d.ellipse((*f(-R_,R_),*f(R_,-R_)),outline=c,width=1)
    for i in range(12): X=-.4648+.0845*i; d.line((*f(X,.6),*f(X,.53)),fill=(255,255,255)); d.line((*f(X,-.53),*f(X,-.6)),fill=(255,255,255))
    L+=[a,b]
w,h=L[0].size; n=len(L)//2; im=Image.new("RGB",(w*n+8*(n-1),2*h+8),(255,255,255))
for i in range(n): im.paste(L[2*i],((w+8)*i,0)); im.paste(L[2*i+1],((w+8)*i,h+8))
im.save(S+sys.argv[2],quality=93); print(im.size)
