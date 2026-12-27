import numpy as np
from PIL import Image,ImageDraw
def load(p): return np.load("travail/%s_ALBD.npz"%p)
d=load("EMPENNAGE"); pos=d["pos"]
# regroupement par cellules de 4 pouces
c=np.round(pos/4).astype(int); u,inv,n=np.unique(c,axis=0,return_inverse=True,return_counts=True)
# composantes connexes des cellules
S={tuple(x):i for i,x in enumerate(u)}; seen=set(); comps=[]
for i,x in enumerate(u):
    if i in seen: continue
    st=[i]; seen.add(i); cc=[]
    while st:
        k=st.pop(); cc.append(k)
        for dx in (-1,0,1):
          for dy in (-1,0,1):
            for dz in (-1,0,1):
              j=S.get((u[k][0]+dx,u[k][1]+dy,u[k][2]+dz))
              if j is not None and j not in seen: seen.add(j); st.append(j)
    m=np.isin(inv,cc); comps.append((m.sum(),pos[m].min(0),pos[m].max(0),np.median(d["vb"][m],0)))
for q in sorted(comps,key=lambda q:-q[0]):
    if q[0]>60: print("%7d texels x %.0f..%.0f y %.0f..%.0f a %.0f..%.0f avant %s"%(q[0],q[1][0],q[2][0],q[1][1],q[2][1],q[1][2],q[2][2],q[3].astype(int)))
def plot(name,p,w=900):
    d=load(p); pos=d["pos"]; v=d["va"]
    a=pos[:,2]; y=pos[:,1]
    im=Image.new("RGB",(1400,800),"white"); D=ImageDraw.Draw(im)
    lo_a,hi_a,lo_y,hi_y=a.min()-3,a.max()+3,y.min()-3,y.max()+3
    s=min(1400/(hi_a-lo_a),800/(hi_y-lo_y))
    for A,Y,k in zip(a,y,d["key"]):
        X=(hi_a-A)*s; Yp=(hi_y-Y)*s
        D.point((X,Yp),fill=(200,0,0) if "CABINE" in k else (0,0,200))
    im.save(name); print(name,"a",lo_a,hi_a,"y",lo_y,hi_y)
plot("lip.png","OUVRANTS")
