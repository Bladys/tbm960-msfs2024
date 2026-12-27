"""ecart entre le bord bas du fuselage sur la photo et la silhouette du modele (dessous 6)."""
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/peau_livree/outils")
from camp import *
from PIL import Image
P={}
for ph in ("n330kt","n961pg","fhahf554"):
    im=np.asarray(Image.open(W+"fuselage/pointage/photos/%s.jpg"%ph).convert("L"),float); out=[]
    t=np.linspace(np.pi*.55,np.pi*1.45,500)
    for a in np.arange(-93,-168,-4.0):
        Q=S.point(np.where(t>np.pi,t-2*np.pi,t),np.full(500,a)); q=proj(ph,Q); i=int(np.argmax(q[:,1])); u,v=q[i]; c=proj(ph,Q[i:i+1]+np.array([[0,-1.0,0]]))[0]; pp=np.hypot(*(c-q[i]))
        if not (5<u<im.shape[1]-5 and 60<v<im.shape[0]-60): continue
        col=im[int(v)-45:int(v)+46, int(u)-2:int(u)+3].mean(1); g=np.gradient(np.convolve(np.pad(col,2,"edge"),np.ones(5)/5,"valid")); k=int(np.argmax(np.where(np.abs(np.arange(91)-45)<1.6*pp,g,-9))); out.append((round(a,1),round((k-45-(v-int(v)))/pp,2),round(float(g[k]),1)))
    print(ph,[o for o in out if o[2]>4])
