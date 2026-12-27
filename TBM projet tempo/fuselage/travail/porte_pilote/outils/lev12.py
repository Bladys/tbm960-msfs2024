import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from pts25 import *
import numpy as np
for n, P in (("INT", (22.87, 5.97, -132.40)), ("leve bout", (22.6, 11.8, -132.7)), ("repos bout", (22.6, 6.3, -126.5)), ("BOUTON", (23.5, 6.11, -124.83)), ("PULL", (23.6, 6.56+2.3, -128.12)), ("arc hold", (23.6, 7.5, -124.8))):
    P = np.array([P], float); print(n, "980", np.round(p980(P)[0], 1), "330", np.round(p330(P)[0], 1))
