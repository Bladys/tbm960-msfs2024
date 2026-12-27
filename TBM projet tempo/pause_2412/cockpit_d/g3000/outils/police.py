# mesure les textes de la capture de reference et cherche la police qui leur ressemble (largeur / hauteur)
import numpy as np
from PIL import Image, ImageFont, ImageDraw
im=np.asarray(Image.open('H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/images/16c_mfd_capture_moteur_coupe.jpg').convert('RGB')).astype(int)
def boite(x0,y0,x1,y1,seuil=110,noir=False):
    z=im[y0:y1,x0:x1]
    m=(z.max(axis=2)>seuil) if not noir else (z.max(axis=2)<255-seuil)
    ys=np.where(m.any(axis=1))[0]; xs=np.where(m.any(axis=0))[0]
    return x0+xs[0],y0+ys[0],x0+xs[-1]+1,y0+ys[-1]+1
# texte, zone de recherche (1920x1200), inverse
T=[('CABIN PRESS',(40,418,180,440),0),('FUEL QTY',(272,422,364,447),0),('ELECTRICAL',(258,738,372,757),0),('AMPS',(226,761,280,780),0),
('XPDR2 ADS-B FAIL',(2,922,212,944),1),('PRESSU OFF',(2,817,150,840),0),('VACUUM LOW',(2,1024,160,1048),0),('CAS',(80,784,140,806),0),
('ENGINE OFF',(78,366,222,389),1),('121.800',(70,8,180,36),0),('125.950',(70,43,165,66),0),('COM1',(4,12,68,36),0),('STBY',(4,43,66,66),0),
('PROP',(308,94,370,118),0),('RPM',(374,98,410,118),0),('ITT',(218,102,282,134),0),('1764',(128,740,190,762),0),('OXY PSI',(14,742,86,764),0),
('LFE FT',(10,708,72,728),0),('GPH',(230,708,270,728),0),('LDG',(350,1180,390,1196),0),('FLAPS',(230,1169,286,1186),0),('TRIMS',(288,951,344,970),0),
('1200',(20,604,82,628),0),('DIFF PSI',(106,638,178,658),0),('108',(230,674,276,698),0)]
P={'DejaVuSans':'DejaVuSans.ttf','Bold':'DejaVuSans-Bold.ttf','Cond':'DejaVuSansCondensed.ttf','CondBold':'DejaVuSansCondensed-Bold.ttf','Mono':'DejaVuSansMono.ttf','Verdana':'verdana.ttf','ArialN':'ARIALN.TTF','Segoe':'segoeui.ttf','SegoeSB':'seguisb.ttf'}
F={}
for k,v in P.items():
    try: F[k]=ImageFont.truetype('C:/Windows/Fonts/'+v,400)
    except Exception as e: print(k,e)
print('%-18s %6s %6s %6s | rapport l/h mesure, puis chaque police'%('texte','x','l','h'), ' '.join('%8s'%k for k in F))
for t,z,inv in T:
    b=boite(*z,noir=bool(inv)); l=b[2]-b[0]; h=b[3]-b[1]
    r=[]
    for k,f in F.items():
        bb=f.getbbox(t); r.append((bb[2]-bb[0])/(bb[3]-bb[1]))
    print('%-18s %6.1f %6.1f %6.1f | %5.2f       '%(t,b[0]/1.5,l/1.5,h/1.5,l/h),' '.join('%8.2f'%x for x in r), b)
