"""zooms.py <sortie> <largeur> <n par ligne> nom@x0,y0,x1,y1 ... : agrandissements avec graduation tous les 20 px."""
import sys; from PIL import Image, ImageDraw
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/photo/"; so,la,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=[]
for a in sys.argv[4:]:
    nom,b=a.split("@"); b=[float(v) for v in b.split(",")]; im=Image.open(D+nom+".png").convert("RGB").crop([round(v) for v in b]); k=la/im.width; im=im.resize((la,round(im.height*k)),Image.LANCZOS); g=ImageDraw.Draw(im); p=20 if b[2]-b[0]<500 else 50
    for x in range((int(b[0])//p+1)*p,int(b[2]),p): X=(x-b[0])*k; g.line([(X,0),(X,7)],fill=(255,60,60)); g.text((X+2,0),str(x),fill=(255,255,0))
    for y in range((int(b[1])//p+1)*p,int(b[3]),p): Y=(y-b[1])*k; g.line([(0,Y),(7,Y)],fill=(255,60,60)); g.text((9,Y-6),str(y),fill=(255,255,0))
    T.append(im)
L=[T[i:i+n] for i in range(0,len(T),n)]; H=[max(i.height for i in l) for l in L]; W=Image.new("RGB",(n*la+(n-1)*8,sum(H)+8*(len(H)-1)),"white"); y=0
for l,h in zip(L,H):
    for j,i in enumerate(l): W.paste(i,(j*(la+8),y))
    y+=h+8
W.save(D+so,quality=90); print(W.size)
