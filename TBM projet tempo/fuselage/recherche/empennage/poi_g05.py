import io, contextlib, numpy as np, importlib.util
def load(n):
    s=importlib.util.spec_from_file_location(n,n+".py"); b=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
    return b
C=load("ba_g05"); A=load("ba_g11"); B=load("ba_g42")
def tri(L):
    M=np.zeros((3,3)); w=np.zeros(3); R=[]
    for c,u in L:
        P,d=c.ray(u); d=d/np.linalg.norm(d); N=np.eye(3)-np.outer(d,d); M+=N; w+=N@P; R.append((P,d))
    X=np.linalg.solve(M,w); return X,1000*max(np.linalg.norm(np.cross(X-P,d)) for P,d in R)
print("predictions: mid slot",np.round(C.proj(C.cam,[10.105,-.084,3.045])[0],1),"tab hinge top",np.round(C.proj(C.cam,[10.535,-.034,3.116])[0],1),"tab TE top",np.round(C.proj(C.cam,[10.703,0,3.12])[0],1),"rudder TE top",np.round(C.proj(C.cam,[11.157,0,4.352])[0],1))
print("rudder gap line and the slots, plane |y| .05 to .09")
for n,u in (("gap top",(1349,174)),("gap at 1340",(1340.5,190)),("gap at 1330",(1330.5,214)),("upper slot top",(1312,255.5)),("upper slot bottom",(1301,271)),("upper slot middle",(1305.5,264)),("gap 1290",(1290,303)),("gap 1280",(1280,325))):
    for y in (.05,.075): q=C.aty(u,-y); print("   %-18s |y| %.3f arm %.3f z %.3f"%(n,y,q[0],q[2]))
print("rear strip screws on the left, triangulated with p.11 and p.42 where possible")
p42={"5.854":(B.proj(B.cam,[5.864,-.676,1.281])[0]),"5.998":(B.proj(B.cam,[6.009,-.676,1.275])[0]),"pair a":(803,706),"pair b":(807,706),"6.21":(820,710),"6.35":(833,713),"6.47":(847,716),"6.60":(861,719),"6.73":(875,727),"last":(883,723.5),"mid a":(801,721),"mid b":(810.5,721),"single":(837,725),"low":(804,732)}
p11={"5.854":(850.4,565.7),"5.998":(864.1,566.1),"pair a":(870.3,566.8),"pair b":(872.8,566.8),"6.21":(883.9,568.9),"6.35":(895.2,569.9),"6.47":(905.1,570.9),"6.60":(914.8,571.3),"mid a":(870.7,581.5),"mid b":(878.1,581),"single":(898,581)}
p05={"5.854":(861,607.5),"5.998":(871.9,607.9),"pair a":(878.4,607.4),"pair b":(878.4,607.4),"6.21":(888.5,609),"6.35":(899,609.5),"6.47":(909.3,609.7),"6.60":(920.6,610.3),"6.73":(930.2,616.8),"mid a":(874,621),"mid b":(880,620),"single":(901,619.7),"low":(874,633.5)}
for k in p05:
    q=C.aty(p05[k],-.66); s="   %-8s p.5 alone at |y| .66: %.3f/%.3f"%(k,q[0],q[2])
    L=[(C,p05[k])]
    if k in p42: L.append((B,p42[k]))
    if k in p11: L.append((A,p11[k]))
    if len(L)>1:
        X,e=tri(L); s+="   %d photos: arm %.3f y %.3f z %.3f miss %.0f mm"%(len(L),*X,e)
    if k in p42 and k in p11:
        X,e=tri([(A,p11[k]),(B,p42[k])]); s+="   p11xp42: %.3f %.3f %.3f (%.0f)"%(*X,e)
    print(s)
print("outline of the rear end, p.5 for several |y|")
for n,u in (("tip end",(950,609)),("tip low",(942,614)),("under 930",(930,620)),("under 911",(911,630)),("under 880",(880,638)),("TE corner",(863,641)),("upper edge 935",(935,606)),("upper edge 921",(921,604)),("upper edge 900",(900,602))):
    print("   %-16s "%n+"  ".join("|y| %.2f: %.3f/%.3f"%(y,*C.aty(u,-y)[[0,2]]) for y in (.50,.55,.60,.65,.70,.75,.79)))
