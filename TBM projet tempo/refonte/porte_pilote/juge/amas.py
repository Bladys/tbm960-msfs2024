from PIL import Image, ImageDraw
import numpy as np, glob, os
D='refonte/porte_pilote/juge/dos/'; tiles=[]
for n in ['a2','a3','a4','d_bas','d_cadre','d_face','g_cad_obl','h_jamb_ar','g_haut','g_dessous']:
    a=np.array(Image.open(D+n+'.png').convert('RGB')).astype(int); m=(a[...,0]>180)&(a[...,2]>180)&(a[...,1]<110)&(abs(a[...,0]-a[...,2])<40)
    g={}
    for y,x in zip(*np.nonzero(m)): g.setdefault((y//40,x//40),[]).append((x,y))
    best=sorted(g.values(),key=len,reverse=True)[:2]
    for b in best:
        if len(b)<12: continue
        x,y=np.mean(b,axis=0).astype(int); c=Image.open(D+n+'.png').crop((x-50,y-50,x+50,y+50)).resize((400,400),Image.NEAREST); ImageDraw.Draw(c).text((4,4),'%s %d,%d n=%d'%(n,x,y,len(b)),fill='yellow'); tiles.append(c)
S=Image.new('RGB',(4*404,404*((len(tiles)+3)//4)),'white')
for k,t in enumerate(tiles): S.paste(t,((k%4)*404,(k//4)*404))
S.save('refonte/porte_pilote/juge/amas.jpg',quality=92); print(len(tiles))
