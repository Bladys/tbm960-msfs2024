from q1 import *
C0 = L(.28, 5.84, -1.48); d = D(.27, 0, .96); h = D(0, 1, 0); m = np.cross(d, h)
for n in ('880', '892', '906', '865'):
    X = np.array([C0 + d * t for t in np.arange(0, 3.6, .5)]); u = pr(n, X)[:, :2]; ex = pr(n, np.array([C0, C0 + h, C0 + m]))[:, :2]
    print(n, 'axe tous les .5 in', u.round(0).tolist(), 'px/in haut', np.linalg.norm(ex[1] - ex[0]).round(1), 'lat', np.linalg.norm(ex[2] - ex[0]).round(1))
