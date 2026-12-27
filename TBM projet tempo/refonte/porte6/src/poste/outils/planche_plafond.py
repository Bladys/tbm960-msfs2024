from PIL import Image, ImageDraw, ImageFont
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"; F=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",24)
C=[("img/poste/plafond_montant_jeu.jpg","Notre montant central (calculé hors du jeu, lampe par dessous)"),("refs/09_v0xp_montant_central_pare_soleil.png","Photo : montant central d'un vrai TBM 960"),("img/poste/plafond_haut_jeu.jpg","Vers le haut : plafond, panneau, joints (calculé hors du jeu, lampe par dessous)"),("refs/10_n960z_plafond_poste.png","Photo : plafond du poste d'un vrai TBM 960"),("img/poste/plafond_arriere_jeu.jpg","Vers l'arrière : raccord avec la cabine (calculé hors du jeu, lampe par dessous)"),("img/poste/plafond_avant_zebre.jpg","Reflets en bandes : la forme devant le panneau est régulière")]
w,h=960,560; o=Image.new("RGB",(2*w,3*(h+40)),"white"); D=ImageDraw.Draw(o)
for k,(f,t) in enumerate(C):
    i=Image.open(T+f).convert("RGB"); r=max(w/i.width,h/i.height); i=i.resize((round(i.width*r),round(i.height*r))); x,y=(i.width-w)//2,(i.height-h)//2; X,Y=(k%2)*w,(k//2)*(h+40); o.paste(i.crop((x,y,x+w,y+h)),(X,Y+40)); D.text((X+10,Y+4),t,fill="black",font=F)
o.save(T+"img/poste/plafond_planche.jpg",quality=88)
