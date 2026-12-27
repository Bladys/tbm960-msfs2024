import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
for n, px in (("teton", (148.3, 765)), ("vis", (200.8, 905)), ("vis2", (201, 905))): dit(n, "980", px)
for s, d in ((39.45, -1.32), (39.9, -.86), (34.2, -1.0), (34.9, -.6)):
    for e in (-.80, -1.0): print(s, d, e, p980(K.point(au([s])[0] + e * au([s])[1], d)).round(1))
