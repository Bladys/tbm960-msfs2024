# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_mecavolet.py", [
    ('    return X + Y * min(reste, .6), Y\n', '''    a = np.cross(Y, (0.0, 1.0, 0.0) if abs(Y[1]) < .8 else (1.0, 0, 0)); a /= np.linalg.norm(a); b = np.cross(Y, a); lev = 0.0      # la coque est bombee : la coupelle (cone de r 8,2 z 0,10 a r 4,4 z 0,95) monte juste assez pour ne pas y rentrer
    for q in (4.4, 5.6, 6.8, 8.0):
        for i in range(16):
            u, v = q * math.cos(i * math.pi / 8), q * math.sin(i * math.pi / 8); h = T_.ray_cast(Vector((X + a * u + b * v + 8 * Y) * K), Vector(-Y), 16 * K)
            if h[0] is not None: lev = max(lev, 8 - h[3] / K - (.10 + (8.2 - q) * .85 / 3.8) + .06)
    return X + Y * min(lev, 1.2), Y
'''),
    ('c = np.linalg.lstsq(L[:, :3], L[:, 3], rcond=None)[0]; reste = float((L[:, 3] - L[:, :3] @ c).max()); X =', 'c = np.linalg.lstsq(L[:, :3], L[:, 3], rcond=None)[0]; X ='),
])
