exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v3/ctl/commun.py").read())
from PIL import Image, ImageDraw, ImageFont
H=pickle.load(open(C+"haut.pkl","rb")); V,F=H["P"],H["F"]
for x0 in (280,414,560): print("x",x0,"point bord",repere(x0)[0].round(2))
xs=[290,320,340,360,380,400,414,430,450,470,490,510,540]
S_=4; bw,bh=110*S_,85*S_
im=Image.new("RGB",(bw*5,bh*3),"white"); d=ImageDraw.Draw(im); f=ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf",18)
for k,x0 in enumerate(xs):
    ox,oy=(k%5)*bw,(k//5)*bh; tr=lambda p:(ox+(p[0]+28)*S_, oy+(p[1]+12)*S_)
    for g in range(-20,81,10):
        d.line([tr((g,-12)),tr((g,72))],fill=(225,225,225))
    for g in range(-10,71,10): d.line([tr((-28,g)),tr((81,g))],fill=(225,225,225))
    d.line([tr((-28,0)),tr((80,0))],fill=(230,120,120))
    S,_=coupe(V,F,x0)
    for s in S:
        if max(abs(s[:,0]).max(),abs(s[:,1]).max())<90: d.line([tr(s[0]),tr(s[1])],fill="black",width=2)
    d.text((ox+6,oy+6),"x=%d"%x0,fill="black",font=f); d.rectangle([ox,oy,ox+bw-1,oy+bh-1],outline=(150,150,150))
im.save(C+"coupes.png")
