from camh3 import *
import numpy as np
def lev(o, rep=3.5, L=5.35, r=.545):
    c, s = np.cos(np.radians(rep)), np.sin(np.radians(rep)); X = np.array([0, s, c]); Y = np.array([0, c, -s]); Z = np.array([-1.0, 0, 0]); o = np.array(o, float); f = lambda x, y, z: o + x * X + y * Y + z * Z
    return np.array([f(0, r, .04), f(L, r, .04), f(L + r, 0, .04), f(L, 0, .46), f(L, -r, .04), f(0, -r, .04), f(-r, 0, .04), f(0, 0, .46)])
N = ["filet ar", "filet av", "bout av", "dessus av", "bas av", "bas ar", "bout ar", "dessus ar"]
for o in ((22.87, 5.97, -132.40), (23.07, 5.95, -132.70), (22.97, 5.95, -132.90)):
    q = ph3(lev(o)); print(o, " ".join("%s (%.0f,%.0f)" % (n, *p) for n, p in zip(N, q)))
print("photo : filet ar (488,891)  filet av (798,674)  bout av (836,694)  bas ar (488,981)  bout ar (422,946)")
