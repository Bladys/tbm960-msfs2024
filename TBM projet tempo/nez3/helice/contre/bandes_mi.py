# -*- coding: utf-8 -*-
"""limites des bandes du bout, relevees en travers de la corde sur les vues deroulees, contre les lignes brisees du modele"""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from bf_auto import *
rs=lambda s: K.D_STATION+K._K*s
MOD=[(np.array(L_)[:,1],rs(np.array(L_)[:,0])) for L_ in (K.BANDE_ARGENT,K.BANDE_NOIRE,K.BANDE_BLANCHE)]
U=np.array([.12,.2,.3,.4,.5,.6,.7,.8,.9]); T=[]
def lum(J): return J@np.array([.3,.59,.11])
VUES=[("n330kt",0,'av'),("fhahf651",0,'av'),("fhahf554",0,'av'),("n960dh",0,'av'),("n961pg",2,'av')]
im_=[]
for k,num,face in VUES:
    ppi=40; J,R_,S=deroule(k,num,face,38.5,46,ppi,x0=-1,x1=9); Y=gaussian_filter(lum(J),(1.2,2.5)); im_.append(montre(J,R_,S,ppi,1.2,lig=False)); d=ImageDraw.Draw(im_[-1])
    print("\n%s %d %s  (R de la limite : argent/noir, noir/blanc, blanc/noir ; ecart au modele)"%(k,num,face)); E=[[],[],[]]
    for u_ in U:
        L=[]
        for i,(uu,rr) in enumerate(MOD):
            rm=float(np.interp(u_,uu,rr)); 
            m=np.abs(R_-rm)<.75; Rm=R_[m]; col=np.array([np.interp(u_*corde(r),S,Y[j]) for j,r in zip(np.where(m)[0],Rm)]); g=np.gradient(col,-1/ppi)   # d/dR
            sg=[1,-1,1][i]; j=(g*sg).argmax(); L.append(Rm[j]); E[i].append(Rm[j]-rm); 
            x=(u_*corde(Rm[j])+1)*ppi; y=(R_[0]-Rm[j])*ppi; d.ellipse([x-3,y-3,x+3,y+3],outline=(255,0,255)); y2=(R_[0]-rm)*ppi; d.ellipse([x-3,y2-3,x+3,y2+3],outline=(0,255,0))
    for i,n in enumerate(("argent/noir","noir/blanc ","blanc/noir ")): print("  ",n," ".join("%+5.2f"%e for e in E[i])); T.append((k,i,E[i]))
print("\nU          "," ".join("%5.2f"%u_ for u_ in U))
for i,n in enumerate(("argent/noir","noir/blanc ","blanc/noir ")): 
    M=np.array([e for k,j,e in T if j==i]); print("mediane",n," ".join("%+5.2f"%v for v in np.median(M,0)))
w=sum(i.width+6 for i in im_); I=Image.new("RGB",(w,im_[0].height),(255,0,255)); x=0
for i in im_: I.paste(i,(x,0)); x+=i.width+6
I.save("bandes_mi.png"); print(I.size)
