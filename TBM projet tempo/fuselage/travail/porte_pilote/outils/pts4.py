import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
C_ = [(341, 880), (360, 867), (380, 848), (400, 829), (420, 812), (440, 800), (460, 782), (480, 768), (490, 762), (505, 759), (520, 761), (535, 768), (545, 772), (560, 774), (575, 773), (590, 765), (605, 755), (616, 745)]
for px in C_:
    v = pique("980", px); print(px, v if v is None or not isinstance(v, tuple) else [np.round(q, 2).tolist() if not isinstance(q, str) else q for q in v])
