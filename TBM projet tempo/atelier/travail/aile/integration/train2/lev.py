import ch, sys, numpy as np, phe
import cale as CL
f = sys.argv[1] if len(sys.argv) > 1 else "ens0"; CL.charge(ch.U + f + ".npz"); S = ch.U + "ref/"
CL.fais("e", dict(amorti=phe.AM), (368, 440, 432, 500), 16, S + "lev_e_%s.png" % f, mode="cote")
CL.fais("face", dict(amorti=.8), (380, 300, 640, 760), 3, S + "lev_face_%s.png" % f, ("PORTE", "PUITS", "AILE"), mode="tout")
CL.fais("avex", dict(amorti=.794), (60, 640, 420, 1100), 2.4, S + "lev_avex_%s.png" % f, ("PORTE", "PUITS", "AILE"), mode="tout")
