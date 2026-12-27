# -*- coding: utf-8 -*-
"""Qui voit quoi, par lancer de rayons (rayons.exe, source rayons.cs a cote) : pixels recus par chaque triangle depuis des appareils photo places au hasard. numpy seul.

Reperes : metres, x a gauche, y en haut, z vers le nez (axes du glTF). Une face vue de dos est transparente, comme dans le jeu ; une vitre n'arrete pas la vue."""
import os, importlib.util, subprocess, tempfile
import numpy as np
import reduction as R

ICI = os.path.dirname(os.path.abspath(__file__))


_FILE = []                                                                        # module de la file d'attente, charge une seule fois


def _attente():
    """file d'attente commune aux travaux lourds du projet, si elle existe. Chargee par son chemin (src/fuselage a un module du meme nom) et une seule fois, avec SANS_FILE : a l'import, elle prendrait une place de plus."""
    if not _FILE:
        f = os.path.join(ICI, "..", "..", "..", "atelier", "commun", "file_attente.py"); m = None; avant = os.environ.get("SANS_FILE")
        if os.path.exists(f):
            os.environ["SANS_FILE"] = "1"
            try: s = importlib.util.spec_from_file_location("file_attente_atelier", f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
            except Exception: m = None
            finally: os.environ.pop("SANS_FILE") if avant is None else os.environ.__setitem__("SANS_FILE", avant)
        _FILE.append(m if hasattr(m, "prend") else None)
    return _FILE[0]


def lance(mode, X, drapeaux, *args, dossier=None, par_camera=False):
    """X : (n, 3, 3) ; drapeaux : 1 deux faces, 2 n'arrete pas la vue, 4 cible, 8 retire. Rend le contenu du fichier de sortie et le texte."""
    d = dossier or tempfile.gettempdir(); os.makedirs(d, exist_ok=True); f = [os.path.join(d, "vues_%d.%s" % (os.getpid(), e)) for e in ("tri", "drap", "sortie")]; FA = _attente(); place = None
    open(f[0], "wb").write(np.array([len(X)], "<i4").tobytes() + np.ascontiguousarray(X, "<f4").tobytes()); np.ascontiguousarray(drapeaux, np.uint8).tofile(f[1])
    if FA: place = FA.prend("rayon", 2, 300)
    try: r = subprocess.run([R.outil("rayons"), mode] + f + [str(a) for a in args], capture_output=True, text=True)
    finally:
        if FA: FA.rend(place)
    if r.returncode: raise SystemExit("ECHEC de rayons.exe : " + r.stdout + r.stderr)
    z = open(f[2] + ".cam" if par_camera else f[2], "rb").read()
    for x in f + [f[2] + s for s in (".cam", ".trou")]:
        if os.path.exists(x): os.remove(x)
    return z, r.stdout.strip()


def pixels(X, drapeaux, cameras, cote=512, fils=6, dossier=None, par_camera=False):
    """nombre de pixels de chaque triangle, toutes cameras reunies. cameras : (n, 10) oeil, avant, droite, tangente du demi-champ. par_camera : au lieu de cela, (4, n) pixels sur un triangle retire, une cible, le vide, un creux."""
    d = dossier or tempfile.gettempdir(); os.makedirs(d, exist_ok=True); f = os.path.join(d, "vues_%d.cameras" % os.getpid()); open(f, "wb").write(np.array([len(cameras)], "<i4").tobytes() + np.ascontiguousarray(cameras, "<f4").tobytes())
    try: z, t = lance("vues", X, drapeaux, f, cote, fils, dossier=d, par_camera=par_camera)
    finally: os.remove(f)
    z = np.frombuffer(z, "<i4").copy(); return (z.reshape(4, -1) if par_camera else z), t


DEPARTS = ((0, .3, -4.5), (0, .5, -4.0), (0, .4, -5.6), (0, .4, -3.6), (.9, -.05, -2.12), (1.2, .3, -1.5))      # places toujours vides, en metres : l'allee de la cabine, devant la soute avant, devant sa porte ouverte ; l'oeil part de la et va partout ou il passe
BOITES = ((-1.25, -.5, -7.0, 1.25, 1.1, -2.9), (-.3, -.5, -2.6, 1.25, .6, -1.85), (.65, -.5, -1.85, 1.5, .9, -1.2))      # ... sans sortir de ces boites : cabine, poste et pas des portes (derriere la planche de bord, personne ne va) ; soute avant ; dehors, le long du capot, pres de la porte de la soute


def oeil(X, drapeaux, pas=.015, marge=2, ciel=10, rayons=(300, 4000), corps=None, dossier=None, fils=6):
    """rayons partis de chaque triangle cible (drapeau 4 ; 16 : ne borne pas le volume, 32 : decor) qui passent par une place ou un oeil peut aller : vide relie aux DEPARTS, a `marge` carreaux de cote `pas` de toute face et dans les BOITES, ou vide relie au ciel, a `ciel` carreaux de toute face (plus pres, l'oeil entrerait par les ouies du capot ou le puits de la roue). rayons : premiers essais, puis essais de plus quand rien ne passe. Une face vue par une fente etroite n'echappe pas a cette mesure, comme elle echappe a des appareils places au hasard.
    corps : numero du groupe rigide de chaque triangle ; -1 : face cachee par son seul groupe, donc quelle que soit la position des portes."""
    d = dossier or tempfile.gettempdir(); os.makedirs(d, exist_ok=True); f = os.path.join(d, "vues_%d.departs" % os.getpid()); p = np.array(DEPARTS, float); open(f, "wb").write(np.array([len(p)], "<i4").tobytes() + np.ascontiguousarray(p, "<f4").tobytes())
    if corps is not None: np.ascontiguousarray(corps, "<i4").tofile(f + ".corps")
    try: z, t = lance("oeil", X, drapeaux, f, ",".join("%g" % x for x in (pas, marge, ciel, *rayons, *np.ravel(BOITES))), fils, *([f + ".corps"] if corps is not None else []), dossier=d)
    finally: [os.remove(x) for x in (f, f + ".corps") if os.path.exists(x)]
    return np.frombuffer(z, "<i4").copy(), t


def possibles(X, drapeaux, cameras, part=.03, dossier=None, fils=6):
    """appareils places dans un vide ou l'oeil peut aller : un appareil enferme dans un siege ou dans l'epaisseur d'une paroi voit d'abord des dos de faces. Chaque triangle est double, sa copie retournee est la cible."""
    d = np.r_[drapeaux, drapeaux | 4].astype(np.uint8); z, t = pixels(np.concatenate([X, X[:, ::-1]]), d, cameras, 64, fils, dossier, True); return z[1] < part * 64 * 64


def dehors(X, drapeaux, oeil, part=.01, dossier=None, fils=6):
    """places d'ou l'on voit le ciel sans traverser une paroi ni une vitre : autour de l'avion, ou devant une porte ouverte. Une boite de 80 m autour de la scene sert de ciel, six vues par place."""
    b = np.array([(x, y, z) for x in (-40, 40) for y in (-40, 40) for z in (-40, 40)], float); f = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])
    a = np.array([(1, 0, 0), (-1, 0, 0), (0, .999, .04), (0, -.999, .04), (0, 0, 1), (0, 0, -1)], float); o = np.repeat(oeil, 6, 0); C = camera(o, o + np.tile(a, (len(oeil), 1)), 1.0)
    z, t = pixels(np.concatenate([X, b[f]]), np.r_[np.where(drapeaux & 2, drapeaux, 1), np.full(12, 5)].astype(np.uint8), C, 24, fils, dossier, True); return z[1].reshape(-1, 6).sum(1) > part * 6 * 24 * 24


def camera(oeil, but, tangente):
    """appareils a l'horizon droit : oeil et but (n, 3), demi-champ (n) en tangente."""
    a = but - oeil; a /= np.linalg.norm(a, axis=1, keepdims=True); d = np.cross(a, (0.0, 1.0, 0.0)); l = np.linalg.norm(d, axis=1, keepdims=True); d = np.where(l > 1e-3, d / np.maximum(l, 1e-3), (1.0, 0.0, 0.0)); d -= (d * a).sum(1, keepdims=True) * a; d /= np.linalg.norm(d, axis=1, keepdims=True); return np.c_[oeil, a, d, np.broadcast_to(tangente, len(oeil))]


def autour(X, n, pres, loin, cadre, graine=1, bas=-.55):
    """n appareils tires au hasard entre pres et loin (metres) d'un point de la surface X, pris au hasard selon l'aire ; cadre : largeur vue (metres) ; bas : sinus de la plongee la plus basse."""
    r = np.random.default_rng(graine); a = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1); k = r.choice(len(X), n, p=a / a.sum()); b = X[k].mean(1); y = r.uniform(bas, 1.0, n); ph = r.uniform(0, 2 * np.pi, n); c = np.sqrt(1 - y * y); D = np.stack([c * np.cos(ph), y, c * np.sin(ph)], 1); d = np.exp(r.uniform(np.log(pres), np.log(loin), n)); return camera(b + D * d[:, None], b, .5 * cadre / d)
