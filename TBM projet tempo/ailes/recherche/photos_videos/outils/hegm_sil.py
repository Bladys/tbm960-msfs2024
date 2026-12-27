"""silhouettes of the wing skin (upper and lower) on the F-HEGM photo : strongest brightness step along columns, sub pixel"""
import numpy as np
from PIL import Image, ImageFilter
D='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/'
im=np.asarray(Image.open(D+'TBM910_F-HEGM_2018-05-28_radome_boudin_cloison_5760.jpg').convert('L').filter(ImageFilter.GaussianBlur(1.5)),float)
def step(x,y,h=22,s=1):
    c=im[int(y)-h:int(y)+h+1,int(x)-3:int(x)+4].mean(1); g=np.gradient(c)*s; k=int(g.argmax()); 
    if 0<k<len(g)-1:
        a,b,d=g[k-1:k+2]; k=k+.5*(a-d)/(a-2*b+d+1e-9)
    return int(y)-h+k,g.max()
print('upper outer (dark->bright going down)')
for x,y in [(3700,1240),(4000,1215),(4250,1188),(4600,1150),(4900,1120),(5150,1094),(5350,1073),(5550,1052),(5700,1037)]: print(x,'%.1f  %.1f'%step(x,y,30))
print('upper inner')
for x,y in [(50,1638),(150,1627),(250,1616),(350,1605),(450,1593),(550,1582),(650,1572),(720,1565)]: print(x,'%.1f  %.1f'%step(x,y,25))
print('lower outer (bright->dark going down) and reverse')
for x,y in [(4400,1985),(4500,1978),(4700,1955),(4900,1930),(5100,1910),(5300,1890),(5500,1870),(5700,1850)]: print(x,'%.1f  %.1f'%step(x,y,40,-1),' | %.1f  %.1f'%step(x,y,40,1))
