import io, contextlib, numpy as np, importlib.util
def load(n):
    s=importlib.util.spec_from_file_location(n,n+".py"); b=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
    return b
B=load("ba_g42")
# |y| of the crease on the right side as a function of the arm (section H), mirrored
A=np.array([(6.05,.735),(6.228,.661),(6.348,.659),(6.468,.630),(6.567,.619),(6.710,.580),(6.774,.569),(6.835,.537),(7.00,.51)])
print("lower dark line of the left rear strip, TBM 960 in flight (p.42)")
for u in ((790,742),(800,741.5),(810,740.3),(820,739),(830,737.5),(840,736),(850,734.5),(860,733),(870,731.5),(876,731)):
    y=.65
    for _ in range(30): q=B.aty(u,-y); y=np.interp(q[0],A[:,0],A[:,1])
    print("  ",u,"arm %.3f |y| %.3f z %.3f"%(q[0],y,q[2]))
print("screws of the door part (upper row etc.), |y| from the upper edge table")
E=np.array([(6.05,.676),(6.217,.672),(6.380,.676),(6.552,.669),(6.724,.633),(6.90,.60),(7.0,.52)])
for u in ((803,706),(807,706),(820,710),(833,713),(847,716),(861,719),(875,727),(883,723.5),(837,725),(801,721),(804,721),(810.5,721),(804,732),(802,738),(805,737)):
    y=.65
    for _ in range(30): q=B.aty(u,-y); y=np.interp(q[0],E[:,0],E[:,1])
    print("  ",u,"arm %.3f |y| %.3f z %.3f"%(q[0],y,q[2]))
