# planche.py : planche avant (copie 6) / essai du soir / apres, meme cadrage ; a gauche la vue a la lumiere du ciel, a droite l'ombre enregistree seule
from PIL import Image, ImageDraw, ImageFont
L="refonte/retours_copie6/lumiere/"; F=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",26); w,h=640,427; E=(("copie6","Copie 6"),("soir","Essai du soir (cassure)"),("final9","Après (essai 2048)"))
N=(("pied_d","Creux des pieds, côté copilote"),("pied_g","Côté pilote"),("ceint","Ceintures (siège copilote)"),("plaf","Plafond au-dessus des masques"))
o=Image.new("RGB",(6*w+50,len(N)*(h+46)+60),(24,24,26)); d=ImageDraw.Draw(o)
def cadre(f):
    b=Image.open(f).convert("RGB"); k=b.width*h/w; return (b.crop((0,int((b.height-k)/2),b.width,int((b.height+k)/2))) if b.height>=k else b).resize((w,h),Image.LANCZOS)
for i,(e,t) in enumerate(E):
    d.text((i*(w+5)+8,16),t+", ciel seul",font=F,fill=(240,240,240)); d.text(((i+3)*(w+5)+28,16),t+", ombre enregistrée",font=F,fill=(240,240,240))
    for j,(n,q) in enumerate(N):
        y=60+j*(h+46); d.text((8,y+6),q,font=F,fill=(255,205,120)); o.paste(cadre(L+"vues/ciel_%s/%s.jpg"%(e,n)),(i*(w+5),y+40)); o.paste(cadre(L+"vues/%s_%s_ao.png"%(n,e)),((i+3)*(w+5)+20,y+40))
o.save(L+"planche.png"); print(o.size)
