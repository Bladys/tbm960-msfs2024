from PIL import Image
import numpy as np
im=np.asarray(Image.open(r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche\empennage\photos\bl7c0508_orig.jpg").convert("RGB")).astype(float)
def prof(x,y0,y1,d=3,pente=0.0):
    # moyenne sur 2d+1 colonnes en suivant la pente des lignes
    r=[]
    for y in range(y0,y1):
        v=[im[int(round(y+pente*(k))),x+k] for k in range(-d,d+1)]
        r.append(np.mean(v,axis=0))
    return np.array(r)
for x,y0,y1 in ((4570,1960,1992),(4640,1953,1985),(4830,1928,1956),(4900,1919,1946),(4930,1915,1942)):
    p=prof(x,y0,y1,3,-0.137)
    print(f"x={x}:"," ".join(f"{y}:{int(v.mean())}" for y,v in zip(range(y0,y1),p)))
print()
for x,y0,y1 in ((1100,1980,2036),(1250,1990,2046),(1540,2012,2075)):
    p=prof(x,y0,y1,3,0.083)
    print(f"G x={x}:"," ".join(f"{y}:{int(v.mean())}" for y,v in zip(range(y0,y1),p)))
