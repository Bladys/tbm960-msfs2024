from PIL import Image
import numpy as np
im=np.array(Image.open('rendu_off.png').convert('L')).astype(float)
def vline(x0,x1,ys,h=6):
    # position of the darkest thin vertical line (local contrast) between x0 and x1, averaged on h rows
    r=[]
    for y in ys:
        s=im[y-h:y+h+1,x0-6:x1+7].mean(0)
        k=np.array([s[i]-0.5*(s[i-4]+s[i+4]) for i in range(6,len(s)-6)])
        i=int(k.argmin()); 
        # sub pixel
        if 0<i<len(k)-1:
            a,b,c=k[i-1],k[i],k[i+1]; d=0.5*(a-c)/(a-2*b+c) if (a-2*b+c)!=0 else 0
        else: d=0
        r.append((y,round(x0+i+d,1),round(k[i],1)))
    return r
def hline(y0,y1,xs,h=6):
    r=[]
    for x in xs:
        s=im[y0-6:y1+7,x-h:x+h+1].mean(1)
        k=np.array([s[i]-0.5*(s[i-3]+s[i+3]) for i in range(6,len(s)-6)])
        i=int(k.argmin())
        if 0<i<len(k)-1:
            a,b,c=k[i-1],k[i],k[i+1]; d=0.5*(a-c)/(a-2*b+c) if (a-2*b+c)!=0 else 0
        else: d=0
        r.append((x,round(y0+i+d,1),round(k[i],1)))
    return r
print('cab fwd',vline(1215,1245,[545,560,580,610,630,650,700,720,740]))
print('cab aft',vline(1425,1452,[560,580,615,630,650,700,720,740,750]))
print('cab top',hline(526,545,[1250,1270,1300,1330,1360,1390,1410]))
print('cab bot',hline(765,785,[1290,1310,1340,1360,1380,1400,1410,1420]))
print('pil fwd',vline(815,845,[635,645,655,665,674,692,697]))
print('pil aft',vline(970,995,[585,600,610,620]))
print('pil aft low',vline(955,995,[640,650,660,668]))
print('pil top',hline(550,562,[930,940,950,960]))
print('slant',hline(556,620,[860,870,880,890,900]))
# window of the cabin door: dark glass
g=im<110
row=g[600,1280:1360]; xs=np.where(row)[0]+1280; print('win x',xs.min(),xs.max())
col=g[540:650,1320]; ys=np.where(col)[0]+540; print('win y',ys.min(),ys.max())
for x in (1240,1300,1320,1340,1400,1440):
    col=im[480:560,x]; ys=np.where(col<235)[0]+480; print('crown',x,ys[:3])
# pilot window
for y in (570,600,625,635):
    row=g[y,820:1000]; xs=np.where(row)[0]+820; print('pw',y,xs.min(),xs.max())
for x in (850,900,930,960):
    col=g[540:660,x]; ys=np.where(col)[0]+540; print('pw col',x,ys.min(),ys.max())
# ground
for x in (500,1047):
    col=im[930:1000,x]; print('sol',x,[int(v) for v in col[::3]])
print('----- affinage')
print('pil fwd',vline(823,834,[628,635,642,650,658,666,674,682,692,698],4))
print('pil aft',vline(980,987,[575,585,595,605,615,625,632],4))
print('pil aft low',vline(966,986,[640,648,656,664,672],3))
print('cab top',hline(529,538,[1245,1255,1270,1300,1330,1350,1360,1410,1425,1435]))
print('pil top',hline(553,559,[925,930,940,950,960,970]))
# slanted edge: outer line is above the window frame ; search the first dark line from above
for x in range(840,925,10):
    s=im[540:640,x-1:x+2].mean(1)
    k=[(s[i]-0.5*(s[i-3]+s[i+3])) for i in range(6,94)]
    first=[i+546 for i,v in enumerate(k) if v<-5][:3]
    print('slant',x,first)
s0=(2227-184)/10.736; cx,cy=1200,675; Xc=0.41+(cx-184)/s0
D0=1/(1-1/(303/284.5)); 
print('s0',s0,'Xc',Xc)
Dc=1.937*(303/284.5)/((303/284.5)-1); print('D camera',Dc)
def arm(x,y=0.6): 
    s=s0*Dc/(Dc-y); return Xc+(x-cx)/s
def hgt(yy,y=0.6):
    s=s0*Dc/(Dc-y); return (cy-yy)/s+284.5/s0
for n,x in (('cab fwd top',1230.5),('cab fwd mid',1229),('cab fwd bottom',1226.7),('cab aft top',1441.7),('cab aft mid',1440.7),('cab aft bottom',1438.8),('win fwd',1295.5),('win aft',1343.5),('fairing tip',1400),('pil fwd mid',827.5),('pil fwd low',832),('pil aft',983.5),('nose wheel',501.5),('hinge')if False else ('nose wheel',501.5)):
    print(n,round(arm(x),3), 'no persp',round(0.41+(x-184)/s0,3))
print('main wheel',round(arm(1047,1.937),3))
for n,y,yy in (('cab top fwd',0.35,530.5),('cab top aft',0.35,535),('cab bottom',0.5,775),('win top',0.6,567.5),('win bot',0.6,624.5),('crown at door',0,522.5),('pil top',0.45,556),('fairing at fwd edge',0.62,752)):
    print(n,'height above ground',round(hgt(yy,y),3))
