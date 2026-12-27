import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
new=sys.argv[1]; out=sys.argv[2]
A=Image.open(W+"final/projet/texture/TBM960_HELICE_ALBD.png").convert("RGB"); B=Image.open(new+"/TBM960_HELICE_ALBD.png").convert("RGB")
def bande(im): return im.crop((0,0,2150,4096)).resize((538,1024),Image.LANCZOS)
def eclaire(im): return im.point([min(255,int((i/255)**.6*255)) for i in range(256)]*3)
o=Image.new("RGB",(538*2+20,1024),(255,0,255)); o.paste(eclaire(bande(A)),(0,0)); o.paste(eclaire(bande(B)),(558,0)); o.save(out+"_ensemble.png")
# details a pleine resolution : bout, logo, degivreur
def det(im,b): return eclaire(im.crop(b))
def r(R): return 4096-(140+(R-7.42)*100)
bouts=[(1040,int(r(45.05))-10,2140,int(r(39.6)))]
o=Image.new("RGB",(1100*2+20,bouts[0][3]-bouts[0][1]),(255,0,255)); o.paste(det(A,bouts[0]),(0,0)); o.paste(det(B,bouts[0]),(1120,0)); o.save(out+"_bout.png")
l=(1350,int(r(30.0)),1900,int(r(24.0))); o=Image.new("RGB",(550*2+20,l[3]-l[1]),(255,0,255)); o.paste(det(A,l),(0,0)); o.paste(det(B,l),(570,0)); o.save(out+"_logo.png")
l=(700,int(r(25.5)),1500,int(r(13.0))); o=Image.new("RGB",(800*2+20,l[3]-l[1]),(255,0,255)); o.paste(det(A,l),(0,0)); o.paste(det(B,l),(820,0)); o.save(out+"_boot.png")
