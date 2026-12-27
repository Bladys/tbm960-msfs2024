exec(open("com.py").read())
def unit(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-15)
c,ea,eb,n=np.load("axes.npy")
if ea[1]<0: ea=-ea
eb=np.cross(n,ea)
A=lambda P: np.stack([(P-c)@ea*MM,(P-c)@eb*MM,-(P-c)@n*MM],-1)
P=A(V[T[ic]])
fn=unit(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))
from PIL import Image, ImageDraw
im=Image.new("RGB",(1200,640),"white"); d=ImageDraw.Draw(im); S=40
for k,s in enumerate((1,-1)):
    for i,t in enumerate(P):
        cn=t.mean(0)
        if cn[0]*s<34 or cn[2]<10: continue
        pts=[(k*600+40+(p[0]*s-34)*S, 320-p[1]*S) for p in t]
        d.polygon(pts,outline=(0,0,0))
        for p,q in zip(t,pts): d.text((q[0]+1,q[1]-6),"%.1f"%p[2],fill=(200,0,0))
    d.text((k*600+10,8),"fond du creux, bout %s : profondeur (mm) aux sommets"%("haut" if s>0 else "bas"),fill="black")
im.save("fond.png")
# profil du fond le long de l'axe, au milieu
s=A(V[np.unique(T[ic])]); m=(np.abs(s[:,1])<2.5)&(s[:,2]>12)&(np.abs(s[:,0])>34)
for p in sorted(s[m].tolist()): print("  long %+.1f travers %+.2f prof %.2f"%tuple(p))
