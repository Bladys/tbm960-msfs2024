import warnings, sys, json
warnings.filterwarnings("ignore")
import numpy as np, pymupdf as fitz
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,'volets_doc')
from ell import G, pts, fit
r=.6447; phi=np.radians(22.97)
L=np.sqrt(1-r*r); ca=L*np.cos(phi); sa=np.sqrt(1-ca*ca); st=L*np.sin(phi)/sa; ct=np.sqrt(1-st*st)
A=np.array([sa, ca*st]); Y=np.array([0,ct]); X=np.array([ca,-sa*st])
print('alpha',np.degrees(np.arcsin(sa)),'theta',np.degrees(np.arcsin(st)),'A',A,'Y',Y,'X',X)
Ji=np.linalg.inv(np.c_[A,Y])
O=np.array([102.39,-393.06])   # trou de l oreille avant haute de la ferrure = origine
def plan(P):
    P=np.atleast_2d(P); Q=np.c_[P[:,0],-P[:,1]]-O
    return Q@Ji.T
if __name__=='__main__':
    S=6.6; W,H=2500,1500; ox,oy=230,420
    im=Image.new('RGB',(W,H),'white'); dr=ImageDraw.Draw(im)
    try: f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    except: f=None
    num=len(sys.argv)>1
    for k,g in enumerate(G):
        R=g['rect']
        if R.x1<60 or R.x0>345 or R.y1<330 or R.y0>485: continue
        if k<100 or 290<k: continue
        if g.get('color')==(1,1,1) or (g.get('width') or 0)>2: continue
        w=2 if (g.get('width') or 0)<.5 else 5
        for it in g['items']:
            P=pts(it)
            if P is None: continue
            q=plan(P); xy=[(ox+S*a,oy-S*b) for a,b in q]
            dr.line(xy,fill=(0,0,0),width=w)
        if num:
            c=plan(np.array([[(R.x0+R.x1)/2,(R.y0+R.y1)/2]]))[0]
            dr.text((ox+S*c[0],oy-S*c[1]),str(k),fill=(220,0,0),font=f)
    for i in range(-3,34):
        dr.line([(ox+S*10*i,oy+870),(ox+S*10*i,oy+890)],fill=(0,0,255),width=2); dr.text((ox+S*10*i,oy+895),str(10*i),fill=(0,0,255),font=f)
    for i in range(-15,6):
        dr.line([(10,oy-S*10*i),(30,oy-S*10*i)],fill=(0,0,255),width=2); dr.text((34,oy-S*10*i-9),str(10*i),fill=(0,0,255),font=f)
    out="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/volets_documents/redresse_detail_C%s.png"%('_num' if num else '')
    im.save(out); print(out)
