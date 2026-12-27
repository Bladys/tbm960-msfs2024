import json, numpy as np, base64, os
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}
class F:
    def __init__(s, chemin):
        s.g=json.load(open(chemin,encoding="utf-8")); s.b=np.fromfile(chemin.replace(".gltf",".bin"),np.uint8); s.nom={n["name"]:i for i,n in enumerate(s.g["nodes"])}
        s.parent={c:i for i,n in enumerate(s.g["nodes"]) for c in n.get("children",[])}
    def acc(s,i):
        a=s.g["accessors"][i]; v=s.g["bufferViews"][a["bufferView"]]; t=CT[a["componentType"]]; n=NC[a["type"]]; o=v.get("byteOffset",0)+a.get("byteOffset",0); st=v.get("byteStride",0); sz=np.dtype(t).itemsize*n
        if st and st!=sz: d=np.lib.stride_tricks.as_strided(s.b[o:o+st*(a["count"]-1)+sz],(a["count"],sz),(st,1)).copy().view(t).reshape(a["count"],n)
        else: d=s.b[o:o+sz*a["count"]].copy().view(t).reshape(a["count"],n)
        d=d.astype(np.float64) if t==np.float32 else d
        if a.get("normalized"): d=d.astype(np.float64)/{np.int8:127,np.uint8:255,np.int16:32767,np.uint16:65535}[t]
        return d
    def local(s,i,anim=None):
        n=s.g["nodes"][i]; T=np.array(n.get("translation",[0,0,0]),float); R=np.array(n.get("rotation",[0,0,0,1]),float); S=np.array(n.get("scale",[1,1,1]),float)
        if anim and i in anim: T=anim[i].get("translation",T); R=anim[i].get("rotation",R); S=anim[i].get("scale",S)
        x,y,z,w=R/np.linalg.norm(R); M=np.eye(4); M[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*S; M[:3,3]=T
        if "matrix" in n: M=np.array(n["matrix"],float).reshape(4,4).T
        return M
    def monde(s,i,anim=None):
        M=s.local(i,anim)
        while i in s.parent: i=s.parent[i]; M=s.local(i,anim)@M
        return M
    def anim(s,nom,t):
        """t de 0 a 1 de la duree totale ; interpolation du simulateur (LINEAR, quaternions en slerp)"""
        a=next(a for a in s.g["animations"] if a["name"]==nom); R={}; fin=max(s.acc(q["input"]).max() for q in a["samplers"])
        for c in a["channels"]:
            q=a["samplers"][c["sampler"]]; T=s.acc(q["input"])[:,0]; V=s.acc(q["output"]); x=np.clip(t*fin,T[0],T[-1]); k=min(max(np.searchsorted(T,x)-1,0),max(len(T)-2,0)); 
            if len(T)==1: v=V[0]
            else:
                f=(x-T[k])/max(T[k+1]-T[k],1e-9); A,B=V[k],V[k+1]
                if c["target"]["path"]=="rotation":
                    d=(A*B).sum(); B=B if d>=0 else -B; d=abs(d)
                    if d>.99999: v=A+(B-A)*f
                    else: w=np.arccos(d); v=(np.sin((1-f)*w)*A+np.sin(f*w)*B)/np.sin(w)
                    v=v/np.linalg.norm(v)
                else: v=A+(B-A)*f
            R.setdefault(c["target"]["node"],{})[c["target"]["path"]]=v
        return R
