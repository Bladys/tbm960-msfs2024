import json,glob,re,numpy as np,os
O="essai/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Cockpit/attachments/Rays/"
def M(n):
    m=np.eye(4); x,y,z,w=n.get("rotation",[0,0,0,1]); m[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]; m[:3,:3]*=np.array(n.get("scale",[1,1,1])); m[:3,3]=n.get("translation",[0,0,0]); return m
for c in sorted(glob.glob(O+"*/config/systems.cfg")):
    d=os.path.dirname(os.path.dirname(c)); L=re.findall(r"(?m)^lightdef\.\d+ = Name:(\S+) #Type:(\d+) #Index:(\d+).*?#EffectFile:(\S+) #Node:(\S+) #PotentiometerIndex:(\d+)",open(c,encoding="utf-8").read())
    for g in sorted(glob.glob(d+"/model/*LOD0.gltf")):
        j=json.load(open(g,encoding="utf-8")); N=j["nodes"]; par={k:i for i,n in enumerate(N) for k in n.get("children",[])}; I={n["name"]:i for i,n in enumerate(N)}
        for q in L:
            if q[4] not in I: continue
            i=I[q[4]]; m=np.eye(4)
            while i is not None: m=M(N[i])@m; i=par.get(i)
            print(os.path.basename(d)[7:],*q[:4],"pot",q[5],"pos",m[:3,3].round(2),"+Z",m[:3,2].round(2))
