import io, contextlib, numpy as np, importlib.util
def load(n):
    s=importlib.util.spec_from_file_location(n,n+".py"); b=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
    return b
for n,s in (("ba_nx",-1),("ba_hf",1),("ba_pg",1),("ba_nr",1)):
    b=load(n); print(n,b.W,b.H)
    for t,p in (("upper slot top",(10.418,.062,3.552)),("upper slot mid",(10.386,.062,3.50)),("upper slot low",(10.355,.062,3.455)),("mid slot",(10.105,.084,3.045)),("VOR root rear",(10.229,.045,3.568)),("notch",(10.819,.037,4.113))):
        print("   %-16s"%t,np.round(b.proj(b.cam,[p[0],s*p[1],p[2]])[0],1))
