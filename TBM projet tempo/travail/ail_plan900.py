from PIL import Image
import numpy as np
src=r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche\empennage\dessins\g900_30_0.png"
out=r"H:\TBM 980\TBM 960\TBM projet tempo\ailes\recherche\ailerons"
im=Image.open(src).convert("L"); print(im.size)
a=np.array(im); print(a.min(),a.max(),np.median(a))
b=(a>150).astype(np.uint8)*255
b=255-b
Image.fromarray(b).save(out+r"\plan900_binaire.png")
def crop(n,x0,y0,x1,y1,k):
    c=Image.fromarray(b).crop((x0,y0,x1,y1)).resize(((x1-x0)*k,(y1-y0)*k),Image.NEAREST); c.save(f"{out}\\{n}.png"); print(n,c.size)
crop("plan900_aile_gauche",10,350,240,480,8)
crop("plan900_aile_droite",780,350,1010,480,8)
crop("plan900_aileG_racine",215,340,470,500,7)
crop("plan900_aileD_racine",560,340,800,500,7)
