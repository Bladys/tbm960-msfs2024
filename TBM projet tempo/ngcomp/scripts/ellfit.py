# fits isometric ellipses (axis at 30 deg up-right, ratio 1/sqrt3) on dark lines of a PGM drawing
import sys, math
f = open(sys.argv[1], 'rb').read()
p = f.split(b'\n', 3)
w, h = map(int, p[1].split())
d = p[3]
def dark(x, y):
    xi, yi = int(round(x)), int(round(y))
    if 0 <= xi < w and 0 <= yi < h:
        return 255 - d[yi*w+xi]
    return 0
def soft(x, y):
    m = 0
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            v = dark(x+dx, y+dy)
            if dx or dy: v = v*0.5
            if v > m: m = v
    return m
ax = math.radians(30.0)
u = (math.cos(ax), -math.sin(ax)); v = (math.sin(ax), math.cos(ax))
def score(cx, cy, a, n=360):
    b = a/math.sqrt(3); s = 0; c = 0
    for i in range(n):
        t = 2*math.pi*i/n
        x = cx + a*math.cos(t)*v[0] + b*math.sin(t)*u[0]
        y = cy + a*math.cos(t)*v[1] + b*math.sin(t)*u[1]
        k = soft(x, y); s += k; c += k > 90
    return s/n/255, c/n
def fit(cx, cy, a, r=8, ra=8):
    best = None
    step = 2.0
    while step >= 0.5:
        rng = [i*step for i in range(-int(r/step), int(r/step)+1)]
        rga = [i*step for i in range(-int(ra/step), int(ra/step)+1)]
        cand = []
        for dx in rng:
            for dy in rng:
                for da in rga:
                    s = score(cx+dx, cy+dy, a+da, 180)
                    cand.append((s[0], cx+dx, cy+dy, a+da))
        cand.sort(reverse=True)
        _, cx, cy, a = cand[0]
        r = ra = step*1.5; step /= 2
    return cx, cy, a, score(cx, cy, a, 720)
z = 2000/1100.0
def conv(x, y, a): return 560+x/z, 560+y/z, a/z
items = [
 ('inner half: flange face outer edge', 433, 1100, 451),
 ('inner half: recess mouth', 438, 1096, 314),
 ('inner half: hub boss outer', 463, 1082, 184),
 ('inner half: seal/snap ring bore', 464, 1081, 165),
 ('inner half: barrel end (parting face)', 644, 978, 313),
 ('O-ring outer', 862, 855, 310),
 ('outer half: register at parting face', 1088, 722, 313),
 ('outer half: flange outer edge', 1309, 597, 454),
 ('bearing cup OD front', 1746, 343, 161),
 ('bearing cone bore front', 1743, 344, 88),
]
for n, x, y, a in items:
    c = conv(x, y, a)
    r = fit(*c)
    print('%-40s cx %.1f cy %.1f a %.1f D %.1f  score %.2f cover %.2f' % (n, r[0], r[1], r[2], 2*r[2], r[3][0], r[3][1]))
