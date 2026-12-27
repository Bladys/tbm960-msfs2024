import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from mesures import *
from avion import avion
from PIL import Image, ImageDraw
W,H=1645,721; J=vue.lit('essai_2312/p1_cable.png'); p=np.load('mesure_sol/p1_cam1.npy'); ag=float(np.load('mesure_sol/p1_amort_g.npy'))
D=avion(vue.Decor(taille=1024),portes={'TRAPPE_GPU':2.0},amort_g=ag,cales=True,moteur=False,helice=False,fuselage=False,ailes=False); V=Vue(D,p,W,H,J)
G={'AV_D flanc':(('ROUE_AV_D',),[(1061.5,383.5),(1068,389.5),(1075,395.5),(1081,401),(1086,405)]),
   'AV_D bande':(('ROUE_AV_D',),[(1094,409.0),(1105,409.5),(1117,409.6),(1133,409.2),(1151,408.4)]),
   'AR_D flanc':(('ROUE_AR_D',),[(959.5,288),(964,292.3),(970,297.2),(976,301)]),
   'AR_D bande':(('ROUE_AR_D',),[(979,301.8),(990,301.7),(1000,301.4),(1012,301.0),(1022,300.4)]),
   'AV_G flanc':(('ROUE_AV_G',),[(1396,370.3),(1408,375),(1421,381.3),(1434,389.5),(1447.5,396.9),(1456,399.3)]),
   'AV_G bande':(('ROUE_AV_G',),[(1462,400),(1475,400.2),(1487.5,400),(1500,399.3),(1512,398.5)]),
   'cable sortie D':(('CABLE',),[(1315,456.6),(1323,458.0),(1332,456.6)]),
   'cable sortie G':(('CABLE',),[(1336,459.6),(1344,461.3),(1350,460.6),(1355,459.2)])}
k=5; im=Image.fromarray((np.clip(J,0,1)**.6*255).astype(np.uint8)).resize((W*k,H*k),Image.LANCZOS); dr=ImageDraw.Draw(im); R={}
for nom,(ded,g) in G.items():
    g=np.array(g,float); res=[]
    for u in np.arange(g[0,0],g[-1,0]+.01,1.5):
        v=np.interp(u,g[:,0],g[:,1]); pe=(np.interp(u+2,g[:,0],g[:,1])-np.interp(u-2,g[:,0],g[:,1]))/max(1e-6,min(u+2,g[-1,0])-max(u-2,g[0,0])); n=np.array([-pe,1.]); n/=np.hypot(*n); x,y,f,z=V.bord(u,v,n,demi=2.5,larg=1.2,sig=.45)
        Q,nn=V.point(x-n[0]*.35,y-n[1]*.35,ded)
        if Q is None or f<.02: continue
        # point 3D sur la meme surface, au pixel du bord
        Q0=Q; res.append((x,y,*Q0,f,z)); dr.ellipse((x*k-2,y*k-2,x*k+2,y*k+2),outline=(255,0,255))
    res=np.array(res); R[nom]=res
    if len(res)<3: print(nom,'trop peu',len(res)); continue
    med=np.median(np.abs(res[:,3]-np.median(res[:,3]))); e=res[:,3]-SOL(res[:,4])
    print('%-16s n %3d  x %.2f..%.2f  a %.2f..%.2f  y median %.3f (ecart type %.3f)  ecart au sol prevu median %.3f  min %.3f max %.3f'%(nom,len(res),res[:,2].min(),res[:,2].max(),res[:,4].min(),res[:,4].max(),np.median(res[:,3]),res[:,3].std(),np.median(e),e.min(),e.max()))
    if 'flanc' in nom: c=np.polyfit(res[:,4]-res[:,4].mean(),res[:,3],1); print('      pente locale dy/da %.4f, reste %.3f'%(c[0],(res[:,3]-np.polyval(c,res[:,4]-res[:,4].mean())).std()))
np.save('mesure_sol/p1_coupe.npy',R,allow_pickle=True)
im.crop((1040*k,360*k,1170*k,420*k)).save('mesure_sol/crops/p1_c1.png'); im.crop((950*k,275*k,1035*k,310*k)).save('mesure_sol/crops/p1_c2.png'); im.crop((1385*k,350*k,1525*k,410*k)).save('mesure_sol/crops/p1_c3.png'); im.crop((1300*k,430*k,1375*k,470*k)).save('mesure_sol/crops/p1_c4.png')
