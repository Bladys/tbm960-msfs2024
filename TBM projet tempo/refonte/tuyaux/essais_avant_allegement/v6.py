"""python v6.py vues... : caisson et gaines sur les photos."""
from atelier import *
import neuf1, neuf2, neuf3, neuf4
C = {"b906": ("906", (980, 760, 1900, 1548), 1.25), "b877": ("877", (330, 860, 1330, 1549), 1.15), "b874": ("874", (720, 780, 1620, 1500), 1.25), "b854": ("854", (560, 820, 1500, 1500), 1.2)}
P = list(neuf4.caisson()) + list(neuf3.gaines_avant()[1:2]) + [neuf2.ferrures_vertes()]
for a in sys.argv[1:]:
    v, c, z = C[a]; print(a, sur_photo(P, v, REF + "g_%s.jpg" % a, c, z))
