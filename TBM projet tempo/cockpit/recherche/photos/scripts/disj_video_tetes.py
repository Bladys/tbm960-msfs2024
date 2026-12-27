# Têtes de disjoncteurs de la vidéo V0XP2xJzegQ à 2505 s : calage sur la figure 7.9.3 du manuel, puis planche annotée.
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
SRC="vid/Z_2505_disj.png"
F={ # rangée -> [(gravure, x %, y %)] : positions de la figure 7.9.3 (faits_commandes.md, partie 5)
"R1":[("ESS BUS 1",14.3,8.9),("PFD 1",23.9,8.9),("COM 1",33.1,8.8),("GPS/NAV 1",41.9,8.8),("ADC 1",51.0,8.7),("ENG AFR 1",60.3,8.8),("ENG AFR 2",69.7,8.8),("FUEL G 1",78.6,8.9),("FUEL G 2",87.7,8.9),("FADEC A",95.7,8.7)],
"R2":[("ESS BUS 2",14.4,20.5),("PASS MASKS",24.0,20.5),("STBY INSTR",33.2,20.5),("AUDIO",42.0,20.5),("TOUCH 1",51.1,20.3),("XPDR 1",60.4,20.5),("AHRS 1",69.8,20.4),("LDG SIG",78.7,20.5),("CPCS 1",87.8,20.5),("CAB BLEED",95.7,20.5)],
"R3":[("AP CTRL",14.6,34.6),("PFD 2",24.1,34.6),("COM 2",33.3,34.5),("GPS/NAV 2",42.1,34.5),("ADC 2",51.2,34.4),("XPDR 2",60.5,34.4),("VDL",69.4,34.5),("(8)",78.6,34.5),("(9)",87.1,34.3),("IGNITION",95.7,34.5)],
"R4":[("AIRFRAME",14.5,45.2),("INERT",24.1,45.2),("R WS",33.3,45.1),("PITOT L",42.1,45.1),("TOUCH 2",51.2,45.0),("STORM",60.5,45.1),("AHRS 2",69.6,45.1),("STROBE",78.4,45.1),("SHAKER",87.0,45.2),("HOME SAFE",95.5,45.0)],
"R5":[("ICE DETEC",14.4,58.6),("PROP DE ICE",24.0,58.6),("ICE LIGHT",33.2,58.5),("FLAPS SIG",42.0,58.5),("AIR COND",51.1,58.4),("CPCS 2",60.4,58.5),("A/C COMP",69.9,58.4),("NAV/RECOG",78.8,58.6),("CAB DOORS",87.8,58.6),("FADEC B",95.8,58.6)],
"R6":[("(sans)",14.5,69.5),("MFD",24.1,69.5),("CABIN",33.3,69.5),("PANEL LT",42.1,69.5),("TAS",51.2,69.3),("WXR",60.5,69.5),("DATA LINK",70.0,69.4),("LDG CONT",78.9,69.5),("SATCOM",86.9,69.4),("SATCOM HTR",95.8,69.5)],
"R7":[("(sans)",14.5,83.3),("OXY PRESS",24.1,83.3),("L WS",33.3,83.3),("PITOT R",42.1,83.3),("AOA",51.2,83.2),("RADIO ALT",60.5,83.3),("DME",70.0,83.2),("FUEL SEL",78.9,83.3),("AUX BP",87.9,83.3),("ADF",95.9,83.3)],
"R8":[("(sans)",14.5,95.3),("EMER LT",24.1,95.3),("GND CLR",33.2,95.3),("ACCESS",42.1,95.3),("EPS",51.2,95.2),("(5)",60.5,95.3),("TAXI LT",69.9,95.2),("LH LDG",78.8,95.3),("RH LDG",87.9,95.3),("PULSE",95.8,95.4)]}
# têtes repérées à l'oeil dans l'image (pixels)
P={("R2","PASS MASKS"):(284,100),("R2","XPDR 1"):(470,178),("R2","LDG SIG"):(563,221),("R2","CAB BLEED"):(659,264),("R1","ENG AFR 2"):(523,123),("R1","FADEC A"):(672,184),
 ("R3","ADC 2"):(402,235),("R3","VDL"):(497,278),("R3","IGNITION"):(645,338),("R4","INERT"):(257,250),("R4","TOUCH 2"):(393,310),("R4","AHRS 2"):(482,350),("R4","HOME SAFE"):(631,417),
 ("R5","CPCS 2"):(422,408),("R5","CAB DOORS"):(567,470),("R5","FADEC B"):(617,494)}
F={r:[(n,x,10.0*int(r[1])) for n,x,y in l] for r,l in F.items()}   # rangées à pas constant (vu sur la photo)
pos={(r,n):(x,y) for r,l in F.items() for n,x,y in l}
A,b=[],[]
for k,(X,Y) in P.items():
    u,v=pos[k]; A+=[[u,v,1,0,0,0,-u*X,-v*X],[0,0,0,u,v,1,-u*Y,-v*Y]]; b+=[X,Y]
h=np.linalg.lstsq(np.array(A,float),np.array(b,float),rcond=None)[0]; H=np.r_[h,1].reshape(3,3)
def im_xy(u,v): p=H@[u,v,1]; return p[:2]/p[2]
for k,(X,Y) in P.items():
    q=im_xy(*pos[k]); print(k,"écart %.1f %.1f"%(q[0]-X,q[1]-Y))
im=Image.open(SRC).convert("RGB"); ang=np.deg2rad(20); K=7; W,Hh=40,34
def tete(cx,cy):   # vignette redressée de 20°, centrée sur la tête
    c,s=np.cos(ang)/K,np.sin(ang)/K; w,h2=W*K,Hh*K
    # sortie (x,y) -> source : rotation de +20° (texte penché vers le bas à droite)
    return im.transform((w,h2),Image.AFFINE,(c,-s,cx-c*w/2+s*h2/2,s,c,cy-s*w/2-c*h2/2),Image.BICUBIC)
noms=list(F); 
for g,rs in (("a",noms[:4]),("b",noms[4:])):
    S=Image.new("RGB",(10*(W*K+4),4*(Hh*K+22)),(40,40,40)); d=ImageDraw.Draw(S)
    for j,r in enumerate(rs):
        for i,(n,u,v) in enumerate(F[r]):
            x,y=im_xy(u,v); t=tete(x,y); t=ImageEnhance.Contrast(t).enhance(1.5); t=ImageEnhance.Brightness(t).enhance(1.35)
            S.paste(t,(i*(W*K+4),j*(Hh*K+22)+20)); d.text((i*(W*K+4)+4,j*(Hh*K+22)+4),"%s %s  %d,%d"%(r,n,x,y),fill=(255,230,90))
    S.save("c/vt_%s.jpg"%g,quality=92); print("c/vt_%s.jpg"%g,S.size)
# bandeau supérieur : vidéo et photo maîtresse
z=Image.open("vid/Z_2505_disj_haut.png").convert("RGB").rotate(18,Image.BICUBIC,center=(640,290)); x=z.crop((520,190,820,350)).resize((1800,960),Image.LANCZOS)
x=ImageEnhance.Brightness(ImageEnhance.Contrast(x).enhance(1.3)).enhance(1.2); x.save("c/vd_bandeau.jpg",quality=92)
z=Image.open("img/tbmaero/dashboard-2022-retouches-RVB.jpg").convert("RGB"); x=z.crop((3780,2650,4120,2910)).rotate(46,Image.BICUBIC,expand=True); x=x.resize((x.width*4,x.height*4),Image.LANCZOS); x.save("c/ww_bandeau.jpg",quality=92); print("ww_bandeau",x.size)
