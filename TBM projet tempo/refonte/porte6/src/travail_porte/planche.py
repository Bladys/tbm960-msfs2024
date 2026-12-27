from PIL import Image
P="refonte/porte6/src/travail_porte/"; S="refonte/porte6/img/porte/"
def col(L,w,sortie,n=2):
    I=[i.convert("RGB").resize((w,int(i.size[1]*w/i.size[0]))) for i in L]; R=[I[i:i+n] for i in range(0,len(I),n)]; A=Image.new("RGB",(w*n+6*(n-1),sum(max(i.size[1] for i in r)+6 for r in R))); y=0
    for r in R:
        for k,i in enumerate(r): A.paste(i,(k*(w+6),y))
        y+=max(i.size[1] for i in r)+6
    A.save(sortie,quality=86)
o=lambda k:Image.open(P+"r_%s.png"%k); L=[]
for k in("16","17","20","21"): L+= [Image.open("refonte/retours_copie5/%s.webp"%k),o(k)]
col(L,800,S+"porte_photos.jpg"); col([o(k) for k in("levier","bas","arriere","droite")],900,S+"porte_pres.jpg")
