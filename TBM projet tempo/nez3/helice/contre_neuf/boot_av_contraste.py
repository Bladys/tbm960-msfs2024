from logo_video import *
from scipy.ndimage import gaussian_filter
from bande_ba import deroule as dph
def ren(J,ppi,r1,q0,nom):
    Y=gaussian_filter(J@np.array([.3,.59,.11]),(ppi*.06,ppi*.02)); B=gaussian_filter(Y,(ppi*.3,ppi*.9)); D=Y-B; s=np.percentile(np.abs(D),93); G=(128+110*np.clip(D/s,-1,1)).astype(np.uint8); I=Image.fromarray(G).convert("RGB"); d=ImageDraw.Draw(I)
    for r in range(14,26):
        y=(r1-r)*ppi
        if 0<y<I.height: d.line([(0,y),(12,y)],fill=(255,0,0)); d.text((14,y-6),"R%d"%r,fill=(255,0,0))
    for q in np.arange(0,5.1,.5): x=(q-q0)*ppi; d.line([(x,0),(x,I.height)],fill=(255,255,0) if q%1==0 else (120,120,0)); d.text((x+2,2),"%.1f"%q,fill=(255,60,60))
    d.text((60,I.height-14),nom,fill=(0,255,255)); return I
T=[]
J,R_,S=deroule_v(16.8,24.6,-.6,5,ppi=100); T.append(ren(J,100,24.6,-.6,"video face avant"))
for k,n,f_ in (("n330kt",0,'av'),("fhahf651",0,'av'),("fhahf554",0,'av')):
    J,R2,S2=dph(k,n,f_,16.8,24.6,100,x0=-.6,x1=5); T.append(ren(J,100,24.6,-.6,"%s %d %s"%(k,n,f_)))
I=Image.new("RGB",(sum(t.width+6 for t in T),max(t.height for t in T)),(255,0,255)); x=0
for t in T: I.paste(t,(x,0)); x+=t.width+6
I.save("boot_av_contraste.png"); print(I.size)
