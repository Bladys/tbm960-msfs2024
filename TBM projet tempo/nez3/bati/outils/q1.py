from t1 import *
s = lambda q: tuple(round(float(z), 2) for z in (q[0], q[1], -3.85 - q[2]))
Q = PA._q2(); M = PA._q1(); L = lambda *p: PA._l(Q, *p); D = lambda *v: PA._d(Q, *v)
print('conn vanne carree', s(PA._l(M, .30, 2.78, 1.40)), s(PA._l(M, .30, 2.78, 2.20)), 'N1', PA.N1.round(2), 'D1', PA.D1.round(2))
print('connecteur act', s(L(.28, 5.84, -1.48)), 'dir', D(.27, 0, .96).round(2), 'haut', D(0, 1, 0).round(2))
for n, p in dict(b00=(-.88, 5.03, -7.17), b01=(-.88, 5.03, -1.47), b10=(1.91, 5.03, -7.17), b11=(1.91, 5.03, -1.47), h00=(-.88, 6.65, -7.17), h11=(1.91, 6.65, -1.47)).items(): print(n, s(L(*p)))
print('moteur', s(L(.36, 3.78, -7.92)), s(L(.36, 3.78, -3.5)), 'X vers moteur', D(1, 0, 0).round(2), 'Z', D(0, 0, 1).round(2))
print('caisson'); import re
