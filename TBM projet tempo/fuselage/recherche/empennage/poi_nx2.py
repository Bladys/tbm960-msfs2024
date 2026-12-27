import numpy as np, importlib.util, io, contextlib
s=importlib.util.spec_from_file_location("p","poi_nx.py"); p=importlib.util.module_from_spec(s)
with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(p)
print("fin boot rear edge screws")
prev=None
for uv in ((2033,1699),(2111,1621),(2187,1547),(2262,1474),(2336,1402),(2409,1332),(2479,1263),(2565,1180),(2648,1099),(2729,1019),(2809,942),(2874,879),(2938,817)):
    q=p.fin(uv,1.0); print("  arm %.3f z %.3f  step %s"%(q[0],q[2],"" if prev is None else "%.3f"%np.hypot(q[0]-prev[0],q[2]-prev[2]))); prev=q
for n,uv,k in (("tube area rear lower corner",(1997,1652),.9),("tube area lower front",(1947,1603),.4),("tube/margin line mid",(2300,1356),.9),("rear edge near it",(2342,1405),1.),("tube/margin line top",(2900,808),.9),("tube top end front",(2895,795),.4)):
    q=p.fin(uv,k); print("  %-30s arm %.3f z %.3f"%(n,q[0],q[2]))
print("stab boot screws, 26, solve |y| on lower surface")
scr=[(2900,2245),(2940,2232),(2980,2220),(3022,2207),(3064,2195),(3108,2182),(3153,2168),(3199,2154),(3247,2140),(3300,2126),(3348,2111),(3402,2095),(3456,2079),(3514,2062),(3574,2044),(3635,2025),(3698,2006),(3766,1987),(3833,1966),(3905,1945),(3979,1923),(4056,1901),(4138,1876),(4222,1851),(4308,1827),(4397,1800)]
# constrain arm on the line of the drawing (boot rear edge minus 8 mm): 10.101+0.0361*(|y|-.344)
out=[]
for uv in scr:
    P,d=p.b.ray(uv)
    # plane: arm = a0 + k*|y|, y<0
    k=.0361; a0=10.101-k*.344
    n=np.array([1.0,k,0.0]); t=(a0-P@n)/(d@n); q=P+t*d; out.append(q)
out=np.array(out); print(np.round(out,3)); print("pitch",np.round(np.diff(-out[:,1]),3), "mean %.4f"%np.diff(-out[:,1]).mean())
