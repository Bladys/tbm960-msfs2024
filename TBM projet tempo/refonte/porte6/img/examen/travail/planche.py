from PIL import Image,ImageDraw,ImageFont
T="H:/TBM 980/TBM 960/TBM projet tempo/"; E=T+"refonte/porte6/img/examen/"; C=T+"cockpit_d/cabine/images/"; R=T+"cockpit/recherche/photos/images/"
def cadre(f,b,w=600,h=380):
    im=Image.open(f).convert("RGB"); W,H=im.size
    x0,y0,x1,y1=b[0]*W,b[1]*H,b[2]*W,b[3]*H
    k=min(w/(x1-x0),h/(y1-y0)); p=im.crop((int(x0),int(y0),int(x1),int(y1))).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS)
    F=Image.new("RGB",(w,h),(40,40,40)); F.paste(p,((w-p.width)//2,(h-p.height)//2)); return F
L=[
("1. Ceintures ventrales invisibles (4 sièges passagers)","La sangle est à l'envers : il ne reste que la couture, un fil qui flotte sur l'assise.",(E+"c05_jeu.jpg",(.2,.35,.95,.95)),(C+"20_aopa_siege_arriere_porte.jpg",(.45,.52,1,.85))),
("2. Plancher du poste : aplat gris sans moquette","Une seule couleur unie partout. Le vrai avion a une moquette épaisse et foncée.",(E+"p02_jeu.jpg",(.2,.4,.75,1)),(R+"13a_plancher_sangle_secours_train.png",(0,0,1,1))),
("3. Bretelles coupées au renvoi d'épaule","La sangle s'arrête à l'anneau et ne descend pas jusqu'à la boucle.",(E+"c13_jeu.jpg",(.0,.0,.75,1)),(C+"11_daher_sieges_arriere_filet.jpg",(0,.3,.45,1))),
("4. Moquette de cabine rayée comme un parquet","10 rainures creusées, une tous les 93 mm. Le vrai tapis est uni.",(E+"f1_jeu.jpg",(0,0,1,1)),(C+"04_n960mr_vers_avant.jpg",(.25,.5,.75,1))),
("5. Harnais avant beige pâle et plats","Sur le vrai avion, les sangles sont noires, épaisses, avec des boucles chromées.",(E+"p08_jeu.jpg",(.18,.1,.55,1)),(R+"10a_sieges_avant_housses.jpg",(.5,.1,1,.95))),
("6. Assise qui traverse le dossier","Bord haché, plis réguliers au bas du dos, fil qui passe par-dessus (siège isolé).",(E+"z_jonction.jpg",(0,0,1,1)),(C+"20_aopa_siege_arriere_porte.jpg",(.45,.45,1,.78))),
("7. Escalier replié : grande plaque noire","On dirait un écran éteint. En vrai : cuir de la couleur du bas de paroi.",(E+"pc_fermee.jpg",(.38,.3,.9,.9)),(C+"21_guide_london.jpg",(.62,.35,1,1))),
("8. Plafond sans lampes","Ni plafonniers ronds, ni anneaux autour des bouches d'air, ni rubans lumineux.",(E+"c11_jeu.jpg",(.0,0,1,.75)),(C+"05_n960mr_vers_arriere.jpg",(.05,0,.95,.55))),
]
F1=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",30); F2=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",23); F3=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",20)
cw,ch=1210,470; M=Image.new("RGB",(cw*2+10,ch*4+10),(255,255,255)); d=ImageDraw.Draw(M)
for i,(t,s,a,b) in enumerate(L):
    x=(i%2)*(cw+10); y=(i//2)*ch
    d.text((x+8,y+8),t,font=F1,fill=(160,0,0)); d.text((x+8,y+46),s,font=F2,fill=(0,0,0))
    M.paste(cadre(*a),(x,y+80)); M.paste(cadre(*b),(x+610,y+80))
    for dx,txt in ((0,"LE NÔTRE (rendu hors jeu)"),(610,"LE VRAI TBM 960")):
        w=d.textlength(txt,font=F3); d.rectangle((x+dx,y+80,x+dx+w+12,y+106),fill=(0,0,0)); d.text((x+dx+6,y+82),txt,font=F3,fill=(255,230,0))
M.save(E+"planche.jpg",quality=88); print(M.size)
