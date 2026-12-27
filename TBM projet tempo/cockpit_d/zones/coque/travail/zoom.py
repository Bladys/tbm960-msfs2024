import sys
from PIL import Image
import cam as K
def zoom(k,box,larg,f,e=3.125):
    im=K.photo(k); b=[int(v*e) for v in box]; c=im.crop(b); c=c.resize((larg,int(larg*c.height/c.width)),Image.LANCZOS); c.convert("RGB").save(f); print(c.size)
if __name__=="__main__":
    zoom("D",(700,130,900,430),900,"images/z_montant.png")
    zoom("D",(0,120,420,760),1100,"images/z_gauche.png")
