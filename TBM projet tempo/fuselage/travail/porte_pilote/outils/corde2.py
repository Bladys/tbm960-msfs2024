from pts25 import *
p = Q.bords_embrasure()["p"]; print("bords_embrasure triangles", sum(len(f) - 2 for f in p.f) if hasattr(p, "f") else p)
