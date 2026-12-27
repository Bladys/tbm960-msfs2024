import sys, math
sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/outils')
import numpy as np, cam as CA
from PIL import Image, ImageDraw
AX=(12.84,5.37); R=2.66; L=[]
def bord(th0, th1, s0, s1):
    P=[]
    for a,b in (((th0,s0),(th1,s0)),((th1,s0),(th1,s1)),((th1,s1),(th0,s1)),((th0,s1),(th0,s0))):
        for k in range(16):
            t=math.radians(a[0]+(b[0]-a[0])*k/16); s=a[1]+(b[1]-a[1])*k/16; P.append((AX[0]+R*math.cos(t),AX[1]+R*math.sin(t),-3.85-s))
    return np.array(P)
for c,(a,b,e,f) in (('892',(960,660,1200,850)),('877',(470,470,560,550))):
    k=560/(e-a); g=CA.photo(c,a,b,e,f,k).convert('RGB'); T=Image.new('RGB',(1700,g.height)); T.paste(g,(0,0))
    for i,ths in enumerate((((-19,-62,54.23,55.27,(255,0,200)),(-30,-73,54.23,55.27,(0,255,255))),((-36,-79,54.23,55.27,(255,255,0)),(-30,-73,54.01,55.05,(0,255,0))))):
        h=g.copy()
        for t0,t1,s0,s1,col in ths:
            q=(CA.proj(c,bord(t0,t1,s0,s1))[:,:2]-(a,b))*k; ImageDraw.Draw(h).line([tuple(z) for z in q]+[tuple(q[0])],fill=col,width=2)
        T.paste(h,(570*(i+1),0))
    L.append(T)
S=Image.new('RGB',(1700,sum(i.height for i in L)+10*len(L))); y=0
for i in L: S.paste(i,(0,y)); y+=i.height+10
S.save('C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/img/etiqalt.png'); print(S.size)
