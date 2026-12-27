# coupes en travers du montant oblique.  coupe_pm.py <npz> <image> <q1,q2,..>
import sys; A=sys.argv[1:]
import numpy as np
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read())
from PIL import Image, ImageDraw, ImageFont
FT=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",13); COL=["#d62728","#1f77b4","#2ca02c","#ff7f0e","#9467bd","#8c564b","#e377c2","#17becf","#bcbd22"]
D=np.load(A[0]); 
def pt_paroi(q0,d0):
    # point de la paroi (avec bosse) a q, profondeur d
    p=np.array([20.0,22.2-.588*(q0),-129.2+.809*q0])
    for _ in range(60):
        r=REL(p[None]); f=np.array([paroi_m(p[None],r)[0], qv(p[None])[0][0]-q0, r[2][0]-d0]); J=[]
        for e in np.eye(3)*.02:
            r2=REL((p+e)[None]); J.append((np.array([paroi_m((p+e)[None],r2)[0], qv((p+e)[None])[0][0]-q0, r2[2][0]-d0])-f)/.02)
        s=np.linalg.lstsq(np.array(J).T,-f,rcond=None)[0]; l=np.linalg.norm(s); p=p+s*min(1,.5/max(l,1e-9))
    return p,f
if __name__=="__main__":
    Q=[float(x) for x in A[2].split(",")]; t=pt_paroi(3.5,-2.6)[0]-pt_paroi(.4,-2.6)[0]; t/=np.linalg.norm(t); print("axe",t.round(3))
    ims=[]
    SEUL=A[3].split(',') if len(A)>3 else None
    for q0 in Q:
        E_=125; im=Image.new('RGB',(int(5.5*E_),int(5*E_)),'white'); dr=ImageDraw.Draw(im); px=lambda p:((p[0]+2.5)*E_,(2-p[1])*E_); y0=4
        for g in np.arange(-3,3.1,.5): dr.line([px((g,-3)),px((g,2))],fill='#ddd' if g else '#999'); dr.line([px((-2.5,g)),px((3,g))],fill='#ddd' if g else '#999')
        if 1:pass
        o,f=pt_paroi(q0,-2.6); G=C.gradient(lambda P:paroi_m(P,REL(P)),o[None],.02)[0]; n=G-(G@t)*t; n/=np.linalg.norm(n); u=np.cross(t,n); print(q0,o.round(3),f.round(4),"n vers glace",n.round(3),"u",u.round(3), "d croit" , (REL((o+.1*u)[None])[2]-REL(o[None])[2]).round(3))
        s=1 if (REL((o+.1*u)[None])[2]-REL(o[None])[2])[0]>0 else -1; u=u*s
        for k in D.files:
            if (SEUL and not any(z in k for z in SEUL)) or not k.endswith("|V") or not (k.startswith("PP_") or k.startswith("VITRE_PILOTE")): continue
            V=D[k]; T=D[k[:-1]+"T"]; h=(V-o)@t; w=(h[T].min(1)<0)&(h[T].max(1)>=0); S=[]
            for tr in T[w]:
                p=[]
                for i,j in ((0,1),(1,2),(2,0)):
                    i,j=tr[i],tr[j]
                    if (h[i]<0)!=(h[j]<0): x=V[i]+(V[j]-V[i])*h[i]/(h[i]-h[j])-o; p.append((x@u,x@n))
                if len(p)==2 and abs(p[0][0])<3.6 and abs(p[0][1])<3.6: S.append(p)
            if S:
                c='#000' if 'GARNITURE_HAUT' in k else COL[len(k)*7%9]; dr.text((4,y0),k[:-2],fill=c,font=FT); y0+=14
                for p in S: dr.line([px(p[0]),px(p[1])],fill=c,width=2)
        dr.text((300,4),"q %.2f"%q0,fill="black",font=FT); ims.append(np.array(im))
    Image.fromarray(np.hstack(ims)).save(A[1])
