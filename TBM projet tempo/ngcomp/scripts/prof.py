import sys
f = open(sys.argv[1], 'rb').read()
p = f.split(b'\n', 3)
w, h = map(int, p[1].split())
d = p[3]
y0, y1, ys, x0, x1, xs = map(int, sys.argv[2:8])
print('y\\x ' + ' '.join('%3d' % (x % 1000) for x in range(x0, x1, xs)))
for y in range(y0, y1, ys):
    print('%4d ' % y + ' '.join('%3d' % d[y*w+x] for x in range(x0, x1, xs)))
