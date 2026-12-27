# agrandissement d'une photo d'attache avec un quadrillage en pixels de la photo (retournee pour lh). grille.py vue x0,y0,x1,y1 zoom sortie [pas]
import sys; from PIL import Image, ImageOps, ImageDraw
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; v,b,z,s=sys.argv[1],[int(x) for x in sys.argv[2].split(",")],float(sys.argv[3]),sys.argv[4]; pas=int(sys.argv[5]) if len(sys.argv)>5 else 10
i=int(v[2])-1; o=((i%2)*950,(i//2)*712); im=Image.open(W+"/bas/mount_%s.jpg"%v[:2]).convert("RGB").crop((o[0],o[1],o[0]+950,o[1]+712))
if v[:2]=="lh": im=im.transpose(Image.FLIP_LEFT_RIGHT)
c=im.crop(b); c=ImageOps.autocontrast(c.resize((int(c.width*z),int(c.height*z)),Image.LANCZOS),cutoff=1).point(lambda x:int(255*(x/255)**1.6)); d=ImageDraw.Draw(c)
for x in range((b[0]//pas+1)*pas,b[2],pas): X=(x-b[0])*z; d.line([(X,0),(X,c.height)],fill=(0,170,255) if x%50 else (255,0,0)); d.text((X+2,1),str(x),fill=(255,60,0))
for y in range((b[1]//pas+1)*pas,b[3],pas): Y=(y-b[1])*z; d.line([(0,Y),(c.width,Y)],fill=(0,170,255) if y%50 else (255,0,0)); d.text((2,Y+1),str(y),fill=(255,60,0))
c.save(s,quality=93); print(s,c.size)
