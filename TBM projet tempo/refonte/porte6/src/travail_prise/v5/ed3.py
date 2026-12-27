f="src/pieces6_prise.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("CHARGE = (","RAIDE = .4                                                                            # < 1 : les traits de la coupe s'effacent plus lentement le long de x\nCHARGE = (")
r("A.append((X.T @ X, Y.T @ Y, (1, 3, 3, 1)[i]))","A.append((X.T @ X, Y.T @ Y, (1, 3, 3, 1)[i] * RAIDE ** (2 * (3 - i))))")
open(f,"w",encoding="utf-8",newline="\n").write(s)
