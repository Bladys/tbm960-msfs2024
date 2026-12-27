# -*- coding: utf-8 -*-
"""lumiere_mobiles.py : lumiere d'ensemble (socle/ensemble.py) d'une zone dont des pieces bougent, cuite en deux fois :
  A  pieces fixes, leviers et trappe absents : leur ombre au repos ne reste plus imprimee sur le soufflet, le dessus de console et les fentes ;
  B  tout present, pour les pieces mobiles elles-memes.
Puis A et B sont reunis dans la meme image selon la piece a qui appartient chaque pixel, et un pixel couvert mais sans lumiere vaut SOL au lieu de 0 : ensemble.facteur prenait ces zeros pour du vide et recopiait le voisin, d'ou le bord dechiquete.
socle/ensemble.py n'est pas modifie : il lit ensuite ce resultat comme d'habitude.

Blender (carte graphique, donc simulateur ferme) :  ... --python lumiere_mobiles.py -- zones=console,planche_centre [taille=2048] [ech=32]
Essai sans cuisson (fausse lumiere, rien n'est ecrit dans le socle) : ajouter essai=1"""
import json, os, sys, time
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0] = [T + "cockpit_d/socle"]
import numpy as np
SOL = 2e-4                                             # plus petit que toute lumiere utile, exact en float16
MOBILES = dict(console=("CON_001", "CON_002", "CON_003", "CON_004", "CON_005", "CON_009", "SOL_001", "SOL_002"))      # debuts de noms. Les molettes (CON_006, CON_007) et le selecteur (CON_010, disque de 39,9 mm de rayon) tournent sur place : leur contour ne change pas, leur ombre est juste, ils restent
RELEVE = {"DRO_012_FIXE": .10}                         # part de la lumiere de reference ajoutee au fond du casier (la carte de la zone l'assombrit deja une premiere fois) : son volume reste lisible


def masque(objs, n):
    """Pixels d'une image n x n couverts par la mise a plat des objets (ligne 0 en haut), sans les faces d'une matiere commune (gravures, vitres, ecrans), qui ont leur propre image."""
    import atelier; com = set(atelier.COMMUNES); M = np.zeros((n, n), bool)
    for o in objs:
        me = o.data; me.calc_loop_triangles(); k = len(me.loop_triangles)
        if not k or not me.uv_layers or o.name.endswith(("_GRAV", "_GRAVURES")) or "LUM" in o.name: continue
        l = np.zeros(k * 3, np.int32); me.loop_triangles.foreach_get("loops", l); u = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", u); mi = np.zeros(k, np.int32); me.loop_triangles.foreach_get("material_index", mi); g = np.array([not (m and m.name.split(".")[0] in com) for m in me.materials] or [True])[mi]; remplit(M, u.reshape(-1, 2)[l].reshape(-1, 3, 2)[g])
    return M


def remplit(M, U):
    n = M.shape[0]; X, Y = U[..., 0] * n - .5, (1 - U[..., 1]) * n - .5
    for x, y in zip(X, Y):
        a, b, c, d = int(max(0, np.floor(x.min()))), int(min(n - 1, np.ceil(x.max()))), int(max(0, np.floor(y.min()))), int(min(n - 1, np.ceil(y.max()))); q = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
        if b < a or d < c or abs(q) < 1e-9: continue
        gx, gy = np.meshgrid(np.arange(a, b + 1), np.arange(c, d + 1)); s = ((gx - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (gy - y[0])) / q; t = ((x[1] - x[0]) * (gy - y[0]) - (gx - x[0]) * (y[1] - y[0])) / q; M[c:d + 1, a:b + 1] |= (s >= -1e-4) & (t >= -1e-4) & (s + t <= 1 + 1e-4)


def reunit_cartes(A, B, mf, mm):
    """A : pieces fixes ; B : tout present ; mf, mm : pixels des pieces fixes et mobiles."""
    r = np.where(mm & ~mf, B, A); r = np.where((mf | mm) & (r <= SOL), SOL, r); return np.where(mf | mm | (r > 0), r, 0).astype(np.float32)


def fait(Z, zone, taille, ech, EN, cuit):
    f = os.path.join(EN.SORT, zone + ".npy"); j = f[:-4] + ".json"; mob = [o for o in Z[zone] if o.name.startswith(MOBILES.get(zone, ()))] if zone in MOBILES else []; fix = [o for o in Z[zone] if o not in mob]
    print("%s : %d pieces fixes, %d mobiles %s" % (zone, len(fix), len(mob), [o.name for o in mob]), flush=True)
    cuit(Z, [zone], taille, ech); B = np.load(f).astype(np.float32); J = json.load(open(j, encoding="utf-8"))
    if mob:
        cuit({**Z, zone: fix}, [zone], taille, ech); A = np.load(f).astype(np.float32)
    else: A = B
    mf, mm = masque(fix, taille), masque(mob, taille); r = reunit_cartes(A, B, mf, mm); ref = J["quantiles"][2] if zone in EN.REF else EN.reference()
    for n, k in RELEVE.items():
        L = [o for o in Z[zone] if o.name == n]
        if L: m = masque(L, taille); r[m] = r[m] * (1 - k) + ref * k; print("  %s : lumiere relevee de %.2f x reference" % (n, k))
    np.save(f + ".neuf.npy", r.astype(np.float16)); os.replace(f + ".neuf.npy", f); v = r[r > 1.5 * SOL]
    J.update(heure=time.strftime("%H:%M"), uv=EN.empreinte(Z[zone]), mediane=float(np.median(v)), quantiles=[float(x) for x in np.quantile(v, (.05, .25, .5, .75, .95))], deux_cuissons=bool(mob), pieces=EN.par_piece([o for o in Z[zone] if o.data.uv_layers], r)); open(j + ".neuf", "w", encoding="utf-8").write(json.dumps(J, ensure_ascii=False, indent=1)); os.replace(j + ".neuf", j)
    print("  %s ecrit : couvert %.1f %%, sans aucune lumiere %.2f %% (avant : %.2f %%), mobiles et fixes sur le meme pixel %d" % (zone, 100 * (mf | mm).mean(), 100 * ((r <= SOL) & (mf | mm)).mean(), 100 * ((B <= 0) & (mf | mm)).mean(), int((mf & mm).sum())), flush=True); return A, B, r, mf, mm


if __name__ == "__main__":
    from atelier import *
    import assemble as AS, ensemble as EN, shutil
    a = sys.argv[sys.argv.index("--") + 1:]; opt = dict(x.split("=", 1) for x in a if "=" in x); zones = opt.get("zones", "console").split(","); taille, ech = int(opt.get("taille", 2048)), int(opt.get("ech", 32)); essai = "essai" in opt; vide(); t0 = time.time()
    if essai:                                          # rien d'ecrit dans le socle, seule la zone est chargee, aucune cuisson
        s = EN.SORT; EN.SORT = T + "refonte/retours_copie6/console/essai/ensemble"; os.makedirs(EN.SORT, exist_ok=True)
        for z in {*zones, *EN.REF}:
            for e in (".npy", ".json"): shutil.copy2(os.path.join(s, z + e), os.path.join(EN.SORT, z + e))
        def cuit(Z, zz, taille, ech):                  # la carte actuelle sert de lumiere ; pieces fixes seules : la meme, avec .05 la ou elle est nulle
            b = np.load(os.path.join(s, zz[0] + ".npy")).astype(np.float32); m = masque(Z[zz[0]], taille); n = len(Z[zz[0]]); b = np.where(m, np.where(b > 0, b, .05 if n < N0 else 0), 0); np.save(os.path.join(EN.SORT, zz[0] + ".npy"), b.astype(np.float16))
        Z, d = AS.reunit(zones)
        for z in zones: N0 = len(Z[z]); fait(Z, z, taille, ech, EN, cuit)
    else:
        for z in zones:                                # sauvegarde de la carte remplacee
            for e in (".npy", ".json"): shutil.copy2(os.path.join(EN.SORT, z + e), os.path.join(EN.SORT, "..", "ensemble_avant_" + z + e))
        Z, d = AS.reunit()
        for z in zones: fait(Z, z, taille, ech, EN, EN.cuit)
    print("lumiere d'ensemble en deux cuissons terminee en %.0f s" % (time.time() - t0), flush=True)
