# trace un quadrilatere (tole, avec ame) sur les deux gros plans et sur les photos larges, dans le repere de l'anneau
from repere_anneau import *
from PIL import Image, ImageDraw
D=json.load(open(W+"/train/travail/verin/tole3.json")); G={v:np.array(q) for v,q in D["G"].items()}
def pg(q,P):
    p=np.atleast_2d(P)@Rot.from_rotvec(q[:3]).as_matrix().T+q[3:6]; a,b=p[:,0]/p[:,2],p[:,1]/p[:,2]; g=1+K1*(a*a+b*b); return np.stack([q[6]*a*g+475,q[6]*b*g+356],1)
S=eval(sys.argv[1]); k=3; L=[]
im0={"rh":Image.open(W+"/bas/mount_rh2.jpg").convert("RGB").crop((0,0,950,712)),"lh":Image.open(W+"/bas/mount_lh2.jpg").convert("RGB").crop((0,0,950,712)).transpose(Image.FLIP_LEFT_RIGHT)}
for v,b in (("rh",(560,370,950,712)),("lh",(540,400,930,712))):
    c=im0[v].crop(b).resize(((b[2]-b[0])*k,(b[3]-b[1])*k),Image.LANCZOS); d=ImageDraw.Draw(c); f=c.copy()
    for col,P in S:
        for i in range(len(P)): 
            u=pg(G[v],np.array([P[i],P[(i+1)%len(P)]])); q=[((x-b[0])*k,(y-b[1])*k) for x,y in u]; d.line(q,fill=col,width=2)
        for i,p in enumerate(P): u=pg(G[v],np.array([p]))[0]; d.text(((u[0]-b[0])*k+4,(u[1]-b[1])*k-10),str(i),fill=col)
    for x in range(b[0]-b[0]%50+50,b[2],50): d.text(((x-b[0])*k,2),str(x),fill=(255,255,0)); d.line([((x-b[0])*k,0),((x-b[0])*k,8)],fill=(255,255,0))
    for y in range(b[1]-b[1]%50+50,b[3],50): d.text((2,(y-b[1])*k),str(y),fill=(255,255,0)); d.line([(0,(y-b[1])*k),(8,(y-b[1])*k)],fill=(255,255,0))
    P=Image.new("RGB",(c.width*2+6,c.height)); P.paste(f,(0,0)); P.paste(c,(c.width+6,0)); L.append(P)
P=Image.new("RGB",(max(i.width for i in L),sum(i.height+6 for i in L))); y=0
for i in L: P.paste(i,(0,y)); y+=i.height+6
P.save(W+"/train/travail/verin/ref/tole3.jpg",quality=92); print(P.size)
