# -*- coding: utf-8 -*-
"""Livrees des ailes, peintes d'apres la position dans l'avion (repere H, aile GAUCHE, etat de repos) : une limite passe d'une piece a l'autre sans rupture. Les textures sont communes aux deux ailes : seul
ce qui est symetrique est peint ici ; les logos « TBM » et « 960 » du winglet, qui se lisent dans les deux sens, sont des etiquettes (LOGO ci-dessous donne leur place).

couleur(X, N, pas, lettre, variante=None) -> couleur lineaire (n, 3), rugosite, metal
  sans variante : Sirocco (F-HAHF). Dessus et dessous gris argent, carenages et portes compris ; virgule rouge et coin blanc sur les deux faces du winglet. [M] mesure sur la photo EB237554 (camera calee, 1 pixel = 2 mm) ;
                  sur l'aile droite le meme dessin est .7 a 1 in plus haut : la valeur retenue est entre les deux (+.35 in), ecart de moins de 15 mm d'un cote comme de l'autre.
  "satin"       : Noir integral, d'apres N132. Dessous, winglet et bout d'aile noirs ; dessus blanc entre la courbe d'emplanture et la tache noire qui part du bouchon de carburant ; liseré blanc sur l'aileron ;
                  cloison de decrochage et support du radar blancs. [M] mesure sur la photo du 30 avril 2025, 1024 pixels de large : limites a 5 cm pres.
La livree blanche est unie : elle ne passe pas ici."""
import numpy as np
import cotes_aile as G
from surface_aile import pchip

variantes = ("satin",)                                                            # livrees decrites ici ; les autres sont d'une seule couleur
HAUT = .35                                                                        # decalage commun du dessin du winglet, en pouces
# (a, y) sur la silhouette du winglet ; prolonge devant le bord d'attaque et derriere le bord de fuite pour faire le tour
VIRGULE = [(-155.0, 9.55), (-161.94, 10.38), (-163.74, 10.59), (-165.81, 10.88), (-167.87, 11.29), (-169.96, 11.78), (-172.07, 12.33), (-173.75, 12.91), (-172.62, 12.23), (-171.08, 11.41), (-169.03, 10.48), (-166.98, 9.73), (-164.93, 9.10), (-162.90, 8.51), (-160.88, 8.05), (-159.30, 7.84), (-155.0, 7.25)]
COIN = [(-175.99, 14.00), (-178.00, 15.59), (-180.05, 17.24), (-182.05, 19.08), (-183.80, 20.65), (-184.43, 21.59), (-186.8, 25.1), (-186.8, 18.10), (-182.65, 16.66), (-180.17, 15.79), (-178.08, 14.90)]
# logo TBM 960 : origine (a, y) du coin bas gauche du T, vecteurs d'un pouce de logo le long de la ligne et vers le haut des lettres ; lettres de la derive (decoration.py du fuselage), 960 reduit et descendu
LOGO = dict(gauche=dict(o=(-171.11, 15.33), u=(-.3270, .3020), v=(.1710, .4560)), droite=dict(o=(-178.75, 21.74), u=(.3340, -.3075), v=(.4800, .1600)), neuf_cent_soixante=dict(u0=13.69, u1=22.79, v0=-2.70, v1=-.51), long_tbm=(.39, 19.65), haut_tbm=2.25)      # "gauche" : face vue depuis la gauche de l'avion (exterieur de l'aile gauche, interieur de la droite) ; "droite" : l'inverse
# N132 : limite du blanc a l'emplanture (a, x), puis tache noire du bout d'aile (x, a)
EMPLANTURE = pchip(*np.array([(-205.0, 56.4), (-174.0, 56.4), (-166.0, 56.6), (-159.3, 57.0), (-154.2, 57.8), (-149.2, 59.0), (-144.5, 60.2), (-140.0, 61.4), (-135.4, 62.8), (-132.5, 63.8), (-120.0, 68.0)]).T)
_T = pchip(np.arange(13), np.array([(206.5, -120.0), (203.2, -135.5), (201.3, -139.4), (200.0, -143.4), (200.5, -147.0), (203.6, -150.6), (205.7, -154.1), (208.4, -156.8), (212.4, -158.7), (217.6, -160.0), (224.6, -161.0), (231.2, -161.8), (262.0, -164.0)])[:, 0]), pchip(np.arange(13), np.array([-120.0, -135.5, -139.4, -143.4, -147.0, -150.6, -154.1, -156.8, -158.7, -160.0, -161.0, -161.8, -164.0]))
TACHE = [(float(_T[0](t)), float(_T[1](t))) for t in np.linspace(0, 12, 73)] + [(262.0, -120.0)]
ARGENT, ROUGE, BLANC, NOIR = ((.500, .515, .530), .190, .75), ((.420, .012, .018), .075, 0.0), ((.800, .800, .790), .075, 0.0), ((.0125, .0125, .0132), .31, 0.0)      # memes peintures que le fuselage
BLANC_N132 = ((.790, .790, .780), .150, 0.0)


def poly(P, x, y):
    """distance signee (pouces) au bord d'un polygone : positive dedans."""
    P = np.asarray(P, float); d = np.full(len(x), 1e9); dedans = np.zeros(len(x), bool)
    for (ax, ay), (bx, by) in zip(P, np.roll(P, -1, 0)):
        ex, ey = bx - ax, by - ay; t = np.clip(((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey + 1e-12), 0, 1); d = np.minimum(d, np.hypot(x - ax - t * ex, y - ay - t * ey)); c = (ay > y) != (by > y)
        with np.errstate(divide="ignore", invalid="ignore"): dedans ^= c & (x < ax + (y - ay) * ex / (ey if ey else 1e-12))
    return np.where(dedans, d, -d)


def _pente(P, a, y, N):
    """combien la distance au bord du dessin, mesuree vue de cote, change par pouce de peau : au pied du winglet la peau est presque a plat, et le bord s'etalait sur cinq pixels en fondu rose"""
    e = .02; g = np.stack([poly(P, a, y + e) - poly(P, a, y - e), poly(P, a + e, y) - poly(P, a - e, y)], 1) / (2 * e); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6); n = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); return np.sqrt(np.clip(1 - (g[:, 0] * n[:, 1] + g[:, 1] * n[:, 2]) ** 2, .01, 1))


def _melange(n, fond, couches):
    """empile des couches (peinture, couverture 0..1) sur un fond uni."""
    C = np.tile(np.array(fond[0], np.float32), (n, 1)); R, M = np.full(n, fond[1], np.float32), np.full(n, fond[2], np.float32)
    for (c, r, m), k in couches: k = np.asarray(k, np.float32); C = C * (1 - k[:, None]) + np.array(c, np.float32) * k[:, None]; R = R * (1 - k) + r * k; M = np.where(k > .5, m, M)      # le metal ne se melange pas : un lisere a demi metallique sortirait gris
    return C, R, M


def _bout(X):
    """distance signee au joint du winglet : positive au-dela."""
    p, n = G.plan_bout("saumon"); return (X - np.asarray(p)) @ np.asarray(n)


def couleur(X, N, pas, lettre=None, variante=None):
    X = np.asarray(X, float); x, y, a = X[:, 0], X[:, 1], X[:, 2]; n = len(x); pas = np.maximum(np.broadcast_to(np.asarray(pas, float), (n,)), .012); un = lambda d: np.clip(.5 + d / pas, 0, 1); loin = _bout(X)
    if variante is None:
        w = (loin > -.5) & (y > 5.5)
        if not w.any(): return _melange(n, ARGENT, [])
        k1, k2 = np.zeros(n), np.zeros(n); f = lambda P: np.clip(.5 + poly(P, a[w], y[w] - HAUT) / (1.35 * pas[w] * _pente(P, a[w], y[w] - HAUT, np.asarray(N, float)[w])), 0, 1); k1[w], k2[w] = f(VIRGULE), f(COIN); return _melange(n, ARGENT, [(BLANC, k2), (ROUGE, k1)])
    if variante != "satin": raise ValueError("livree inconnue : %s" % variante)
    xs = np.clip(x, 29.7, 232.0); dessus = y - (G.y_haut(xs, a) + G.y_bas(xs, a)) / 2                                                                       # au-dessus de la ligne moyenne de l'aile
    dessus = np.where(np.isfinite(dessus), dessus, -1.0); dessus = np.where(x > 230.0, .5 * np.asarray(N)[:, 1], dessus); blanc = np.minimum.reduce([dessus, x - EMPLANTURE(a), -poly(TACHE, x, a), -loin])      # vers le winglet la peau se redresse : l'orientation tranche
    R = G.RADAR; hors = np.maximum(G.y_bas(xs, a) - y - .12, a - G.BOUDIN_B(xs)); hors = np.where(np.isfinite(hors), hors, 1.0); nac = np.minimum.reduce([x - R["collier"][0] + .25, R["collier"][1] + .25 - x, R["joint"] + 1.0 - a, a - R["langue"] + .6, hors])                 # support du radar et bord d'attaque peint sous son collier : blancs ; la peau de l'aile autour de sa languette reste noire
    return _melange(n, NOIR, [(BLANC_N132, un(np.maximum(blanc, nac)))])
