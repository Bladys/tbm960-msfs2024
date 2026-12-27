# Têtes du bandeau supérieur des disjoncteurs : les chiffres y sont écrits de côté ; on les tourne pour les lire.
from PIL import Image, ImageDraw, ImageEnhance, ImageOps
S=Image.new("RGB",(6*330,3*352),(40,40,40)); d=ImageDraw.Draw(S)
ww=Image.open("img/tbmaero/dashboard-2022-retouches-RVB.jpg").convert("RGB").crop((3780,2650,4120,2910)).rotate(46,Image.BICUBIC,expand=True)
def pose(im,cx,cy,r,i,j,nom,rot):
    k=320/(2*r); t=im.transform((320,320),Image.AFFINE,(1/k,0,cx-r,0,1/k,cy-r),Image.BICUBIC).rotate(rot)
    t=ImageOps.autocontrast(t,cutoff=1); S.paste(t,(i*330,j*352+22)); d.text((i*330+4,j*352+5),nom,fill=(255,230,90))
for i,(n,x,y) in enumerate([("AP SERVOS",412,848),("FLAPS",607,838),("AIL TRIM",815,840),("RUD TRIM",1035,835),("LDG GEAR",1282,833)]):
    pose(ww,x/4,y/4,13,i,0,"F-WWRJ "+n+" (tourne -90)",-90)
vd=Image.open("vid/Z_2505_disj_haut.png").convert("RGB").rotate(18,Image.BICUBIC,center=(640,290))
for i,(n,x,y) in enumerate([("RUD TRIM",215,535),("LDG GEAR",665,545),("MASTER",1155,575)]):
    pose(vd,520+x/6,190+y/6,14,i,1,"video "+n+" (droit)",0); pose(vd,520+x/6,190+y/6,14,i+3,1,"video "+n+" (tourne -90)",-90)
    pose(vd,520+x/6,190+y/6,9,i,2,"video "+n+" zoom (tourne -90)",-90); pose(vd,520+x/6,190+y/6,9,i+3,2,"video "+n+" zoom (tourne +90)",90)
S.save("c/bandeau_tetes.jpg",quality=93); print(S.size)
