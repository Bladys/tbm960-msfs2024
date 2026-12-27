# planche.py : planche avant (copie 6) / essai du soir / apres, meme cadrage ; a gauche la vue a la lumiere du ciel, a droite l'ombre enregistree seule
from PIL import Image, ImageDraw, ImageFont
L="refonte/retours_copie6/lumiere/"; F=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",26); w,h=640,427; N=(("pied_d","Creux des pieds, côté copilote"),("pied_g","Côté pilote"),("ceint","Ceintures (siège copilote)"),("plaf","Plafond au-dessus des masques")); E=(("copie6","Copie 6"),("soir","Essai du soir (cassure)"),("final8","Après (essai 2048)"))
o=Image.new("RGB",(6*w+50,4*(h+46)+60),(24,24,26)); d=ImageDraw.Draw(o)
for i,(e,t) in enumerate(E):
    d.text((i*(w+5)+8,16),t+", ciel seul",font=F,fill=(240,240,240)); d.text(((i+3)*(w+5)+28,16),t+", ombre enregistrée",font=F,fill=(240,240,240))
    for j,(n,q) in enumerate(N):
        y=60+j*(h+46); d.text((8,y+6),q,font=F,fill=(255,205,120)); a=Image.open(L+"vues/ciel_%s/%s.jpg"%(e,n)).convert("RGB").resize((w,h)); b=Image.open(L+"vues/%s_%s_ao.png"%(n,e)).convert("RGB"); k=b.width*h/w; b=b.crop((0,int((b.height-k)/2),b.width,int((b.height+k)/2))).resize((w,h)) if b.height>=k else b.resize((w,h)); o.paste(a,(i*(w+5),y+40)); o.paste(b,((i+3)*(w+5)+20,y+40))
o.save(L+"planche.png"); print(o.size)
