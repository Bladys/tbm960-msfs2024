from PIL import Image,ImageDraw,ImageFont
R="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/"; D=R+"porte/"; F=ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf",24); X=R+"../porte6/refs/"; N=X+"video_n1253c/"
L=[("Prise de main : vrai 960 (24)",N+"24_montant_joint_prise.jpg","v24",None),("Prise et étiquette du siège : photo 07",R+"photo_07.png","prise",None),("Prise du copilote : vrai 960 (20)",N+"20_prise_de_main_droite.jpg","v20",None),("Fente du coin : vrai 960",X+"03_v0xp_porte_fermee_vitre_plaque.png","f3",(640,0,1146,360)),("Fente du coin : photo 12",R+"photo_12.png","f12",(0,300,500,1000)),("Fente droite : vrai 960 (23)",N+"23_fente_droite.jpg","fd",None),("Coin bas : photo 04",R+"photo_04.png","coin",None),("Plaque des limites : photo 06",R+"photo_06.png","plac",(60,330,360,560)),("Capot : photo 10 (siège masqué à droite)",R+"photo_10.png","capotb",None),("Paroi du copilote : défaut vu en jeu",R+"photo_02.png","cop",(780,520,1100,720))]
h=560; CW=760; lig=[]
for t,p,k,c in L:
    a=Image.open(p).convert("RGB"); a=a.crop(c) if c else a; f=[D+"w/v0/%s.jpg"%k,D+"w/n2/%s.jpg"%k,D+"r2/n/%s.jpg"%k]
    if k=="capotb": f=[D+"r2/s7/capot0.jpg",D+"r2/s7/capotb.jpg",f[2]]
    I=[a]+[Image.open(x).convert("RGB") for x in f]; I=[i.resize((round(i.size[0]*h/i.size[1]),h),Image.LANCZOS) for i in I]; I=[i if i.size[0]<=CW-15 else i.crop(((i.size[0]-CW+15)//2,0,(i.size[0]+CW-15)//2,h)) for i in I]
    W=Image.new("RGB",(4*CW,h+44),(245,245,243)); d=ImageDraw.Draw(W)
    for j,(i,n) in enumerate(zip(I,(t,"avant (copie 6)","version refusée (0 h 23)","après (reprise, pas encore cuit)"))): W.paste(i,(j*CW,44)); d.text((j*CW+4,8),n,font=F,fill=(20,20,20))
    lig.append(W)
P=Image.new("RGB",(4*CW,sum(w.size[1]+10 for w in lig)+50),(245,245,243)); y=0
for w in lig: P.paste(w,(0,y)); y+=w.size[1]+10
ImageDraw.Draw(P).text((8,y+8),"Même cadrage sur chaque ligne, lumière du ciel seule, ombres cuites désactivées. Couleurs unies : grain et ombres restent à cuire. Rendu hors jeu.",font=F,fill=(20,20,20)); P.save(D+"planche.png")
m=5*614; P.crop((0,0,P.size[0],m)).resize((1520,m//2)).save(D+"r2/pl1.jpg"); P.crop((0,m)+P.size).resize((1520,(P.size[1]-m)//2)).save(D+"r2/pl2.jpg")
