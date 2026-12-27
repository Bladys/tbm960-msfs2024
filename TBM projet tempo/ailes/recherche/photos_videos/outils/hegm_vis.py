"""windows of 80x60 px round every boot screw of the F-HEGM photo (5760x3840), enlarged x4, small ruler every 10 px"""
from PIL import Image, ImageDraw, ImageFont, ImageOps
D='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/'
im=Image.open(D+'TBM910_F-HEGM_2018-05-28_radome_boudin_cloison_5760.jpg').convert('RGB'); f=ImageFont.truetype('arial.ttf',15)
P={'S':[(20,1765),(265,1738),(515,1712),(753,1685),(1000,1659),(1252,1633),(1510,1606),(3872,1360),(4200,1325),(4537,1290),(4887,1254),(5285,1211),(5700,1169)],
 'I':[(135,2242),(383,2220),(635,2195),(893,2170),(1155,2144),(1410,2110),(3762,1887),(4098,1854),(4443,1820),(4800,1785),(5175,1749),(5560,1711)],
 'R':[(2690,1290),(3070,1425),(3290,1875),(3180,2378),(2830,2610),(4095,2050),(3555,1390),(4215,2100)]}
for k,L in P.items():
    S=Image.new('RGB',(5*324,(len(L)+4)//5*262),(0,0,0)); g=ImageDraw.Draw(S)
    for i,(x,y) in enumerate(L):
        c=ImageOps.autocontrast(im.crop((x-40,y-30,x+40,y+30)),cutoff=1).resize((320,240),Image.LANCZOS); u,v=(i%5)*324,(i//5)*262; S.paste(c,(u,v+20)); g.text((u+4,v+1),'%s%d  %d %d'%(k,i,x,y),fill=(255,220,0),font=f)
        for d in range(-40,41,10):
            X=u+160+4*d; g.line((X,v+20,X,v+20+(14 if d==0 else 6)),fill=(255,0,0)); g.line((X,v+260,X,v+260-(14 if d==0 else 6)),fill=(255,0,0))
        for d in range(-30,31,10):
            Y=v+140+4*d; g.line((u,Y,u+(14 if d==0 else 6),Y),fill=(255,0,0)); g.line((u+320,Y,u+320-(14 if d==0 else 6),Y),fill=(255,0,0))
    S.save(D+'vues/hegm_vis_%s.jpg'%k,quality=92); print(k,S.size)
