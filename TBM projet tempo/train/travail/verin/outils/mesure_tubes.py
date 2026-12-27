import sys, json, math
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/travail/verin/outils")
from faisceau_att import *
J=json.load(open(W+"/train/travail/verin/faisceau_att3.json")); f=J["f"]; P={k:np.array(p) for k,p in J["points"].items()}
def cam(v): p=np.array(J["poses"][v]); return Rot.from_rotvec(p[:3]).as_matrix(),p[3:6]
def prof(v,a,b,x):                                                                          # profondeur du point de la droite a-b qui se projette a l'abscisse x de la vue
    R,t=cam(v); best=None
    for s in np.linspace(-.2,1.2,1401):
        q=R@(a+s*(b-a))+t; u=f*q[0]/q[2]+W_/2; u=W_-u if v.startswith("lh") else u
        if best is None or abs(u-x)<best[0]: best=(abs(u-x),q[2],s)
    return best
A=(P["AP"]+P["AQ"])/2; D=(P["Sa"]+P["Sb"])/2; R0=(P["RC"]+P["RF"])/2
for nom,v,a,b,x,px in (("patte A","lh3",A,D,400,38.7),("patte A","rh1",A,D,440,32.9),("patte B","lh1",P["B"],R0,450,24.8),("patte C","rh3",R0,P["C"],740,27.6),
    ("anneau","rh1",R0,R0+[0,.1,0],None,63),("anneau","lh3",R0,R0+[0,.1,0],None,62),("anneau","rh3",R0,R0+[0,.1,0],None,66),("douille l","lh3",D,D+[0,.1,0],None,84.5),("rotule","rh1",P["DB"],P["DB"]+[0,.1,0],None,19)):
    if x is None: R,t=cam(v); z=(R@a+t)[2]; s=0
    else: _,z,s=prof(v,a,b,x)
    print("%-9s %s  profondeur %.1f  -> %.2f in"%(nom,v,z,px*z/f))
