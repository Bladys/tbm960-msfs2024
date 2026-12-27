# releve l'encre de chaque texte de la bande moteur sur la capture (pixels 1920 x 1200, precision un demi-pixel)
# et en tire taille de police et etirement pour DejaVu Sans Condensed
import json, numpy as np
from PIL import Image, ImageFont, ImageDraw
im=np.asarray(Image.open('H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/images/16c_mfd_capture_moteur_coupe.jpg').convert('RGB')).astype(float)
F=ImageFont.truetype('C:/Windows/Fonts/DejaVuSansCondensed.ttf',1000)
def encre(t,taille=400):
    f=ImageFont.truetype('C:/Windows/Fonts/DejaVuSansCondensed.ttf',taille)
    i=Image.new('L',(int(taille*len(t)*0.9)+400,taille*2),0); ImageDraw.Draw(i).text((200,int(taille*1.4)),t,font=f,fill=255,anchor='ls')
    b=i.getbbox(); return (b[0]-200)/taille,(b[1]-int(taille*1.4))/taille,(b[2]-200)/taille,(b[3]-int(taille*1.4))/taille
def bord(p,sens):
    m=p.max(); s=m*0.5
    idx=np.where(p>=s)[0]
    if sens<0:
        i=idx[0]; 
        if i==0: return 0.0
        return i-(p[i]-s)/max(p[i]-p[i-1],1e-6)+ (0.5 if False else 0.0)
    i=idx[-1]
    if i==len(p)-1: return float(len(p))
    return i+1+(p[i]-s)/max(p[i]-p[i+1],1e-6)-0.0
def boite(z,mode):
    x0,y0,x1,y1=z; c=im[y0:y1,x0:x1]
    v=c.max(axis=2) if mode!='n' else 255-c.max(axis=2)
    px=np.sort(v,axis=0)[-2:].mean(axis=0); py=np.sort(v,axis=1)[:,-3:].mean(axis=1)
    return x0+bord(px,-1),y0+bord(py,-1),x0+bord(px,1),y0+bord(py,1)
T=json.load(open('H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/outils/etiquettes_zones.json',encoding='utf-8'))
R=[]
print('%-18s %7s %7s %7s %7s | %5s %6s %6s %6s'%('texte','x0','haut','x1','base','cap','taille','etire','x orig'))
for t,z,mode in T:
    b=boite(z,mode); h=b[3]-b[1]; e=encre(t)
    if t in ('OXY PSI','FUEL QTY'): e=(e[0],e[1],e[2],0.014)   # la queue du Q est ignoree par le seuil
    if '\u00b0' in t or t=='%': pass
    s=h/(e[3]-e[1]); k=(b[2]-b[0])/((e[2]-e[0])*s); x=b[0]-e[0]*s*k; y=b[3]-e[3]*s
    R.append([t,round(x,1),round(y,1),round(s,1),round(k,3)])
    print('%-18s %7.1f %7.1f %7.1f %7.1f | %5.1f %6.1f %6.3f %6.1f %6.1f'%(t,*b,h,s,k,x,y))
json.dump(R,open('H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/outils/etiquettes_releve.json','w',encoding='utf-8'),ensure_ascii=False)
