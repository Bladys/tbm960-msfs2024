import sys,numpy as np; sys.path.insert(0,sys.path[0])
from nervures import profil
from PIL import Image,ImageDraw
J=[("n2pd",(2972,2348.0),(2978,2398.0),(16,-.45),"roue avant, bloc AR"),("n2pd",(2915,2350),(2922,2400),(45,-1.3),"roue avant, bloc AR, milieu"),("n2pd",(2380,2461),(2384,2528),(50,-1.6),"principal G, bloc AR"),("n2pd",(3860,2413.5),(3862,2480),(30,-.3),"principal D, bloc AR"),("n2pd",(3800,2414.5),(3802,2480.5),(45,-.5),"principal D, bloc AR, gauche")]
im=Image.new("RGB",(1500,1500),"white"); d=ImageDraw.Draw(im)
for k,(ph,p,q,v,t) in enumerate(J):
    s,l=profil(ph,p,q,v,n=500,m=60); L0=np.hypot(q[0]-p[0],q[1]-p[1]); y=s*L0; base=np.convolve(np.pad(l,40,mode="edge"),np.ones(81)/81,"valid"); h=l-base; y0=k*300
    m=np.clip(h/12,-1,1); d.line([(40+s[i]*1420,y0+150-120*m[i]) for i in range(len(s))],fill=(200,0,0),width=2); d.text((45,y0+4),f"{t} {p}->{q}",fill="black")
    for px in range(0,int(L0)+1,5): X=40+px/L0*1420; d.line([(X,y0+270),(X,y0+285)],fill="black"); d.text((X+2,y0+272),str(px),fill="black")
    mi=[i for i in range(3,len(h)-3) if h[i]==min(h[max(0,i-9):i+10])]; print(t,"creux a px :",[round(float(y[i]),1) for i in mi]); 
im.save(sys.path[0]+"/../crops/nervures_n2pd.png")
