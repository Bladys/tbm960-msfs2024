# bord de sortie du tube gauche sur la video : zone sombre de l'interieur, contour en pixels de l'image reduite
from commun import *
from scipy import ndimage as ND
G={"1171.00":(150,250),"1171.50":(300,250),"1172.00":(500,280),"1173.00":(600,380),"1173.75":(500,420),"1174.00":(320,420)}
out={}; ims=[]
for n,(u,v) in G.items():
    im=Image.open(W+"/refs/capot/v%s.jpg"%n).convert("RGB"); g=np.asarray(im).astype(float).max(2); 
    m=ND.binary_opening(g<74,iterations=2); L,_=ND.label(m); z=L==L[v,u]; z=ND.binary_fill_holes(ND.binary_closing(z,iterations=3)); a=np.asarray(im).copy(); e=z^ND.binary_erosion(z); a[ND.binary_dilation(e)]=(255,0,0); ims.append(Image.fromarray(a[:680])); 
    ys,xs=np.nonzero(e); out[n]=np.c_[xs,ys].tolist(); print(n,"zone",z.sum(),"x",xs.min(),xs.max(),"y",ys.min(),ys.max())
json.dump(out,open(MOI+"/bord_video.json","w"))
o=Image.new("RGB",(1172*2,680*3)); [o.paste(i,(1172*(k%2),680*(k//2))) for k,i in enumerate(ims)]; o.save(MOI+"/vues/bord_video.jpg",quality=88)
