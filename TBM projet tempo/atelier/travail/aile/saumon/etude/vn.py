import sys; src=open(sys.argv[2]+"/leve2.py",encoding="utf-8").read(); exec(src[:src.index('if __name__')])
from PIL import Image, ImageDraw
im=Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/equipements/n2pd_930_left_lamp_bay_1920.jpg").convert("RGB"); d=ImageDraw.Draw(im); fN=CAM["N"][0]
def tr(X,col,w=1): d.line([tuple(p) for p in fN(X)],fill=col,width=w)
for q in np.arange(230,262,1.0): tr(pt(np.full(121,q),np.linspace(-14,14,121)),(255,0,255) if q%2 else (255,160,255))
for v in (-8,-4,0,4,8): tr(pt(np.linspace(228,262,160),np.full(160,float(v))),(0,255,255) if v else (255,255,0),1 if v else 2)
tr(BOUT.point(G.LIMITE_SAUMON),(0,255,0),2)
P=np.array(J["P"]); N=np.array(J["N"])
im.resize((1500,1000),Image.LANCZOS).save(sys.argv[2]+"/v_n2pd.jpg",quality=90)
