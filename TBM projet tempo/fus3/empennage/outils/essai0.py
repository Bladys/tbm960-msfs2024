import time; t = time.time()
from lois import *
L = E.pieces(); n = 0
for d in L: k = sum(len(f) - 2 for f in d["p"].f); n += k; print("%-28s %6d" % (d["nom"], k))
print(len(L), n, "%.1f s" % (time.time() - t))
