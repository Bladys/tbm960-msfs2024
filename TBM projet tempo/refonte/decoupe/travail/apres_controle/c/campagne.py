import sys, json, time, numpy as np
from raster import *
FIX = ('FUSELAGE_MESH','EMPENNAGE_MESH','PORTES_MESH','CABINE_MESH')
ret = np.load("retire.npy")
DOORS = ("PORTE_CABINE","PORTE_PILOTE","PORTE_COFFRE","ISSUE_SECOURS","TRAPPE_GPU","TRAPPE_OXYGENE")
def etat(f, g=.5):
    d = {k: f for k in DOORS}
    d.update(GOUVERNE_DIRECTION=g, GOUVERNE_PROFONDEUR=g, COMPENSATEUR_DIRECTION=g, COMPENSATEUR_PROFONDEUR=g); return d
ETATS = dict(ferme=etat(0), ouvert=etat(1), a10=etat(.1,0), a25=etat(.25,1), a40=etat(.4), a55=etat(.55,0), a70=etat(.7,1), a90=etat(.9))
def vec(r):
    v = r.normal(size=3); return v / np.linalg.norm(v)
def cameras(r, n):
    out = []
    for _ in range(int(n*.34)):   # cabine
        e = (r.uniform(-.42,.42), r.uniform(-.2,.75), r.uniform(-6.7,-2.5)); d = vec(r); d[1] *= .7; out.append(("cabine", e, d, 1.0))
    ouv = [((.55,.2,-5.5),"porte_cab"), ((.55,.2,-3.25),"porte_pil"), ((.6,-.05,-2.12),"soute"), ((-.5,.45,-4.6),"issue"), ((.5,-.5,-1.76),"gpu")]
    for i in range(int(n*.24)):   # embrasures et soute : oeil pres de l'ouverture
        c, lab = ouv[i % 5]; c = np.array(c); e = c + vec(r) * r.uniform(.05,.45); d = c + vec(r)*.35 - e; 
        if r.random() < .5: d = vec(r)
        out.append(("seuil_"+lab, e, d, 1.0))
    for i in range(int(n*.14)):   # dehors, devant chaque ouvrant
        c, lab = ouv[i % 5]; c = np.array(c); s = np.sign(c[0]); e = c + np.array((s*r.uniform(.4,2.2), r.uniform(-.7,1.3), r.uniform(-1.3,1.3))); e[1] = max(e[1], -1.5); out.append(("dehors_"+lab, e, c + vec(r)*.3 - e, .6))
    for _ in range(int(n*.14)):   # sous l'avion
        e = (r.uniform(-1.6,1.6), r.uniform(-1.6,-.9), r.uniform(-10.5,-1.5)); t = np.array((r.uniform(-.4,.4), r.uniform(-.6,0), e[2]+r.uniform(-1.2,1.2))); out.append(("dessous", e, t-np.array(e), .9))
    for _ in range(int(n*.14)):   # autour
        t = np.array((r.uniform(-.7,.7), r.uniform(-.6,1.3), r.uniform(-10,-1.7)))
        if r.random() < .25: t = np.array((r.uniform(-2.4,2.4), r.uniform(.1,2.6), r.uniform(-10.2,-8.5)))
        d = vec(r); d[1] = d[1]*.8 + .2; e = t + d*r.uniform(1.0,6.0); e[1] = max(e[1],-1.55); out.append(("autour", e, t-e, .45))
    return out
def dedans_objet(s, e, d, tan):
    """appareil enferme : trop de dos de faces en premier plan (rendu deux faces)"""
    two = s.two; s.two = np.ones(len(s.X), bool); z, ib = render(s, e, d, tan, 64, 64, mask=~s.blend); s.two = two
    t = ib[ib >= 0]
    if not len(t): return False
    back = np.einsum("ij,ij->i", s.N[t], s.X[t,0] - np.asarray(e)) >= 0
    return back.sum() > .02 * 64 * 64
def lance(nom, fr, n, graine, W=420, H=420):
    ref = Scene(refg(), fr); new = Scene(newg(), fr)
    rem = ret.copy()
    r = np.random.default_rng(graine); res = []; tot = {}; rej = 0; t0 = time.time()
    cams = cameras(r, n)
    for k, (lab, e, d, tan) in enumerate(cams):
        e = np.asarray(e, float)
        if dedans_objet(ref, e, d, tan): rej += 1; continue
        zr, ir = render(ref, e, d, tan, W, H, mask=rem)
        if not np.isfinite(zr).any(): res.append((lab, k, 0)); continue
        zn, _ = render(new, e, d, tan, W, H, mask=~new.blend)
        h = holes(zr, zn, .002); c = int(h.sum()); res.append((lab, k, c))
        if c:
            ids, cnt = np.unique(ir[h], return_counts=True)
            for i, v in zip(ids, cnt):
                if v > tot.get(int(i), (0,None))[0]: tot[int(i)] = (int(v), dict(etat=nom, lab=lab, eye=[float(x) for x in e], look=[float(x) for x in d], tan=tan))
        if k % 40 == 0: print(nom, k, "/", len(cams), "rejetes", rej, "vues trouees", sum(1 for x in res if x[2] > 4), "%.0f s" % (time.time()-t0), flush=True)
    json.dump(dict(res=res, tri=tot, rejetes=rej, n=len(cams)), open("camp_%s.json" % nom, "w"))
    big = sorted(res, key=lambda x: -x[2])[:5]
    print("FIN", nom, "vues", len(res), "rejetees", rej, "vues avec > 4 px :", sum(1 for x in res if x[2] > 4), "pires", big, "%.0f s" % (time.time()-t0), flush=True)
if __name__ == "__main__":
    for i, nom in enumerate(sys.argv[1:]):
        lance(nom, ETATS[nom], 230, 100 + list(ETATS).index(nom))
