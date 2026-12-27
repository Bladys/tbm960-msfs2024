"""python paires.py <sortie.jpg> <largeur> <prefixe a> <prefixe b> nom [nom...] : images a gauche et a droite, dans essais/vues"""
import sys
from PIL import Image
V="H:/TBM 980/TBM 960/TBM projet tempo/refonte/essais/vues/"; s,w,a,b=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4]; N=sys.argv[5:]; L=[]
for n in N:
    for p in (a,b): im=Image.open(V+p+n+".png").convert("RGB"); L.append(im.resize((w,int(im.height*w/im.width)),Image.LANCZOS))
h=L[0].height; o=Image.new("RGB",(2*w+8,(h+8)*len(N)))
for i,im in enumerate(L): o.paste(im,((i%2)*(w+8),(i//2)*(h+8)))
o.save(V+s,quality=90)
