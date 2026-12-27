import inspect
for n in ("Y_SOMMET","ba_derive","x_derive","A_SAUMON","Y_JS"):
    f=getattr(E,n); 
    try: print(n, inspect.getsource(f)[:900])
    except Exception as e: print(n, "pas de source", type(f), e)
for y in (95.64, 97, 99, 100, 101, 102, 102.45, 102.8, 103.1, 103.3):
    a=float(E.ba_derive(y)); print("y %.2f ba %.3f Y_SOMMET(ba) %.3f  x_derive a 0/.02/.05/.1/.2/.5 derriere"%(y,a,float(E.Y_SOMMET(a))), np.round([float(E.x_derive(y,a-d)) for d in (0,.02,.05,.1,.2,.5)],3))
