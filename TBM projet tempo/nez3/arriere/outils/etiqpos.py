import sys
A_ = open('C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/outils/apercu.py', encoding='utf-8').read(); exec(compile(A_[:A_.index('import finitions as FI')], 'faux', 'exec'))
import numpy as np, decors as D, cam as CA
from formes import repere
from PIL import Image, ImageDraw
L=[]
for nom, vues in (('etiquette_alternateur', (('892',(470,660,650,820)),('877',(470,440,620,580)))), ('etiquette_compresseur', (('880',(1480,70,1900,330)),('872',(1000,450,1180,560))))):
    d=[q for q in D.DECORS if q['nom']==nom][0]; M=repere(d['o'],d['n'],d['x']); R=2.66 if 'alt' in nom else 2.55; P=[]
    n=24
    for (x0,y0),(x1,y1) in (((-.5,-.5),(.5,-.5)),((.5,-.5),(.5,.5)),((.5,.5),(-.5,.5)),((-.5,.5),(-.5,-.5))):
        for k in range(n):
            x=(x0+(x1-x0)*k/n)*d['l']; y=(y0+(y1-y0)*k/n)*d['h']; P.append((M@np.array([x,y,np.sqrt(R*R-x*x)-R,1]))[:3])
    for c,(a,b,e,f) in vues:
        im=CA.photo(c,a,b,e,f).convert('RGB'); k=560/im.width; g=im.resize((560,round(im.height*k)),Image.LANCZOS); h=g.copy(); k=560/(e-a); q=(CA.proj(c,np.array(P))[:,:2]-(a,b))*k; ImageDraw.Draw(h).line([tuple(z) for z in q]+[tuple(q[0])],fill=(255,0,200),width=2); T=Image.new('RGB',(1130,g.height)); T.paste(g,(0,0)); T.paste(h,(570,0)); L.append(T); print(nom,c,(q/k+(a,b)).min(0).round(0),(q/k+(a,b)).max(0).round(0))
S=Image.new('RGB',(1130,sum(i.height for i in L)+10*len(L))); y=0
for i in L: S.paste(i,(0,y)); y+=i.height+10
S.save('C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/img/etiqpos.png'); print(S.size)
