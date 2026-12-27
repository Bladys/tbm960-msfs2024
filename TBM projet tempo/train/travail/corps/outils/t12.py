from trace import *
L = []
for k in ("28kemb", "7b222a", "3l95vt"):
    V = Vue(k, 1); p, q = V.px([(.9, 21.0, 3.4), (.9, 22.0, 3.4)]); s = np.linalg.norm(p - q); print(k, "px/in", s, V.im.size if hasattr(V, "im") else "")
