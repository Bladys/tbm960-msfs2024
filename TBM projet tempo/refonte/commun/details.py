# -*- coding: utf-8 -*-
"""Textures de detail raccordables sur leurs quatre bords, pour ASOBO_material_detail_map : le grain fin que la planche 4K d'une piece ne peut pas porter.
    python details.py [noms separes par des virgules]          -> commun/details/TBM960_DETAIL_<NOM>_NORM.png (normale DirectX) et commun/details/details.json (cote en mm d'un carreau)
Le simulateur repete le carreau UVScale fois sur la planche : UVScale = (4096 / finesse de la planche en px/mm) / cote du carreau en mm.
Hauteurs en mm, periodiques par construction : bruits filtres par transformee de Fourier, cellules cherchees sur un tore."""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(ICI, "details"); os.makedirs(D, exist_ok=True)


class Carreau:
    def __init__(self, cote, n, graine):
        """cote en mm, n pixels ; bruits et cellules se donnent en mm."""
        self.L, self.n, self.g = float(cote), n, graine; f = np.fft.fftfreq(n) * n / cote; self.fy, self.fx = f[:, None].astype(np.float32), np.fft.rfftfreq(n)[None, :].astype(np.float32) * n / cote; a = (np.arange(n) + .5) * cote / n; self.X, self.Y = np.meshgrid(a, a)

    def bruit(self, longueur, largeur=.45, etire=(1, 1), k=0):
        """bruit d'ecart type 1, longueurs d'onde groupees autour de `longueur` mm ; etire=(3, 1) : motifs trois fois plus longs en travers de l'image."""
        r = np.random.default_rng(self.g * 1000 + k); W = np.fft.rfft2(r.standard_normal((self.n, self.n)).astype(np.float32)); q = np.hypot(self.fx * etire[0], self.fy * etire[1]) * longueur; W *= np.exp(-(np.log(np.maximum(q, 1e-3)) / largeur) ** 2); x = np.fft.irfft2(W, (self.n, self.n)).astype(np.float32); x -= x.mean(); return x / x.std()

    def cellules(self, taille, deforme=0.0, jeu=.85, k=0, aplati=1.0):
        """(distance au centre le plus proche, distance a la frontiere de la cellule, numero de cellule), en mm."""
        r = np.random.default_rng(self.g * 1000 + 500 + k); m = max(3, int(round(self.L / taille))); my = max(3, int(round(self.L / taille / aplati))); p = self.L / m; py = self.L / my; i, j = np.meshgrid(np.arange(m), np.arange(my)); C = np.stack([(i.ravel() + .5 + .5 * (j.ravel() % 2) + jeu * (r.random(m * my) - .5)) * p, (j.ravel() + .5 + jeu * (r.random(m * my) - .5)) * py], 1) % self.L
        x, y = self.X, self.Y
        if deforme: x = x + deforme * self.bruit(taille * 3.2, k=k + 70); y = y + deforme * self.bruit(taille * 3.2, k=k + 71)
        P = np.stack([x.ravel() % self.L, y.ravel() % self.L], 1); P[P >= self.L] -= self.L; d, q = cKDTree(C, boxsize=self.L).query(P, 2, workers=-1); s = (self.n, self.n); return d[:, 0].reshape(s).astype(np.float32), ((d[:, 1] - d[:, 0]) / 2).reshape(s).astype(np.float32), q[:, 0].reshape(s)

    def normale(self, h):
        p = self.L / self.n; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * p); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * p); l = 1 / np.sqrt(gx * gx + gy * gy + 1); return np.stack([-gx * l, -gy * l, l], -1)      # DirectX : le vert descend avec l'image


def s_(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def cuir():
    """cuir d'aviation : sillons LARGES (0,5 a 0,7 mm, un tous les 1,5 a 2 mm). Avec des sillons de 0,3 mm, la reduction que fait le jeu a 0,9 m effacait 60 % de la pente (examen des sieges, src/controle_commun.py). Pente efficace 13 degres, creux 0,3 mm. Rien de grand ni de rare : une tache se repeterait a chaque carreau."""
    c = Carreau(128.0, 2048, 11); px = c.L / c.n; f = np.fft.fftfreq(c.n, px); fx, fy = np.meshgrid(f, f); rng = np.random.default_rng(964)
    def br(ech, sx=1.0, sy=1.0, ang=0.0, larg=.45): q, s = np.cos(ang), np.sin(ang); u, v = (fx * q + fy * s) * sx, (-fx * s + fy * q) * sy; r = np.hypot(u, v); z = np.fft.ifft2(np.fft.fft2(rng.standard_normal((c.n, c.n))) * np.exp(-((r - 1 / ech) / (larg / ech)) ** 2)).real; return (z / z.std()).astype(np.float32)
    def ride(ech, sx, ang, w): z = br(ech, sx, 1.0, np.radians(ang), .3); g = np.hypot(np.roll(z, -1, 0) - np.roll(z, 1, 0), np.roll(z, -1, 1) - np.roll(z, 1, 1)) / (2 * px); return np.exp(-(z / np.maximum(g, .9 / ech) / w) ** 2)
    d, b, i = c.cellules(1.75, .35); e = np.clip(2 * b / .62, 0, 1); cel = (1 - e * e * (3 - 2 * e)) * (.55 + .45 * np.random.default_rng(5).random(int(i.max()) + 1)[i]); S = np.maximum(np.maximum(.95 * ride(3.7, .50, 65, .30), .85 * ride(3.1, .60, 95, .27)), .90 * cel); from scipy import ndimage as nd; S = nd.gaussian_filter(S, 2.0, mode="wrap").astype(np.float32)
    c.creux = S; return c, (-.24 * S + .012 * br(1.7) + .004 * br(.6)).astype(np.float32)


def cuir_perfore():
    """le meme cuir, perce : trous de 1,0 mm, pas de 5 x 8,53 mm en quinconce, bords rentres."""
    c, h = cuir(); h = .45 * h; c.creux = .45 * c.creux; nx, ny = 26, 15; px, py = c.L / nx, c.L / ny; best = np.full(h.shape, 9.0, np.float32)
    for o in (0.0, .5):
        x = (c.X / px - o + .5) % 1 - .5; y = (c.Y / py - o + .5) % 1 - .5; best = np.minimum(best, np.hypot(x * px, y * py))
    bord = s_(best, .42, .85); trou = s_(best, .36, .54); h = h * bord - .10 * (1 - s_(best, .5, 1.25)); h = h - .42 * (1 - trou); f = 1 - s_(best, .40, .62); c.creux = c.creux * bord; c.trou = f.astype(np.float32); return c, h


def garniture():
    """panneau garni : enduit souple, grains reguliers de 1,6 mm. Agrandi le 25/12 a 6 h : a 0,78 mm (periode 0,41 mm) le grain etait plus fin qu'un pixel depuis un siege (0,39 mm a 60 cm), donc invisible."""
    c = Carreau(64.0, 1024, 21); d, b, i = c.cellules(1.6, .24); r = np.random.default_rng(6); from scipy import ndimage as nd; h = .062 * (1 - np.exp(-(b / .30) ** 1.4)) + .010 * nd.gaussian_filter(r.random(int(i.max()) + 1)[i] - .5, 3.0, mode="wrap") + .006 * c.bruit(6, k=1) + .0025 * c.bruit(1.1, k=2); return c, nd.gaussian_filter(h, 1.2, mode="wrap").astype(np.float32)


def moquette():
    """velours coupe ras : touffes de 2,4 mm, fibres tordues, zones couchees (agrandi le 25/12 a 6 h, meme raison que la garniture)."""
    c = Carreau(96.0, 1024, 31); d, b, i = c.cellules(2.4, .34, .95); r = np.random.default_rng(7); q = r.random(int(i.max()) + 1); from scipy import ndimage as nd; h = nd.gaussian_filter(.46 * (1 - np.exp(-(b / .42) ** 1.3)) * (.65 + .35 * q[i]) + .11 * c.bruit(1.25, .45, k=1) + .06 * c.bruit(14, k=2), 1.3, mode="wrap").astype(np.float32); c.creux = 1.6 * (np.clip(1 - h / h.max(), 0, 1) ** 2).astype(np.float32); return c, h


def ciel():
    """pavillon en suedine : fibres courtes couchees, presque lisse, motifs de 1 a 2,5 mm (agrandi le 25/12 a 6 h, meme raison que la garniture)."""
    c = Carreau(64.0, 1024, 41); h = .0105 * c.bruit(1.15, .40, k=1) + .014 * c.bruit(2.4, .45, (1.6, .8), k=2) + .010 * c.bruit(9, k=3); return c, h


def peinture():
    """peinture a liquide, tole interieure : tres legere peau d'orange de 1,2 mm."""
    c = Carreau(64.0, 1024, 51); h = .0022 * c.bruit(1.3, .4, k=1) + .0012 * c.bruit(.6, .5, k=2); return c, h


def composite():
    """tissu serge de 2 mm sous un vernis fin."""
    c = Carreau(64.0, 1024, 61); p = 2.0; u, v = c.X / p, c.Y / p; k = (np.floor(u) + np.floor(v)) % 4; dessus = k < 2; fu, fv = u % 1 - .5, v % 1 - .5; h = np.where(dessus, .020 * (1 - (2 * fv) ** 4), .020 * (1 - (2 * fu) ** 4) - .004) + .0015 * c.bruit(.4, k=1); return c, h.astype(np.float32)


TOUT = dict(CUIR=cuir, CUIR_PERFORE=cuir_perfore, GARNITURE=garniture, MOQUETTE=moquette, CIEL=ciel, PEINTURE=peinture, COMPOSITE=composite)


def apercu(c, N, base, rug, larg=60.0, px=9.0):
    """petit rendu a la main : lumiere rasante a gauche, sur un carre de `larg` mm."""
    k = int(larg * c.n / c.L); n = N[:k, :k]; l = np.array([-.62, -.30, .72]); l /= np.linalg.norm(l); v = np.array([0, 0, 1.0]); m = (l + v) / np.linalg.norm(l + v); d = np.clip(n @ l, 0, 1); s = np.clip(n @ m, 0, 1) ** (2 / rug ** 2) * .30; im = np.array(base) * (d * 1.5 + .22)[..., None] + s[..., None]; im = np.where(im < .0031, im * 12.92, 1.055 * np.maximum(im, 1e-6) ** (1 / 2.4) - .055); return Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).resize((int(larg * px),) * 2, Image.LANCZOS)


if __name__ == "__main__":
    f = os.path.join(D, "details.json"); J = json.load(open(f)) if os.path.exists(f) else {}; vus = []
    for nom in (sys.argv[1].split(",") if len(sys.argv) > 1 else TOUT):
        c, h = TOUT[nom](); N = c.normale(h); Image.fromarray(np.round((N * .5 + .5) * 255).astype(np.uint8)).save(os.path.join(D, "TBM960_DETAIL_%s_NORM.png" % nom)); J[nom] = dict(cote_mm=c.L, pixels=c.n); q = getattr(c, "creux", None)
        if q is not None: q = q - q.mean(); t = getattr(c, "trou", None); t = np.zeros_like(q) if t is None else t; Image.fromarray(np.stack([np.clip(128 - 24 * q - 120 * t, 0, 255), np.clip(128 + 18 * q + 60 * t, 0, 255), np.full_like(q, 128)], -1).round().astype(np.uint8)).save(os.path.join(D, "TBM960_DETAIL_%s_COMP.png" % nom)); J[nom]["comp"] = 1
        if getattr(c, "trou", None) is not None: Image.fromarray(np.repeat(np.clip(128 - 122 * c.trou, 0, 255)[..., None], 3, -1).round().astype(np.uint8)).save(os.path.join(D, "TBM960_DETAIL_%s_ALBD.png" % nom))      # trous sombres : 128 = couleur de la piece inchangee
             # ombre et rugosite : 128 = neutre
        p = np.degrees(np.arccos(np.clip(N[..., 2], 0, 1))); bord = max(float(np.abs(h[0] - h[-1]).mean()), float(np.abs(h[:, 0] - h[:, -1]).mean())) / max(float(np.abs(np.diff(h, axis=0)).mean()), 1e-9)
        print("%-14s carreau %.0f mm, %d px, relief %.3f mm, pente moyenne %.1f degres, 99 %% %.1f, raccord %.2f (1 = invisible)" % (nom, c.L, c.n, float(np.percentile(h, 99.5) - np.percentile(h, .5)), p.mean(), np.percentile(p, 99), bord), flush=True)
        vus.append((nom, apercu(c, N, dict(CUIR=(.030, .033, .038), CUIR_PERFORE=(.030, .033, .038), GARNITURE=(.42, .38, .32), MOQUETTE=(.10, .09, .08), CIEL=(.55, .52, .46), PEINTURE=(.40, .43, .42), COMPOSITE=(.03, .03, .03))[nom], dict(CUIR=.42, CUIR_PERFORE=.42, GARNITURE=.55, MOQUETTE=.9, CIEL=.9, PEINTURE=.35, COMPOSITE=.25)[nom])))
    json.dump(J, open(f, "w"), indent=1); L = Image.new("RGB", (sum(v.width for _, v in vus) + 12 * (len(vus) - 1), max(v.height for _, v in vus)), "white"); x = 0
    for _, v in vus: L.paste(v, (x, 0)); x += v.width + 12
    L.save(os.path.join(ICI, "images", "details.png"))
