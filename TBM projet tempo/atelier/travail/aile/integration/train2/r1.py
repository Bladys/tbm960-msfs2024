import rast as R, ch, numpy as np
R.charge(ch.U + "ens0.npz"); c = R.camb()
for n, b, k in (("haut", (790, 130, 1010, 430), 5), ("mil", (790, 340, 1070, 600), 5), ("roue", (720, 540, 1010, 960), 3)):
    img, prof, ident, nor = R.image(c, dict(amorti=.64), b, k); np.savez_compressed(ch.U + "ref/r1_%s.npz" % n, prof=prof, ident=ident, b=b, k=k); im = R.png(img); bo = R.CL.bords(prof, ident, nor); a = np.asarray(im).copy(); a[bo] = (0, 60, 120); R.regle(R.Image.fromarray(a), b, k).save(ch.U + "ref/r1_%s.png" % n)
