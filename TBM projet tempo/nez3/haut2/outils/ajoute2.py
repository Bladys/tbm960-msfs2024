import json, numpy as np
from scipy.spatial.transform import Rotation as Ro
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
c=json.load(open(W+"/nez3/haut2/cameras.json")); v=json.load(open(W+"/nez3/haut2/vues.json"))
for n in ("7","9"):
    q=np.load(W+"/relecture_nez/train_contre/cam_joint_%s.npy"%n); R=Ro.from_rotvec(q[3:6]).as_matrix(); print(n,np.round(q,3))
    c["j"+n]=dict(f=float(q[6]),c=[640.,360.],R=R.tolist(),t=(-R@q[:3]).tolist(),braquage=0.,compression=0.)
    v["z1j"+n]=dict(photo="j"+n,x0=420,y0=0,w=500,fichier="photos/z1ljcq.jpg")
json.dump(c,open(W+"/nez3/haut2/cameras.json","w")); json.dump(v,open(W+"/nez3/haut2/vues.json","w"))
