import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/tuyaux/essais")
from atelier import *
t = time.time(); import pieces_alentour as PA; print("import %.1f" % (time.time() - t)); t = time.time()
L = [PA.tubes_prelevement(), PA.colliers_prelevement(), PA.vannes_prelevement(), PA.ferrures_vertes()]; print([compte(p) for p in L], "%.1f s" % (time.time() - t)); t = time.time()
print(sur_photo(L, "906", REF + "s906.jpg", (150, 0, 1900, 1548), .5), "%.1f s" % (time.time() - t)); print(sur_photo(L, "874", REF + "s874.jpg", (100, 100, 1750, 1376), .5))
