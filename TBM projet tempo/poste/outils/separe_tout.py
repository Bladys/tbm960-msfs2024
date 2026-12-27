# -*- coding: utf-8 -*-
"""python separe_tout.py [niveaux]   ecrit le fuselage allege et garde les pieces retirees dans travail/pieces_L<q>.pkl"""
import os, pickle, sys
import separe as S
for q in ([int(x) for x in sys.argv[1:]] or range(5)):
    d, P, c = S.separe(q); d.ecrit(os.path.join(S.SF, "TBM960_FUSELAGE_LOD%d.gltf" % q)); pickle.dump((P, c), open(os.path.join(S.ICI, "..", "travail", "pieces_L%d.pkl" % q), "wb")); print(q, c, len(P), "noeuds", d.j["buffers"], flush=True)
