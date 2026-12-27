# compare l'encre (somme des luminosites) de chaque texte de la capture a DejaVu Sans Condensed maigre et gras,
# pour trouver la graisse de la vraie police : 0 = maigre, 1 = gras
import json, numpy as np
from PIL import Image, ImageFont, ImageDraw
im=np.asarray(Image.open('H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/images/16c_mfd_capture_moteur_coupe.jpg').convert('RGB')).astype(float)
Z={(t,tuple(z)):m for t,z,m in json.load(open('H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/outils/etiquettes_zones.json',encoding='utf-8'))}
R=json.load(open('H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/outils/etiquettes_releve.json',encoding='utf-8'))
def encre(t,taille,k,police):
    e=8; f=ImageFont.truetype('C:/Windows/Fonts/'+police,int(round(taille*e)))
    i=Image.new('L',(int(taille*e*len(t))+200,int(taille*e*2)),0); ImageDraw.Draw(i).text((100,int(taille*e*1.4)),t,font=f,fill=255,anchor='ls')
    return np.asarray(i).sum()/255/e/e*k
G=[]
for (cle,m),r in zip(Z.items(),R):
    t,z=cle
    if m!='b' or len(t)<2: continue
    x0,y0,x1,y1=z; c=im[y0:y1,x0:x1].max(axis=2); fond=np.median(c[:, :1]); v=np.clip(c-12,0,None).sum()/243
    a=encre(t,r[3],r[4],'DejaVuSansCondensed.ttf'); b=encre(t,r[3],r[4]*1.0,'DejaVuSansCondensed-Bold.ttf')
    g=(v-a)/(b-a); G.append(g); print('%-12s encre %6.1f maigre %6.1f gras %6.1f  graisse %.2f  taille %.1f'%(t,v,a,b,g,r[3]))
print('mediane %.2f'%np.median(G))
