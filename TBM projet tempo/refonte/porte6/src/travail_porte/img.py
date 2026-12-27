# images : $PY img.py <vues|zebre|autre> ; vue des photos avec les mailles de porte6 a la place des panneaux nus
import sys,pickle,os,json; T="H:/TBM 980/TBM 960/TBM projet tempo/"; W=T+"refonte/porte6/"; sys.path.insert(0,W+"src"); import numpy as np, peau as K, peau_images as PI; from PIL import Image
D=pickle.load(open(W+"src/travail_porte/mailles.pkl","rb")); C=dict(z_sable=(216,205,184),z_cuir_paroi=(166,152,135),z_moule_paroi=(150,138,122),joint_noir=(22,22,22),noir_mat=(14,14,14),garniture_noire=(35,35,36))
L=[]
for n,(V,N,F,U,t) in D.items():
    m=K.Maille(V,N,F,U,t)
    for k in np.unique(m.T.astype(str)): s=m.garde(k); L.append((s.V*.0254,s.N,s.triangles(),C.get(k,(200,0,150))))
PI.PK=W+"src/travail_porte/scene.pkl"; pickle.dump(L,open(PI.PK,"wb"))
CAM=PI.CAM
def cam(nom,o,c,f=.75): 
    o,c=np.array(o)*.0254,np.array(c)*.0254; d=c-o; d/=np.linalg.norm(d); CAM[nom]=[[1200,900],[*o,np.arctan2(d[0],d[2]),np.arcsin(d[1]),f,0.0]]
cam("face",(-6,9,-131),(24,9,-130),.62); cam("avant",(6,12,-136),(24,5,-119),.9); cam("droite",(8,8,-133),(-24,6,-130),.6); cam("haut",(-2,14,-140),(20,22,-126),.8); cam("bas",(4,2,-122),(23,-5,-121),.8); cam("ph",(12,14,-133),(21.5,20.5,-129),1.3); cam("buse",(10,10,-126),(23,5.5,-119.5),1.1); cam("pilote",(9.5,17,-139),(24,7,-124),.7)
cam("ent",(12,4,-126),(23,-1,-112),.8); cam("entd",(-8,4,-128),(-23,0,-116),.6)
v=sys.argv[1].split(","); z="zebre" in sys.argv; ph="photo" in sys.argv; L_=[]
for k in v:
    im=PI.rend(k,1000,z)
    if ph: q=Image.open(T+"refonte/retours_copie5/%s.webp"%k).convert("RGB").resize(im.size); w=Image.new("RGB",(2006,im.size[1])); w.paste(q,(0,0)); w.paste(im,(1006,0)); im=w
    L_.append(im)
n=2 if len(L_)>1 and not ph else 1; w=max(i.size[0] for i in L_); h=max(i.size[1] for i in L_); A=Image.new("RGB",(w*n+6*(n-1),(h+6)*((len(L_)+n-1)//n)))
for i,im in enumerate(L_): A.paste(im,((i%n)*(w+6),(i//n)*(h+6)))
A.save(sys.argv[2],quality=88); print(A.size)
