"""rendu officiel de dessus (Daher, TBM 960) : camera, contour du bord d'attaque au bout, joints ; correction d(q) du bord d'attaque"""
import sys; exec(open(sys.argv[2]+"/cam.py",encoding="utf-8").read())
from PIL import Image
im=np.asarray(Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/equipements/daher_960_official_top_render_4724.png").convert("L"),float); W=(im.shape[1],im.shape[0])
# contour : premiere colonne non blanche ; position a mi-hauteur (255 -> valeur interieure) au sous-pixel
def bord(l,s=128):          # l : profil allant du dehors vers le dedans ; renvoie l'indice du passage a s
    k=np.argmax(l<s); 
    if l[k]>=s or k==0: return np.nan
    return k-1+(l[k-1]-s)/(l[k-1]-l[k])
LEh={x:bord(im[900:1000,x])+900 for x in list(range(1050,1950,50))+list(range(2800,3700,50))}
TEh={x:1300-bord(im[1150:1301,x][::-1],215) for x in list(range(1050,1950,50))+list(range(2800,3700,50))}
print("LE",{k:round(v,2) for k,v in LEh.items()}); print("TE",{k:round(v,2) for k,v in TEh.items()})
D={y:3900-bord(im[y,3600:3901][::-1]) for y in range(954,1246,2)}; Gc={y:860+bord(im[y,860:1200]) for y in range(954,1240,2)}
H={x:930+bord(im[930:1000,x]) for x in range(3680,3745,3)}
print("contour droit",[(y,round(v,1)) for y,v in list(D.items())[::6]]); print("contour gauche",[(y,round(v,1)) for y,v in list(Gc.items())[::6]]); print("haut droit",[(x,round(v,2)) for x,v in H.items()])
json.dump(dict(LE={str(k):v for k,v in LEh.items()},TE={str(k):v for k,v in TEh.items()},D={str(k):v for k,v in D.items()},G={str(k):v for k,v in Gc.items()},H={str(k):v for k,v in H.items()}),open(sys.argv[2]+"/top.json","w"))
