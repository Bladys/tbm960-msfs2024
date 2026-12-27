# trappes, charnieres et ouverture de K en fil de fer sur une image de la video, pour une camera donnee
import sys, numpy as np; sys.dont_write_bytecode=True
from PIL import Image, ImageDraw, ImageFont
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path[:0]=[SP+"/train/travail/soute/outils",SP+"/train/src"]
import cotes_train as K
def seg(p,q,n=24): return np.linspace(np.array(p,float),np.array(q,float),n)
def porte(c,u,a,v=0.): return K._pt(K.m_porte(c,K.ouverture(c)),(c*(K.x_charniere(a)-u),K.y_ventre(a)+v,a))
def dessine(px,cam,fichier,sortie,E=1.,k=1.5,gam=.7,b=None,av=1.0):
    im=Image.open(fichier).convert("RGB"); b=b or (0,0,im.width,im.height); c=np.asarray(im.crop(b).resize((int((b[2]-b[0])*E),int((b[3]-b[1])*E)),Image.LANCZOS)).astype(float)/255; J=Image.fromarray(((c**gam)*255).astype(np.uint8)); d=ImageDraw.Draw(J); f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",14)
    def L(P,col,w=2,t=None):
        P=np.asarray(P,float); z=(P-cam[0])@cam[1][2]; Q=[((x/k-b[0])*E,(y/k-b[1])*E) for x,y in px(P)]
        for i in range(len(Q)-1):
            if z[i]>av and z[i+1]>av and max(map(abs,Q[i]+Q[i+1]))<6000: d.line((*Q[i],*Q[i+1]),fill=col,width=w)
        m=len(Q)//2
        if t and z[m]>av: d.text((Q[m][0]+4,Q[m][1]-8),t,fill=col,font=f)
    for s,col in ((1,(0,255,120)),(-1,(255,220,0))):
        A=np.linspace(K.A_AVANT,-87.3,40); L([porte(s,0,a) for a in A],col,2,"charniere"); L([porte(s,K.x_charniere(a)-.06,a) for a in np.linspace(K.A_AVANT,-80.7,30)],col,2); L([porte(s,u,K.A_AVANT) for u in np.linspace(0,5.9,8)],col,2,"av"); L([porte(s,u,-87.3) for u in np.linspace(0,1.8,4)],col,2,"ar"); L([porte(s,u,-80.7) for u in np.linspace(0,6.4,8)],col,1,"pli")
        for f0,f1 in K.CHARNIERES:
            a0,a1=(K.A_AVANT+(K.A_ARRIERE-K.A_AVANT)*q for q in (f0,f1)); L([porte(s,0,a0),porte(s,1.,a0),*[porte(s,1.,a) for a in np.linspace(a0,a1,6)],porte(s,0,a1)],(255,80,255),2,"%.1f"%a1)
        L([(s*K.paroi_puits(a),K.y_ventre(a),a) for a in np.linspace(-45.05,-91.8,40)],(0,220,255),1); L([(s*(K.x_charniere(a)+.2),K.y_ventre(a)+1.18,a) for a in np.linspace(-45.3,-91.5,40)],(120,160,255),1,"poutre")
    L(seg((-6.76,K.y_ventre(-91.8),-91.8),(6.76,K.y_ventre(-91.8),-91.8)),(0,220,255),2,"bord ar")
    J.save(sortie,quality=90); print(sortie,J.size)
if __name__=="__main__":
    import rayons as r
    dessine(r.px,(r.CA[:3],r.R),SP+"/train/photos/z1ljcq.jpg",SP+"/train/travail/soute/cmp/fil2_z1.jpg",1.2)
