# TBM 940 D-FBNV (sept. 2025) : ouverture du joint des trois carenages mesuree sur l original, comparee a la prediction de l axe
from PIL import Image
import numpy as np, shutil
Image.MAX_IMAGE_PIXELS=None
T='C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/'
A=np.asarray(Image.open(T+'webfetch-1797928539246-xjk2z9.jpg').convert('L')).astype(float)
def bords(y,x0,x1,dy=1):
    p=A[y-dy:y+dy+1,x0:x1].mean(0); k=np.argmin(p[4:-4])+4; bas=p[k]; 
    hg=np.median(p[:max(3,k-9)]); hd=np.median(p[k+12:]) if k+12<len(p)-3 else np.median(p[-4:])
    # traversees a mi niveau de part et d autre du creux
    i=k
    while i>0 and p[i]<(bas+hg)/2: i-=1
    g=i+((bas+hg)/2-p[i])/(p[i+1]-p[i]+1e-9)
    j=k
    while j<len(p)-1 and p[j]<(bas+hd)/2: j+=1
    d=j-1+((bas+hd)/2-p[j-1])/(p[j]-p[j-1]+1e-9)
    return x0+g,x0+d,bas,hg,hd
for n,ys,x0,x1 in (('externe',(982,984,986),2010,2060),('central',(1288,1292,1296),2008,2064),('interne',(1570,1574,1577),2008,2064)):
    for y in ys: print(n,y,'bord mobile %.1f  bord fixe %.1f  ouverture %.1f px  (niveaux %.0f %.0f %.0f)'%((lambda b:(b[0],b[1],b[1]-b[0],*b[2:]))(bords(y,x0,x1))))
# extremites arriere basses des carenages mobiles : ligne juste au dessus du bord bas, passage clair vers sombre ou ciel en allant vers la gauche
for n,y,x0,x1 in (('externe',985,1918,1945),('central',1294,1905,1935),('interne',1575,1898,1925)):
    print(n,'arriere bas, profil :',[(x,int(A[y-1:y+2,x].mean())) for x in range(x0,x1,2)])
