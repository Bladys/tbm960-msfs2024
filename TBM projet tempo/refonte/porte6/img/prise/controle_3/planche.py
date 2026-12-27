exec(open("ras.py").read())
from PIL import ImageFont
F=ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf",20)
D="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/references_930/photos_utilisateur_2512/"
def fit(im,w,h):
    im=im.copy(); im.thumbnail((w,h),Image.LANCZOS); c=Image.new("RGB",(w,h),"white"); c.paste(im,((w-im.width)//2,(h-im.height)//2)); return c
S1=scene(1.0); S=scene()
c,ea,eb,n=np.load("axes.npy")
if ea[1]<0: ea=-ea
cr=K.ouvre(c[None],1.0)[0]; A=np.array(K.AXES["PORTE_PILOTE"][0]); ni=K.ouvre(np.array([[-1.,0,0]])+A,1.0)[0]-A
a=Image.open(D+"930_prise_de_main_porte_ouverte.webp").convert("RGB").crop((300,130,1050,650))
e=cr+unit(ni*1.0+np.array((0,.05,-.35)))*30
b=rend(S1,e,cr+np.array((0,-.6,0)),f=2.6,taille=(750,520),soleil=unit(ni*.6+np.array((0,1.0,0))),etiq=ETIQ)
a2=Image.open(D+"930_prise_de_main_creux_cote_vitre.webp").convert("RGB").crop((0,60,1367,1110))
b2=rend(S,c+unit(np.array((.85,-.35,0)))*13,c,f=1.55,taille=(1100,845),soleil=(.8,.35,-.45),etiq=ETIQ)
a3=Image.open(D+"930_porte_4.webp").convert("RGB")
b3=rend(S,c+unit(n*.95-ea*.35)*12,c+ea*1.6,haut=ea,f=1.9,taille=(532,929),soleil=unit(n*.5+ea*.7),etiq=ETIQ)
P=Image.new("RGB",(1510,520+600+930+90),"white"); d=ImageDraw.Draw(P)
d.text((10,4),"1. porte ouverte : photo de l'utilisateur / la notre (version 4)",font=F,fill="red")
P.paste(fit(a,750,520),(0,30)); P.paste(b,(760,30))
d.text((10,556),"2. du dehors, cote vitre",font=F,fill="red")
P.paste(fit(a2,750,590),(0,584)); P.paste(fit(b2,750,590),(760,584))
d.text((10,1180),"3. d'en dessous",font=F,fill="red")
P.paste(fit(a3,532,929),(150,1208)); P.paste(b3,(830,1208))
P.save("planche_controle3.jpg",quality=90)
