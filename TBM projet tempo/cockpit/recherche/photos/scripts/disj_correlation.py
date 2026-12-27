# Compare chaque tête de disjoncteur à des chiffres modèles pris sur les têtes nettes de la même image (corrélation normalisée, décalage libre de quelques pixels).
import numpy as np, re, io, contextlib
from PIL import Image, ImageFilter
src=open("../scripts/disj_video_tetes.py",encoding="utf-8").read().split("noms=list(F)")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
VID=Image.open("vid/Z_2505_disj.png").convert("L")
def tv(r,n):
    u,v=pos[(r,n)]; cx,cy=im_xy(u,v); k=4; w=h2=30*k; c,s=np.cos(ang)/k,np.sin(ang)/k
    return np.asarray(VID.transform((w,h2),Image.AFFINE,(c,-s,cx-c*w/2+s*h2/2,s,c,cy-s*w/2-c*h2/2),Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.5)),float)
HW=np.load("c/dj_h.npy"); WW=Image.open("img/tbmaero/dashboard-2022-retouches-RVB.jpg").convert("L")
txt=open("../scripts/disj_rangees.py",encoding="utf-8").read(); R=eval(re.search(r"R = (\{.*?\]\})",txt,re.S).group(1))
def tw(r,i):
    n,vx,vy=R[r][i]; k=3; w=h2=40*k; x0,y0=40+(vx-20)/1.15,150+(vy-20)/1.15; s=1/(1.15*k)
    M=HW@np.array([[s,0,x0],[0,s,y0],[0,0,1]]); M/=M[2,2]
    return np.asarray(WW.transform((w,h2),Image.PERSPECTIVE,tuple(M.flatten()[:8]),Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.5)),float)
def corr(a,t,m=16):   # t : modèle ; a : tête ; meilleur décalage
    b=t[m:-m,m:-m]; b=(b-b.mean())/b.std(); best=-1
    for dy in range(-m,m+1,2):
        for dx in range(-m,m+1,2):
            c=a[m+dy:a.shape[0]-m+dy,m+dx:a.shape[1]-m+dx]; s=c.std()
            if s>1e-6: best=max(best,float((b*(c-c.mean())/s).mean()))
    return best
def centre(a,ref=None):  # recentre sur le barycentre clair
    q=np.clip(a-np.percentile(a,85),0,None); yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]; y0,x0=(q*yy).sum()/q.sum(),(q*xx).sum()/q.sum()
    return np.roll(np.roll(a,int(a.shape[0]/2-y0),0),int(a.shape[1]/2-x0),1)
MOD={"3":["R1 FUEL G 1","R1 FUEL G 2","R2 XPDR 1","R2 AHRS 1","R2 LDG SIG","R3 ADC 2","R3 XPDR 2"],"5":["R1 ENG AFR 1","R1 ENG AFR 2","R2 CAB BLEED","R4 HOME SAFE"],"2":["R2 CPCS 1","R4 SHAKER","R5 CPCS 2"],
     "10":["R3 VDL","R4 R WS","R4 PITOT L"],"7½":["R3 COM 2","R3 IGNITION","R4 STROBE"]}
def juge(nom,T,cles):
    print("==",nom); mods={k:[c for c in v if c in T] for k,v in MOD.items()}
    for c in cles:
        res=[]
        for k,l in mods.items():
            v=[corr(T[c],T[o]) for o in l if o!=c]
            if v: res.append((round(float(np.mean(v)),2),k))
        res.sort(reverse=True); vrai=[k for k,l in mods.items() if c in l]
        print("%-16s %s%s"%(c," ".join("%s:%.2f"%(k,s) for s,k in res[:4]),"   [modèle %s]"%vrai[0] if vrai else ""))
Tv={r+" "+n:tv(r,n) for r,l in F.items() for n,_,_ in l if im_xy(*pos[(r,n)])[1]<628}
masque={"R1 ESS BUS 1","R1 PFD 1","R1 COM 1","R1 GPS/NAV 1","R1 ADC 1","R2 AUDIO","R4 STORM","R3 (8)","R3 (9)","R6 (sans)","R7 (sans)","R8 (sans)","R8 (5)","R7 ADF","R1 FADEC A","R5 FADEC B"}
juge("video V0XP 2505 s",Tv,[k for k in Tv if k not in masque])
alias={"TOUCH 1":"TOUCH 1","AIRFR DE ICE":"AIRFRAME","PROP":"PROP DE ICE","NAV/REC":"NAV/RECOG"}
Tw={r+" "+alias.get(n,n):tw(r,i) for r,l in R.items() for i,(n,_,_) in enumerate(l)}
juge("photo F-WWRJ",Tw,[k for k in Tw if k not in {"R3 (8)","R3 (9)","R7 FUEL SEL"}])
