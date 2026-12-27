import sys; sys.dont_write_bytecode=True; sys.path.insert(0,r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, math, cotes_train as K
def jeux(z_ar,zg,za=None,xg=None,xa=None):
    D=K.DIR_ARBRE; G=K.DIR_GALET; s=(D["z"],G["z"],D["x"],G["x"]); 
    if za is not None: D["z"]=za
    G["z"]=zg
    if xg: G["x"]=xg
    if xa: D["x"]=xa
    out=[]
    for b in (-28,-20,-10,-5,0,5,10,20,28):
        g=math.radians(K.angle_leviers(b)); q=math.radians(b); r=[]
        for c in (1,-1):
            # rotation autour de Y, positive : avant (Z) vers la gauche (X)
            dx,dz=c*G["x"]-c*D["x"],G["z"]-D["z"]; X=c*D["x"]+dx*math.cos(g)+dz*math.sin(g); Z=D["z"]-dx*math.sin(g)+dz*math.cos(g)
            # dans le repere de la came (tournee de q)
            Zc=X*math.sin(-q)*-1*-1+Z*math.cos(q) if False else -X*math.sin(q)*-1+Z*math.cos(q); Xc=X*math.cos(q)-Z*math.sin(q)
            r.append((round(z_ar-(Zc+G["r"]),3),round(Xc,2)))
        out.append((b,round(math.degrees(g),1),r))
    D["z"],G["z"],D["x"],G["x"]=s; return out
for a in ((-.24,-.58),(-.50,-.84),(-.50,-.84,-1.0),(-.50,-.84,-.90)):
    print("z_ar %.2f galet %.2f arbre %s"%(a[0],a[1],a[2] if len(a)>2 else "K")); 
    for l in jeux(*a): print("   ",l)
