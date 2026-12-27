# cote.py <sortie> <vue> <mode ciel|ao> essais... [boite=x0,y0,x1,y1 en fraction] : le meme cadrage cote a cote
import sys; from PIL import Image, ImageDraw
L="refonte/retours_copie6/lumiere/vues/"; a=[x for x in sys.argv[4:] if "=" not in x]; b=[eval("("+x[6:]+")") for x in sys.argv if x.startswith("boite=")]; I=[]
for e in a:
    im=Image.open(L+("ciel_%s/%s.jpg"%(e,sys.argv[2]) if sys.argv[3]=="ciel" else "%s_%s_ao.png"%(sys.argv[2],e))).convert("RGB")
    if b: w,h=im.size; im=im.crop((int(b[0][0]*w),int(b[0][1]*h),int(b[0][2]*w),int(b[0][3]*h)))
    k=800/im.width; I.append(im.resize((800,int(im.height*k)),Image.LANCZOS))
o=Image.new("RGB",(810*len(I),I[0].height)); [o.paste(i,(810*k,0)) for k,i in enumerate(I)]; o.save(sys.argv[1])
