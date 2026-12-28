from PIL import Image, ImageDraw, ImageFont
D="refonte/retours_copie8/porte/"; f=ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf",26); W=Image.new("RGB",(1980,1262),(28,28,30)); d=ImageDraw.Draw(W)
def moitie(n,k): i=Image.open(D+n+".jpg").convert("RGB"); w=i.width//2; return i.crop((0,0,w-4,i.height)) if k==0 else i.crop((w+4,0,i.width,i.height))
for c,(t,im) in enumerate((("Vrai TBM 960",moitie("r5_b2_b2",0)),("Copie 9 (avant)",moitie("r0_b2_b2",1)),("Nouvelle forme",moitie("r5_b2_b2",1)))):
    d.text((c*660+12,6),t,font=f,fill=(240,240,240)); W.paste(im.resize((648,int(im.height*648/im.width)),Image.LANCZOS),(c*660+6,46))
for c,im in enumerate((moitie("r5_p34_p34",0),moitie("r0_p34_p34",1),moitie("r5_p34_p34",1))): im=im.crop((0,int(im.height*.0),im.width,im.height)); W.paste(im.resize((585,int(im.height*585/im.width)),Image.LANCZOS),(c*660+36,340))
d.text((12,1227),"Calcul hors du jeu, sans textures ni textes de la plaque",font=ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf",20),fill=(180,180,180)); W.save("refonte/retours_copie8/rebord/avant_apres_rebord.jpg",quality=92)
