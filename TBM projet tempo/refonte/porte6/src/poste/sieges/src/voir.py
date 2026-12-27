# -*- coding: utf-8 -*-
"""voir.py : formes sans texture, vite. python voir.py nom vue [vue...] -> travail/ap_nom.jpg ; vue = nom de apercu.VUES ou "ox,oy,oz,cx,cy,cz,zoom" (S, mm)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import apercu as A, construire as K
K.finitions(); N = K.siege(); v = [x if x in A.VUES else ((lambda f: (tuple(f[:3]), tuple(f[3:6]), f[6]))([float(y) for y in x.split(",")])) for x in sys.argv[2:]]; A.planche(N, v, "ap_%s.jpg" % sys.argv[1], 900, 900); print(sum(K.tris(n) for n in N), {n.nom: K.tris(n) for n in N})
