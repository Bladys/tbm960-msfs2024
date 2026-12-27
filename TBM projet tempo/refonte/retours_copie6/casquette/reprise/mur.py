import sys,numpy as np; sys.argv=["x"]; import maille as M
for c,n in ((1,"G"),(-1,"D")):
    W=M.mur(c); print(n,len(W))
    for y in np.arange(12,20.01,.5):
        o=[]
        for a in np.arange(-120.5,-111.9,.5):
            # rayon +x depuis x=15
            t=M.__dict__.get('rayon') if False else None
            import forme as Fo
            t=Fo.rayon(W,np.array([17.,y,a]),np.array([1.,0,0])); o.append("  .  " if t is None else "%5.2f"%(17+t))
        print("%4.1f"%y," ".join(o))
    print("a   "," ".join("%5.1f"%a for a in np.arange(-120.5,-111.9,.5)))
