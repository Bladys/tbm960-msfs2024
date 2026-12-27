import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
from peintre import *
V=json.loads(sys.argv[1]); S=scene((1,)) if len(sys.argv)<3 else scene(); C=[np.asarray(Image.open(Z+"sortie/texture/CKP_SIEGES_%s.png"%k).convert("RGB")) for k in ("ALBD","COMP","NORM")]
for k,(o,c,f) in V.items(): rendu(o,c,f,L=900,H=900,nom=k,S=S,C=C,n_ombre=8)
W=Image.new("RGB",(905*min(3,len(V)),905*((len(V)+2)//3)),"white")
for i,k in enumerate(V): W.paste(Image.open(T+"pe_%s.jpg"%k),(905*(i%3),905*(i//3)))
W.save(T+"gros.jpg",quality=92)
