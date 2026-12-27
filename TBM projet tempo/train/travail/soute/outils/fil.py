# geometrie de cotes_train.py en fil de fer sur z1ljcq (image video t = 410 s)
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,SP+"/train/travail/soute/outils"); sys.dont_write_bytecode=True
import rayons as r, cotes_train as K
E=2.4; im=Image.open(SP+"/train/photos/z1ljcq.jpg").convert("RGB"); b=(250,0,900,620)
c=np.asarray(im.crop(b).resize((int((b[2]-b[0])*E),int((b[3]-b[1])*E)),Image.LANCZOS)).astype(float)/255; c=c**.62; J=Image.fromarray((c*255).astype(np.uint8)); d=ImageDraw.Draw(J); f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",14)
def P2(P): u=r.px(P)/1.5; return [((x-b[0])*E,(y-b[1])*E) for x,y in u]
def L(P,col,w=2,t=None):
    P=np.asarray(P,float); a=r.CA; dev=(P-a[:3])@r.R[2]>1.0
    Q=P2(P)
    for i in range(len(Q)-1):
        if dev[i] and dev[i+1]: d.line((*Q[i],*Q[i+1]),fill=col,width=w)
    if t and dev[len(Q)//2]: d.text((Q[len(Q)//2][0]+4,Q[len(Q)//2][1]-8),t,fill=col,font=f)
def seg(p,q,n=20): return np.linspace(np.array(p,float),np.array(q,float),n)
def cer(c0,n,rr,m=40):
    n=np.array(n,float)/np.linalg.norm(n); a=np.cross(n,[0,1,0] if abs(n[1])<.9 else [1,0,0]); a/=np.linalg.norm(a); bb=np.cross(n,a); w=np.linspace(0,2*np.pi,m); return np.array(c0)+rr*(np.cos(w)[:,None]*a+np.sin(w)[:,None]*bb)
A=K.ARBRE
if __name__=="__main__":
    L(seg((-4.35,A[1],A[2]),(4.6,A[1],A[2])),(255,255,0),2,"arbre")
    for s in (1,-1):
        q=K._pt(K.m_porte(s,K.ouverture(s)),K.accroche(s)); L(seg(K.bout_manivelle(s,0),q),(0,255,0),2,"bielle porte"); L(seg((K.MANIVELLE_X[s],A[1],A[2]),K.bout_manivelle(s,0)),(0,200,0),2)
        for a0,a1 in ((-45.05,-91.8),): L([(s*K.paroi_puits(a),K.y_ventre(a),a) for a in np.linspace(a0,a1,40)],(0,255,255),2,"bord")
        pa=dict(K.PATTE_A); L(seg([s*pa["depart"][0],*pa["depart"][1:]],[s*pa["chape"][0],*pa["chape"][1:]]),(255,120,255),3,"patte A"); L(cer([s*pa["chape"][0],*pa["chape"][1:]],(0,0,1),pa["r"]),(255,120,255))
        pb=dict(K.PATTE_B); L(seg([s*pb["depart"][0],*pb["depart"][1:]],[s*pb["bout"][0],*pb["bout"][1:]]),(200,80,200),2,"patte B")
    L(seg(K.AXE_VERIN,K.VERIN_AR),(255,140,0),2,"verin"); L(cer(K.VERIN_AR,(1,0,0),1.475),(255,140,0))
    L(seg(K.RELAIS["a"],K.RESSORT["trou"]),(255,255,255),2,"tube ressort"); L(cer((-3.5,-23.1,-81.25),(0,0,1),.86),(255,255,255)); L(cer(K.RELAIS["pivot"],(0,1,0),.6),(255,255,255),2,"relais")
    D=[(x,y,-75.0) for x,y in K.DECOUPE_CLOISON]; D.append(D[0]); L(np.concatenate([seg(D[i],D[i+1],8) for i in range(len(D)-1)]),(255,60,60),2,"decoupe K")
    L([(-7.4,-8.9,-75.2),(7.4,-8.9,-75.2)],(255,60,60),1); L([(7.4,-8.9,-75.2),(7.4,-24,-75.2)],(255,60,60),1); L([(-7.4,-8.9,-75.2),(-7.4,-24,-75.2)],(255,60,60),1)
    J.save(SP+"/train/travail/soute/cmp/fil_K.jpg",quality=92); print(J.size)
