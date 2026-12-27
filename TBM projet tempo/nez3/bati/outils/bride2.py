from bride1 import *
print('-----')
def dmin(n, u):
    o, d = ray(n, u); a = d[0]**2 + d[1]**2; t = -(o[0]*d[0] + o[1]*d[1]) / a; q = o + t * d; return round(float(np.hypot(q[0], q[1])), 2), (q[:2]).round(2).tolist(), round(float(-3.85 - q[2]), 2)
for n, L in (('906', [(866.7,413.3),(868.3,400),(862.5,390),(848.3,390.8),(833.3,399.2),(858.3,398.3)]), ('872', [(761,462),(754,452),(740,451.6),(721,462.4),(749,465.6)]), ('865', [(601.4,340),(602.9,361.4)])):
    for u in L: print(n, u, dmin(n, u))
# plan tangent decale : intersection avec le plan n.q = h
nn = np.array([.5902, .8073, 0])
def plan(n, u, h):
    o, d = ray(n, u); q = o + d * ((h - o @ nn) / (d @ nn)); return round(float(-3.85 - q[2] - 42), 2), round(float(-.8073 * q[0] + .5902 * q[1]) - 1.9, 2)
for h in (12.3, 12.5, 12.7):
    print('plan', h, '906', [plan('906', u, h) for u in E2['906']['ext']], '\n   872', [plan('872', u, h) for u in E2['872']['ext']], '\n   865', [plan('865', u, h) for u in E['exterieur']])
    print('   int 906', [plan('906', u, h) for u in E2['906']['int']], '\n   872', [plan('872', u, h) for u in E2['872']['int']], '\n   riv', [plan('872', u, h) for u in E2['872']['riv']], [plan('906', u, h) for u in E2['906']['riv']])
