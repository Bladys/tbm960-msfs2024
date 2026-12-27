import os
from PIL import Image, ImageDraw, ImageFont
Z="refonte/peaux_vitrages/"; F=Z+"travail2/"; J=Z+"juge/"; w,h=620,440; f=lambda t:ImageFont.truetype("arialbd.ttf",t)
def a(n):
    for d in ("r4/","r3/","r2/","r1/"):
        if os.path.exists(F+d+n+".png"): return F+d+n+".png"
L=[("1 hublots : verre ardoise, second filet lisible",J+"r/m_hub_g.png",a("m_hub_g"),(340,60,980,515)),
("4 joint -170,5 : va jusqu'au karman, plus de bout brillant",J+"s2/h_joint1705_bas.png",a("h_joint1705_bas"),(350,250,1050,750)),
("5 rivets : cuvette fondue, un rang au lieu de deux",J+"r/g_joint_toit.png",a("g_joint_toit"),None),
("6, 7 borniers, joint noir uni, coins ronds",J+"r/g_pb_bas_c.png",a("g_pb_bas_c"),None),
("7 pied de la glace pilote : plus de filet blanc",J+"r/g_fen_pil_ar.png",a("g_fen_pil_ar"),(500,0,1200,500)),
("9 vis de karman : rondelle sombre, tete d'acier terni",J+"s2/h_joint1705_bas.png",a("h_joint1705_bas"),(400,740,900,1000)),
("10 plaque et numero : plus de rivets autour",J+"r/m_cone.png",a("m_cone"),(550,50,1000,370)),
("11 filet de livree : a gauche planche d'essai 2048, a droite 4096 comme en jeu",J+"s2/h_cone_plaque.png",a("h_cone_plaque"),(400,0,1100,500)),
("2 FAUX : a gauche la griffe, a droite la meme vue sans l'aile : c'est son reflet",F+"r1/griffe_miroir.png",F+"r1/griffe_sans_aile.png",None),
("3 FAUX : a gauche image du juge (moteur seul), a droite l'avion assemble, sans VIROLE_AR",J+"c/z_capot_bande.jpg",a("capot_jeu"),None)]
S=Image.new("RGB",(4*w+18,5*(h+34)),(24,24,26)); d=ImageDraw.Draw(S)
for i,(t,x,y,b) in enumerate(L):
    ox,oy=(i%2)*(2*w+12),(i//2)*(h+34); d.text((ox+8,oy+6),t,fill=(240,240,240),font=f(19))
    for k,p in enumerate((x,y)):
        im=Image.open(p).convert("RGB"); im=im.crop(b) if b else im; im.thumbnail((w,h)) if im.width>w else None
        if im.width<w: r=min(w/im.width,h/im.height); im=im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS)
        S.paste(im,(ox+k*(w+4),oy+32))
if not os.path.exists(Z+"images/avant_apres_tour1.jpg"): os.replace(Z+"images/avant_apres.jpg",Z+"images/avant_apres_tour1.jpg")
S.save(Z+"images/avant_apres.jpg",quality=88); print(S.size)
