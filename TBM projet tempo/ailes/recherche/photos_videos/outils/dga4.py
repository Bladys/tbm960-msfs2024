"""flap angle and axis from the triangulated points (three variants), then rectified plan views of both wings, flaps in landing position"""
import dga as D; from dga import *
import sys
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageEnhance
B='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/'
def charge(f):
    V=np.load(f,allow_pickle=True); x=V['x']; N=[str(n) for n in V['N']] if 'N' in V else D.N; return x,V['R5'],V['R6'],N,dict(zip(N,x[23:].reshape(-1,3)))
def bilan(f):
    x,R5,R6,N,X=charge(f); z0,fg,fd=x[20:23]; print('==',f)
    # neutral trailing edge : z of the official section, corrected by the mean of both ailerons
    zt=lambda y,fl:float(z0+y*np.tan(np.radians(6.5))-.75*A.c(y)*np.sin(np.radians(2))+fl*(y/6.0805)**2)
    d=[(X['ailBFint'+s][2]-zt(abs(X['ailBFint'+s][1]),fl)) for s,fl in (('G',fg),('D',fd))]; print(' aileron inner TE corner above the neutral section : L %+.3f  R %+.3f  mean %+.3f m'%(*d,np.mean(d)))
    for nm,rn,s,fl in (('bfExtG','railExtG','G',fg),('bfExtD','railExtD','D',fd),('bfIntG','railIntG','G',fg)):
        p=X[nm]; q=X[rn]; y=abs(p[1]); C=float(A.c(y)); T0=np.array([float(A.TE(y)),zt(y,fl)+np.mean(d)*(y/5.1)]); T1=np.array([p[0],p[2]]); v=T1-T0
        # flap surface chord vector measured (rail end -> TE), brought to the section of the TE station
        yq=abs(q[1]); w=np.array([q[0]-p[0]-(LIP[1]*-0),q[2]-p[2]]); w=w-np.array([(-.0822+.0)*(yq-y)*1.,.1139*(yq-y)])
        (au,zu),(al,zl)=A.section(y,6.5,2.,0.,n=1601); L=np.hypot(*w); m=au>A.LE(y)+.6*C; dist=np.hypot(au[m]-au[-1],zu[m]-zu[-1]); k=np.argmin(abs(dist-L)); w0=np.array([au[m][k]-au[-1],zu[m][k]-zu[-1]])
        an=np.degrees(np.arctan2(w[1],-w[0])-np.arctan2(w0[1],-w0[0]))
        out=[]
        for th in (34.,an):
            t=np.radians(-th); c_,s_=np.cos(t),np.sin(t); Rm=np.array([[c_,-s_],[s_,c_]]); P=np.linalg.solve(np.eye(2)-Rm,T1-Rm@T0); out.append(P)
        P=out[0]; print(' %-7s |Y| %.3f c %.3f : TE up (%.3f %.3f) -> landing (%.3f %.3f) : aft %+.3f down %.3f m | angle from surface %.1f deg | axis at 34 deg : arm %.3f z %.3f = TE%+.3f %+.3f = %.3f c, %.3f c below the TE'%(nm,y,C,*T0,*T1,v[0],-v[1],an,*P,P[0]-T0[0],P[1]-T0[1],(P[0]-A.LE(y))/C,(T0[1]-P[1])/C))
def vue(k,cote,f='dga_A.npz',mm=3,contraste=False,src=None):
    x,R5,R6,N,X=charge(f); z0,fg,fd=x[20:23]; cam=x[:10] if k==5 else x[10:20]; R0=R5 if k==5 else R6; sg=-1 if cote=='G' else 1; fl=fg if cote=='G' else fd
    im=np.asarray(Image.open(B+src).convert('RGB')).astype(float); H,W=im.shape[:2]
    ar=np.arange(3.92,6.42,mm/1000); ys=np.arange(.45,6.50,mm/1000); sens=-1 if cote=='G' else 1; ys=ys[::sens]; Ym,Am=np.meshgrid(ys,ar)
    Z=surf(Am,Ym,z0,fl)
    # beyond the official TE keep the TE height ; ahead of the LE keep the LE height (surf clips)
    G=np.array([X[n] for n in ('bfExtG','bfIntG','railExtG','railIntG')]) ; G=G*[1,-1,1]
    if cote=='D': G=G+np.array([[0,0,X['bfExtD'][2]-X['bfExtG'][2]],[0,0,0],[0,0,X['railExtD'][2]-X['railExtG'][2]],[0,0,0]])
    C=G.mean(0); n=np.linalg.svd(G-C)[2][2]; n*=np.sign(n[2]); Zf=C[2]-((Am-C[0])*n[0]+(Ym-C[1])*n[1])/n[2]
    vol=(Am>LIP[0]+LIP[1]*Ym)&(Ym>.80)&(Ym<5.105+0*Ym); vol|=(Am>5.70-.0*Ym)&(Ym>5.0)&(Ym<5.16)
    Z=np.where(vol,Zf,Z); P=np.c_[Am.ravel(),sg*Ym.ravel(),Z.ravel()]; q=pj(cam,R0,P,k); u,v=q[:,0],q[:,1]; ok=(u>0)&(v>0)&(u<W-2)&(v<H-2); u0=np.clip(u.astype(int),0,W-2); v0=np.clip(v.astype(int),0,H-2); a=(u-u0)[:,None]; b=(v-v0)[:,None]
    o=(1-a)*(1-b)*im[v0,u0]+a*(1-b)*im[v0,u0+1]+(1-a)*b*im[v0+1,u0]+a*b*im[v0+1,u0+1]; o[~ok]=0; o=o.reshape(Am.shape+(3,)); O=Image.fromarray(np.clip(o,0,255).astype('uint8'))
    if contraste: O=ImageOps.autocontrast(O,cutoff=.5); O=ImageEnhance.Contrast(O).enhance(1.15)
    m=34; F=Image.new('RGB',(O.width+2*m,O.height+2*m),(25,25,25)); F.paste(O,(m,m)); g=ImageDraw.Draw(F); f1=ImageFont.truetype('arial.ttf',13)
    for y in np.arange(.5,6.5,.1):
        X0=m+(y-ys[0])*sens*1000/mm; L=10 if abs(y*2-round(y*2))<.01 else 5; g.line((X0,m-L,X0,m),fill=(255,210,0)); 
        if L==10: g.text((X0-9,4),'%.1f'%y,fill=(255,210,0),font=f1)
    for xi in range(20,256,10):
        X0=m+(xi*.0254-ys[0])*sens*1000/mm; g.line((X0,m+O.height,X0,m+O.height+8),fill=(120,220,255)); g.text((X0-9,m+O.height+12),'%d'%xi,fill=(120,220,255),font=f1)
    for a_ in np.arange(4.0,6.41,.1):
        Y0=m+(a_-ar[0])*1000/mm; g.line((m-7,Y0,m,Y0),fill=(255,210,0)); g.text((3,Y0-7),'%.1f'%a_,fill=(255,210,0),font=f1)
    for ai in range(-205,-110,5):
        Y0=m+((43.25-ai)*.0254-ar[0])*1000/mm; g.line((m+O.width,Y0,m+O.width+7,Y0),fill=(120,220,255)); g.text((m+O.width+8,Y0-7),'%d'%ai,fill=(120,220,255),font=f1)
    n='ortho_dga_photo%d_%s.jpg'%(k,'gauche' if cote=='G' else 'droite'); F.save(B+'vues/'+n,quality=92); print(n,F.size)
if __name__=='__main__':
    for f in ('dga.npz','dga_A.npz','dga_B.npz'): bilan(f)
    a='TBM940_DGA1372_2021_sol_dessus_gauche_volets34_3488.jpg'; b='TBM940_DGA1372_2021_sol_vue_de_dessus_volets34_1920.jpg'
    vue(5,'G',src=a); vue(6,'G',src=b); vue(6,'D',src=b); vue(5,'D',src=a)
