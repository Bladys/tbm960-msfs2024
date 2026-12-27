"""largeur de la fente cone/capot sur l'image video f1096.38 : profil de luminance en travers du bord, converti en pouces le long de l'axe"""
from video_ar import *
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter1d
im=np.asarray(Image.open("../../refs/bouche/f1096.38_1500_0_2340.jpg").convert("L")).astype(float); v=np.load("cam_ar_0.npy"); p=v[:7]
for AB_,RB_ in ((-4.32,9.93),(-4.94,10.05)):
    th=np.linspace(285,325,400); E=proj(p,cone(AB_,RB_,th)); E2=proj(p,cone(AB_-1,RB_,th)); out=[]
    for x0,y0 in ((469.3,40),(459.3,60),(450,100),(440.5,120),(430.7,140),(419.3,160),(400,183),(385,205)):
        i=np.hypot(E[:,0]-x0,E[:,1]-y0).argmin(); t=E[min(i+2,399)]-E[max(i-2,0)]; t/=np.linalg.norm(t); n=np.array([t[1],-t[0]]); u=E2[i]-E[i]; s=u@n
        if s<0: n,s=-n,-s
        d=np.arange(-8,26,.25); L=np.mean([map_coordinates(im,[y0+k*t[1]+d*n[1],x0+k*t[0]+d*n[0]],order=1) for k in range(-4,5)],0); L=gaussian_filter1d(L,1.5); g=np.gradient(L)
        a=(d>-6)&(d<5); j=d[a][g[a].argmin()]; b_=(d>j+4)&(d<j+22); j2=d[b_][g[b_].argmax()]; out.append((round(j2-j,1),round((j2-j)/s,2)))
    print("bord a %.2f : (fente px, fente po) :"%AB_,out)
