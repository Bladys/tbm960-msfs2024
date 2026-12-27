# k122.py : epaisseur apparente des biellettes (mi-hauteur), photo et rendu, vues bl et p2
import numpy as np, json
from PIL import Image
from k39 import SRC, ech
VU=json.load(open("cams.json"))["vues"]
def larg(A,p,q,sc,off):
    p,q=(np.array(t,float) for t in (p,q)); u=(q-p)/np.linalg.norm(q-p); n=np.array([-u[1],u[0]]); t=np.linspace(.3,.7,41); s=np.linspace(-7,7,281); P=p+np.outer(t,q-p); v=[]
    for a in s: X=(P+a*n-off)*sc; v.append(ech(A,X[:,0],X[:,1]).mean())
    v=np.array(v); c=np.argmax(np.where(abs(s)<3,v,0)); b=np.array([v[max(0,c-90):c].min(),v[c:c+90].min()]); m=(v[c]+b.max())/2; m2=(v[c]+b.min())/2
    i=c; 
    while i>0 and v[i]>m2: i-=1
    j=c
    while j<len(s)-1 and v[j]>m2: j+=1
    return round(s[c],2),round(s[j]-s[i],2),round(v[c]),b.round().tolist()
R={"bl":[((3086.1,1612.7),(3093.5,1590.3)),((3118.5,1616.3),(3126.5,1593.0))],"p2":[((3137,1243),(3165,1229)),((3154,1247),(3181,1233))]}
for v,vue,k in (("bl","bl_guig",18.5),("p2","p2_mouth",13.7)):
    I=np.asarray(Image.open("../../recherche/empennage/photos/"+SRC[v]).convert("RGB")).astype(float); r=Image.open("vues/r_%s.png"%vue).convert("RGB"); q=VU[vue]; r1=r.resize((int(q["w"]),int(q["h"])),Image.BOX); B=np.asarray(r1).astype(float)
    for p,s in R[v]: print(v,"photo",larg(I,p,s,1.0,np.zeros(2)),"rendu a la meme finesse",larg(B,p,s,1.0,np.array([q["x0"],q["y0"]])),"px ; %.1f px/in"%k)
