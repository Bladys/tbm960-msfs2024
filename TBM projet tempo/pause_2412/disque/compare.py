import os,sys
def l(d):
    r={}
    for x,_,F in os.walk(d):
        for f in F: p=os.path.join(x,f); r[os.path.relpath(p,d)]=os.path.getsize(p)
    return r
a,b=l(sys.argv[1]),l(sys.argv[2]); print(len(a),len(b),"seulement cache",sorted(set(b)-set(a))[:8],"seulement garde",sorted(set(a)-set(b))[:8],"tailles",[(k,a[k],b[k]) for k in a if k in b and a[k]!=b[k]][:8])
