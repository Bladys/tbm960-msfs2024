# profondeur du barillet : chaque photo est recalee localement (2 bascules, 2 decalages) sur l'ellipse du roulement, puis cercles de rayon R poses a plusieurs X
import sys; sys.dont_write_bytecode=True
from repere_anneau import *
from PIL import Image, ImageDraw, ImageFont, ImageOps
FT=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",18); OO=dict(q1=(0,0),q2=(950,0),q3=(0,712),q4=(950,712)); A=sys.argv[1:]
VUES=A[0].split(","); R=float(A[1]); XS=[float(q) for q in A[2].split(",")]; k=float(A[3]); sortie=A[4]; demi=float(A[5]) if len(A)>5 else 62
COL=[(255,60,60),(60,255,60),(90,150,255),(255,220,0),(255,0,255),(0,255,255)]; t=np.linspace(0,2*np.pi,241)
def cercle3(X_,r): return np.stack([np.full(len(t),X_),r*np.cos(t),r*np.sin(t)],1)
def local(v):
    # rotation petite autour du centre du roulement + decalage image
    s,g,d,h,b=EL[v]; Xf=-.175 if s=="i" else .175; rr=.90
    def proj(q,L_):
        Rm=Rot.from_rotvec([0,q[0],q[1]]).as_matrix(); return pj(v,glob(L_@Rm.T))+np.array([q[2],q[3]])
    def f(q):
        u=proj(q,cercle3(Xf,rr*(1+q[4]))); e=[u[:,0].min()-g,u[:,0].max()-d,u[:,1].min()-h]+([u[:,1].max()-b] if b is not None else []); return np.r_[np.array(e),q[0]/.10,q[1]/.10,q[2]/10,q[3]/10,q[4]/.03]
    q=least_squares(f,np.zeros(5)).x; return q,(lambda L_: proj(q,L_)),f(q)[:4]
L_=[]
for v in VUES:
    q,pr,e=local(v); print(v,"bascules (deg) %.1f %.1f  decalage px %.1f %.1f  echelle %.3f  reste px"%(math.degrees(q[0]),math.degrees(q[1]),q[2],q[3],q[4]),np.round(e,1))
    c0=pr(np.array([[.3,0,0]]))[0]; x0,y0,x1,y1=c0[0]-demi,c0[1]-demi,c0[0]+demi,c0[1]+demi; im=Image.open(W+"/bas/mount_%s.jpg"%v[:2]).convert("RGB"); ox,oy=OO["q"+v[2]]; x0,y0,x1,y1=[int(z) for z in (x0,y0,x1,y1)]
    c=ImageOps.autocontrast(im.crop((ox+x0,oy+y0,ox+x1,oy+y1)),cutoff=1).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS); nu=c.copy(); d=ImageDraw.Draw(c)
    for X_,col in zip(XS,COL): d.line([((p[0]-x0)*k,(p[1]-y0)*k) for p in pr(cercle3(X_,R))],fill=col,width=1)
    s=EL[v][0]; d.line([((p[0]-x0)*k,(p[1]-y0)*k) for p in pr(cercle3(-.175 if s=="i" else .175,.90))],fill=(255,150,0),width=1)
    d.text((4,4),v,fill=(255,0,255),font=FT); L_+=[nu,c]
for i,(X_,col) in enumerate(zip(XS,COL)): ImageDraw.Draw(L_[1]).text((4,28+20*i),"X %.2f"%X_,fill=col,font=FT)
n=2; l=[L_[i:i+4] for i in range(0,len(L_),4)]; W_=max(sum(i.width+6 for i in q) for q in l); H_=sum(max(i.height for i in q)+6 for q in l); P=Image.new("RGB",(W_,H_)); y=0
for q in l:
    x_=0
    for i in q: P.paste(i,(x_,y)); x_+=i.width+6
    y+=max(i.height for i in q)+6
P.save(W+"/train/travail/verin/ref/"+sortie,quality=92); print(P.size)
