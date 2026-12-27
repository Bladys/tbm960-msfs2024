import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from mesures import *
from avion import avion
from PIL import Image, ImageDraw
W,H=1364,866
D=vue.Decor(taille=1024); D.ajoute('TBM960_GROUPE_PARC',0,{'GPU_APPROCHE':0,'GPU_CABLE':99},sans=('CABLE_RANGE','CABLE_RANGE_MESH'))
J=vue.lit('essai_2312/p2_groupe.png'); p=np.load('mesure_sol/p2_cam3.npy'); V=Vue(D,p,W,H,J)
guides={'AV_G':(['ROUE_AV_G'],[(296,826.5),(307,828),(320,827.8),(330,827.2),(350,824.6),(370,821.5),(385,819.3),(400,818.4),(430,818.0),(445,817.4),(460,816.8),(470,815.2),(480,812.6)]),
        'AR_G':(['ROUE_AR_G'],[(984,778.0),(1000,779),(1016,778.9),(1040,777.3),(1070,775),(1100,772.8),(1130,770),(1144,767.5)])}
im=Image.fromarray((J*255).astype(np.uint8)).resize((W*4,H*4),Image.LANCZOS); dr=ImageDraw.Draw(im); res=[]
for w,(ded,g) in guides.items():
    g=np.array(g,float)
    for u in np.arange(g[0,0]+1,g[-1,0],2.0):
        if w=='AV_G' and 372<u<402: continue      # la jante claire touche la ligne
        v=np.interp(u,g[:,0],g[:,1]); pente=(np.interp(u+3,g[:,0],g[:,1])-np.interp(u-3,g[:,0],g[:,1]))/6; n=np.array([-pente,1.]); x,y,f,z=V.bord(u,v,n,demi=2.5,larg=1.5)
        if f<.02: continue
        Q,nn=V.point(x,y-.15,ded)
        if Q is None: continue
        Q2=V.p[:3]+cam.rayon(p,[[x,y]])[0]*np.linalg.norm(Q-V.p[:3]); res.append((0 if w=='AV_G' else 1,x,y,*Q,f,z)); dr.ellipse((x*4-2,y*4-2,x*4+2,y*4+2),outline=(255,0,255))
res=np.array(res); np.save('mesure_sol/p2_coupe.npy',res)
im.crop((1000,3040,2080,3400)).save('mesure_sol/crops/p2_coupe_av_pts.png'); im.crop((3760,2920,4760,3180)).save('mesure_sol/crops/p2_coupe_ar_pts.png')
for k,nom in ((0,'AV_G'),(1,'AR_G')):
    r=res[res[:,0]==k]; print(nom,len(r))
    for l in r[::6]: print('  u %.1f v %.2f  x %.2f y %.3f a %.2f  sol prevu %.3f  ecart %.3f  force %.3f'%(l[1],l[2],l[3],l[4],l[5],SOL(l[5]),l[4]-SOL(l[5]),l[6]))
    e=r[:,4]-SOL(r[:,5]); c=np.polyfit(r[:,5]-r[:,5].mean(),r[:,4],1); print('  a moyen %.2f ; ecart moyen %.3f median %.3f ecart type %.3f min %.3f max %.3f ; pente locale dy/da %.5f'%(r[:,5].mean(),e.mean(),np.median(e),e.std(),e.min(),e.max(),c[0]))
m0,m1=[np.median(res[res[:,0]==k][:,3:6],0) for k in (0,1)]; print('pente entre les deux roues',(m0[1]-m1[1])/(m0[2]-m1[2]),'prevue -0.005345')
