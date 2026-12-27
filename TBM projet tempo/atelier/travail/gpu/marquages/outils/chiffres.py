import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ajuste import *
from coupes import coupe
from PIL import Image, ImageDraw, ImageFont
R="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/groupe_de_parc/"
def lit(f,box,Z): q=Image.open(R+f).convert("RGB").crop(box); return q.resize((q.width*Z,q.height*Z),Image.LANCZOS)
f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",15)
def grille(im,C,nom,pas=100):
    d=ImageDraw.Draw(im)
    for x in range(0,im.width,pas): d.line([(x,0),(x,im.height)],fill=(255,0,0) if x%500==0 else (150,60,60)); d.text((x+2,2),str(x),font=f,fill=(255,120,120))
    for y in range(0,im.height,pas): d.line([(0,y),(im.width,y)],fill=(60,60,255)); d.text((2,y+2),str(y),font=f,fill=(140,140,255))
    for c in C: d.line([tuple(p) for p in c]+[tuple(c[0])],fill=(0,255,0),width=2)
    im.save(os.path.join(ICI,"..","ref",nom))
if __name__=="__main__":
    for nom,fic,box,Z in (("c28_grille.png","planche_C_sombre_2050.png",(562,238,622,276),25),("a28_grille.png","planche_A_photo.png",(970,488,1052,566),20)):
        im=lit(fic,box,Z); V=255-encre(im); C=sorted([c for c in contours(V,128.0) if abs(aire(c))>500],key=lambda c:(c[:,1].mean()>im.height/2,c[:,0].min())); print(nom,im.size)
        for n,c in enumerate(C): print("  %2d aire %7.0f x %.0f..%.0f y %.0f..%.0f"%(n,aire(c),c[:,0].min(),c[:,0].max(),c[:,1].min(),c[:,1].max()))
        grille(im,C,nom)
    # positions des lettres sur les flancs (planche B, gauche et droite ; planche C)
    G="H:/TBM 980/TBM 960/TBM projet tempo/gpu/archive/GPU-Raystudio/01_Vues_4K/"
    for n,(fi,b) in dict(gauche=("02_Gauche.png",(1330,880,2120,1010)),droite=("03_Droite.png",(1800,890,2520,1010))).items():
        im=Image.open(G+fi).convert("RGB").crop(b); im=im.resize((im.width*2,im.height*2),Image.LANCZOS); V=encre(im); C=sorted([c for c in contours(V,110.0) if aire(c)<-300],key=lambda c:c[:,0].min()); print(n,"  ".join("%.0f..%.0f"%(c[:,0].min(),c[:,0].max()) for c in C),"| y",np.round(np.median([c[:,1].min() for c in C])),np.round(np.median([c[:,1].max() for c in C])))
