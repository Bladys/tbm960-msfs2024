"""ho et dh : ligne du joint, crete actuelle, crete proposee (t980), fente du pene arriere, projetees dans les photos agrandies"""
from pts25 import *
import commun as Cm
from PIL import Image, ImageDraw
A, B, _ = F.AXES["PORTE_PILOTE"]; S_ = np.linspace(40, 76, 145)
def ligne(s, e, d): q, w, _ = Q.au(s); return K.point(q + np.asarray(e)[:, None] * w, np.asarray(d))
fs = np.array(sorted(Q.FACE_S)); cr = ligne(S_, np.interp(S_, fs[:, 0], fs[:, 1]), np.interp(S_, fs[:, 0], fs[:, 2]))
NV = np.array([(46, -2.05, -3.4), (50, -2.05, -3.4), (55, -1.7, -3.42), (56.6, -1.2, -3.42), (58.3, -.8, -3.45), (59.3, -.35, -3.5), (60.0, .1, -3.5), (60.6, .5, -3.55), (61.1, .9, -3.6), (61.6, 1.2, -3.62), (62.2, 1.35, -3.65), (64.5, 1.4, -3.72), (71, .57, -3.8)]); s2 = np.linspace(46, 71, 101); nv = ligne(s2, np.interp(s2, NV[:, 0], NV[:, 1]), np.interp(s2, NV[:, 0], NV[:, 2]))
bl = ligne(S_, np.full(len(S_), -.66), np.full(len(S_), -.62)); ex = ligne(S_, np.zeros(len(S_)), np.zeros(len(S_))); Mr = Q.rep_pene("PP_PENE_AR"); fe = np.array([(Mr @ [x, y, .05, 1])[:3] for x, y in ((-1.21, -.52), (1.21, -.52), (1.21, .52), (-1.21, .52), (-1.21, -.52))])
o = []
for z, ang, bx in (("ho", -117.25, None), ("dh", -119.75, None)):
    ph, f, u0, x0, v0, y0, k = Cm.ZOOM[z]; im = Image.open(f).convert("RGB"); M = F.matrice(A, B, ang); P = [Cm.projz(z, F.applique(M, p)) for p in (ex, bl, cr, nv, fe)]; a = np.concatenate(P); lo, hi = a.min(0) - 60, a.max(0) + 60; lo = np.maximum(lo, 0).astype(int); hi = np.minimum(hi, im.size).astype(int); print(z, im.size, lo, hi); im2 = im.copy(); D = ImageDraw.Draw(im2)
    for p, c in zip(P, ("red", "yellow", "lime", "cyan", "magenta")): D.line([tuple(v) for v in p], fill=c, width=1)
    for q in (im, im2): c = q.crop((*lo, *hi)); g = 900 / c.height; o.append(c.resize((int(c.width * g), 900), 3))
W_ = sum(q.width for q in o) + 18; im = Image.new("RGB", (W_, 900)); x = 0
for q in o: im.paste(q, (x, 0)); x += q.width + 6
im.save(Q.F.__file__[:0] + "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/vues/zz1.jpg", quality=92); print(im.size)
