f="src/pieces6_prise.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("CHARGE = (","TENSION = 14.0                                                                        # mm : la pente du bout s'installe sur cette longueur, puis reste presque constante (petit = plus droit)\nCHARGE = (")
r("    li = lib.ravel(); H = sum(","    A.append((d(nx, 1).T @ d(nx, 1) / hx ** 2, np.eye(ns), TENSION ** -4.0)); li = lib.ravel(); H = sum(")
open(f,"w",encoding="utf-8",newline="\n").write(s)
