# -*- coding: utf-8 -*-
"""Sons du groupe de parc Guinault GB2/3, entièrement calculés (numpy) : aucun enregistrement, aucune copie.
python synthese_gb23.py          écrit les six wav à côté de ce fichier, puis les contrôle
python synthese_gb23.py verifie  contrôle seulement

Moteur : monocylindre diesel 4 temps, Kohler/Lombardini de la famille 15 LD, à 3 429 tr/min : un allumage tous les deux tours, 28,6 par seconde. La boucle prend 143 cycles en 5 s exactes : 28,6 Hz, soit 3 432 tr/min.
Alternateur : 14 pôles, donc 7 périodes par tour : 400,4 Hz dans la boucle. Volant à aubes (22 aubes, module moteur) : raie de passage à 1 258 Hz.
Les cycles tombent sur l'axe des tours : chaque son suit la vitesse prévue par la suite automatique (comportements_gb23.py), donc l'aiguille des hertz et le bruit montent ensemble.
Tout ce qui est périodique l'est par construction : bruits faits de fréquences entières dans la boucle, filtres appliqués par transformée circulaire.

Niveaux : ceux du paquet (sons/src/faire_sons.py). Un wav mono sort 3,3 LU plus bas dans le jeu. La boucle vise -24 LUFS à la distance de référence (6 m) : -40 à 40 m, encore audible près d'un avion au ralenti (-30 au même endroit). [E] : pas encore écouté dans le jeu."""
import os, sys, math, wave
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ICI, ".."), os.path.join(ICI, "..", "..", "commun")]
import comportements_gb23 as B                                                    # durées de la suite : le son et l'animation restent d'accord

SR = 44100
CYCLES, N_B = 143, 220500                                                         # boucle : 143 allumages en 5 s
F_ALLUM = CYCLES * SR / N_B; TOUR = 2 * F_ALLUM                                   # 28,6 Hz ; 57,2 tours par seconde
POLES, AUBES = 7, 22
JEU = 3.3                                                                         # LU perdus par un wav mono dans le jeu (mesure du 24/12/2026)
CIBLE = dict(GPU_DIESEL_BOUCLE=-24.0, GPU_DIESEL_CABINE=-41.0, GPU_ROULAGE=-33.0, GPU_CONTACTEUR=-26.0)      # LUFS voulus dans le jeu ; démarrage et arrêt suivent la boucle [E]
CRETE = 10 ** (-3.0 / 20)                                                         # -3 dB au plus

# ------------------------------------------------------------------ outils
def bruit(n, rng, circulaire):
    """bruit blanc ; circulaire : somme de fréquences entières, donc sans raccord visible"""
    if not circulaire: return rng.standard_normal(n)
    f = n // 2 + 1; s = np.exp(2j * np.pi * rng.random(f)); s[0] = 0; return np.fft.irfft(s, n) * math.sqrt(n / 2)


def filtre(x, H, circulaire, queue=.6):
    """H : fonction de la fréquence (Hz) -> gain complexe ou réel. Linéaire : on ajoute du silence pour que la fin des résonances ne revienne pas au début"""
    n = len(x) if circulaire else len(x) + int(queue * SR); f = np.fft.rfftfreq(n, 1 / SR); y = np.fft.irfft(np.fft.rfft(x, n) * H(f), n); return y if circulaire else y[:len(x)]


def modes(M, base=0.0):
    """M : (fréquence, qualité, gain) ; résonateurs passe-bande, comme les modes d'un carter ou d'une tôle ; signes alternés"""
    def H(f):
        f = np.maximum(f, 1e-3); h = np.full(len(f), base, complex)
        for i, (f0, q, g) in enumerate(M): h += (-1) ** i * g / (1 + 1j * q * (f / f0 - f0 / f))
        return h
    return H


def bande(bas, haut, pente=2): return lambda f: 1 / np.sqrt(1 + (bas / np.maximum(f, 1e-3)) ** (2 * pente)) / np.sqrt(1 + (f / haut) ** (2 * pente))
def fois(*L):
    def H(f):
        h = 1.0
        for l in L: h = h * l(f)
        return h
    return H


def db(x): return 20 * np.log10(np.maximum(np.abs(x), 1e-12))
def eff(x): return float(np.sqrt(np.mean(np.asarray(x) ** 2)))


def pose(n, t, a, forme, circulaire):
    """somme des impulsions a_i placées aux temps t_i (s, fractionnaires), convoluées avec « forme » (échantillonnée)"""
    y = np.zeros(n + (0 if circulaire else len(forme))); p = np.asarray(t) * SR; i = np.floor(p).astype(int); r = p - i
    for k, g in ((0, 1 - r), (1, r)): np.add.at(y, (i + k) % n if circulaire else np.clip(i + k, 0, len(y) - 1), np.asarray(a) * g)
    if circulaire: return np.fft.irfft(np.fft.rfft(y) * np.fft.rfft(forme, n), n)
    return np.convolve(y, forme)[:n]


# ------------------------------------------------------------------ pièces du moteur (modes des tôles et du carter : choisis à l'oreille des ordres de grandeur, [E])
CARTER = modes([(610, 11, .55), (980, 16, .8), (1420, 20, 1.0), (1990, 24, .85), (2740, 28, .7), (3650, 30, .5), (5100, 34, .3)], .05)      # claquement : carter et culasse en aluminium
CAISSE = modes([(63, 5, .9), (97, 7, 1.0), (138, 9, .8), (196, 9, .55), (271, 11, .45), (372, 12, .35)])      # chassis, capot de tole et bacs
TUBE = fois(modes([(104, 3, 1.0), (212, 4, .7), (331, 4, .5), (545, 5, .3)], .15), bande(38, 1150, 2))      # pot d'echappement : souffle grave, etouffe au-dela de 1 kHz
SOUFFLE = lambda f: bande(180, 4200, 1)(f) * (1 + 1.6 * np.exp(-((f - 850) / 520) ** 2))      # ventilateur a aubes derriere la grille
GAINS = dict(echappement=1.0, claquement=.80, caisse=.75, clapets=.16, souffle=.34, admission=.30, alternateur=.060, lanceur=.55)      # equilibre des sources, valeurs efficaces rapportees a l'echappement en regime


def impulsion(tau, n=4000): t = np.arange(n) / SR; return (t / tau) * np.exp(1 - t / tau)      # montée puis chute : souffle de l'échappement, coup de vérin


def moteur(n, vit, comb, rng, circulaire, lance=None, cale=None):
    """rend le mélange des sources, réglé sur la boucle. vit : régime (1 = 3 432 tr/min) échantillon par échantillon ; comb : force de la combustion, de 0 à 1 ; lance : lanceur électrique, de 0 à 1 ; cale : instant (s) où tombe un allumage"""
    t = np.arange(n) / SR; tours = np.cumsum(np.concatenate([[0.0], vit[:-1]])) * TOUR / SR; tours = tours + (0 if cale is None else (.024 - np.interp(cale, t, tours)) % 2); total = float(tours[-1] + vit[-1] * TOUR / SR)
    def instants(phase):
        """temps des évènements placés à la fraction « phase » du cycle, avec petite irrégularité ; amplitude lue sur les courbes"""
        q = 2 * (np.arange(int(total / 2) + 2) + phase); q = q[(q >= tours[0]) & (q < total)]; s = np.interp(q, tours, t) + rng.normal(0, 8e-5, len(q)); return np.clip(s, 0, n / SR - 1e-4)
    lit = lambda c, s: np.interp(s, t, c); V = np.maximum(vit, 1e-3)
    # combustion : le coup qui claque, plus une bouffée de bruit différente à chaque cycle
    s = instants(.012); a = lit(comb, s) * rng.normal(1, .10, len(s)).clip(.6, 1.5) * (1 + .8 * np.exp(-lit(vit, s) / .25)); a = np.where(a < .02, 0, a)
    coup = pose(n, s, a, np.r_[1.0, -.6, .25], circulaire); poussiere = pose(n, s, a * .8, impulsion(6e-4, 200), circulaire) * bruit(n, rng, circulaire); claq = filtre(coup + poussiere, CARTER, circulaire)
    # échappement : la soupape s'ouvre 140 degrés après l'allumage ; même sans combustion, l'air comprimé fait un souffle
    s2 = instants(.012 + 140 / 720); a2 = (lit(comb, s2) + .30 * (1 - lit(comb, s2)) * lit(np.minimum(V, 1), s2) ** .6) * rng.normal(1, .05, len(s2)).clip(.8, 1.2); tau = 1.15e-3 * (.45 + .55 / np.sqrt(np.clip(lit(V, s2), .05, 1))); ech = np.zeros(n)
    for tq in np.unique(np.round(tau, 5)): m = np.round(tau, 5) == tq; ech += pose(n, s2[m], a2[m], impulsion(tq), circulaire)
    ech = ech - ech.mean(); caisse = filtre(ech + .6 * claq / max(eff(claq), 1e-9) * eff(ech), CAISSE, circulaire); turb = ech.clip(0) * bruit(n, rng, circulaire); ech = filtre(ech, TUBE, circulaire) + .25 * filtre(turb, bande(500, 2500, 1), circulaire)
    # soupapes, culbuteurs, injecteur : petits coups secs
    clap = sum(pose(n, instants(p), lit(np.minimum(V, 1) ** .7, instants(p)) * g * rng.normal(1, .15, len(instants(p))), np.r_[1.0, -.9], circulaire) for p, g in ((.012 - .02, .7), (.20, .9), (.52, 1.0), (.80, .8), (.49, .5)))
    clap = filtre(clap, modes([(2600, 14, 1), (3900, 18, .8), (5700, 22, .6), (7600, 26, .35)], .02), circulaire)
    # ventilateur : souffle d'air du volant à aubes, et sa raie de passage
    air = np.minimum(V, 1.2) ** 2.2; ven = filtre(bruit(n, rng, circulaire) * air * (1 + .10 * np.sin(2 * np.pi * tours)), SOUFFLE, circulaire); ven += .09 * eff(ven) * np.sin(2 * np.pi * AUBES * tours) * air
    # admission : l'air aspiré à chaque cycle ; masqué en marche, c'est lui que l'on entend quand le moteur finit sur son élan
    ph = np.mod(tours / 2 - .012, 1); asp = np.exp(-((ph - .625) / .085) ** 2) * np.minimum(V, 1) ** .9; adm = filtre(bruit(n, rng, circulaire) * asp, bande(160, 1500, 1), circulaire)
    # alternateur : sifflement magnétique, présent quand il est amorcé
    am = np.clip((V - .38) / .5, 0, 1) * np.minimum(V, 1); alt = am * (np.sin(2 * np.pi * POLES * tours) + .45 * np.sin(4 * np.pi * POLES * tours + .7) + .12 * np.sin(6 * np.pi * POLES * tours + 1.9))
    S = dict(echappement=ech, claquement=claq, caisse=caisse, clapets=clap, souffle=ven, admission=adm, alternateur=alt)
    if lance is not None:                                                         # lanceur : engrenage (100 dents) et charbons, freinés à chaque compression
        frein = 1 - .28 * np.exp(-(np.mod(tours / 2 - .012 + .12, 1) - .12).clip(-.12) ** 2 / .003) * (vit < .2); w = lance * frein; tremble = np.convolve(rng.standard_normal(n), np.ones(2205) / 2205, "same") * .35      # irrégularité lente de la vitesse, 1 % environ
        eng = np.cumsum(5.17 * frein * (1 + tremble)) / SR * 100; ph_ = rng.random(9) * 6.28; dents = sum(np.sin(2 * np.pi * k * eng + ph_[k]) / k ** .7 for k in range(1, 9)) * (1 + .5 * np.sin(2 * np.pi * eng / 11.1))      # denture bruyante, plus forte à chaque tour du pignon
        char = filtre(bruit(n, rng, circulaire) * w * w * (1 + .6 * np.sin(2 * np.pi * eng / 11.1 * 25)), bande(700, 6500, 1), circulaire); S["lanceur"] = w * dents * .5 + 2.2 * char
    return S


def melange(S, G_): return sum(S[k] * G_[k] for k in S)


def doux(x, lim=CRETE, seuil=.72):
    """arrondit les crêtes au-delà de 72 % de la limite : une boucle reste périodique, car le calcul est point par point"""
    s = lim * seuil; m = np.abs(x); return np.where(m <= s, x, np.sign(x) * (s + (lim - s) * np.tanh((m - s) / (lim - s))))


# ------------------------------------------------------------------ sonie (UIT-R BS.1770), comme sons/src/commun.py
def gain_k(f):
    z1 = np.exp(-2j * np.pi * np.asarray(f, float) / 48000.0); z2 = z1 * z1; plateau = (1.53512485958697 - 2.69169618940638 * z1 + 1.19839281085285 * z2) / (1 - 1.69065929318241 * z1 + 0.73248077421585 * z2)
    return np.abs(plateau * (1 - 2 * z1 + z2) / (1 - 1.99004745483398 * z1 + 0.99007225036621 * z2))


def sonie(x): n = len(x); f = np.fft.rfftfreq(n, 1 / SR); p = 2.0 * np.abs(np.fft.rfft(x)) ** 2 / n ** 2; p[0] = 0; return float(-0.691 + 10 * np.log10(np.sum(p * gain_k(f) ** 2) + 1e-20))
def sonie_max(x, fen=.4):
    """sonie momentanée la plus forte (fenêtre de 0,4 s), pour les sons brefs"""
    k = int(fen * SR); y = np.fft.irfft(np.fft.rfft(x, 2 * len(x)) * gain_k(np.fft.rfftfreq(2 * len(x), 1 / SR)), 2 * len(x))[:len(x)]; c = np.concatenate([[0], np.cumsum(y * y)]); k = min(k, len(x)); return float(-0.691 + 10 * np.log10(np.max(c[k:] - c[:-k]) / k + 1e-20))


def bords(x, debut=.004, fin=.03):
    n0, n1 = int(debut * SR), int(fin * SR); x = x.copy(); x[:n0] *= np.sin(np.linspace(0, math.pi / 2, n0)) ** 2; x[-n1:] *= np.cos(np.linspace(0, math.pi / 2, n1)) ** 2; x[0] = x[-1] = 0; return x


# ------------------------------------------------------------------ les six sons
def fabrique():
    rng = np.random.default_rng(1504); R = {}
    un = np.ones(N_B); S0 = moteur(N_B, un, un, rng, True); ref = eff(S0["echappement"]); G_ = {k: GAINS[k] * ref / eff(S0[k]) for k in S0}; G_["lanceur"] = GAINS["lanceur"] * ref / .8
    boucle = np.roll(filtre(melange(S0, G_), bande(28, 16000, 2), True), int(.0025 * SR))      # le fichier commence 2,5 ms avant un allumage : l'instant le plus calme du cycle
    # démarrage : 0 = la clé passe sur « démarrage » ; le lanceur engrène, le moteur tourne à 310 tr/min, prend à T_DEMARREUR, est en régime à T_DEMARREUR + T_MONTEE
    T0, T1 = B.T_DEMARREUR, B.T_DEMARREUR + B.T_MONTEE; n = int((T1 + .70) * SR); t = np.arange(n) / SR
    vit = np.where(t < .13, 0, np.where(t < T0, B.LANCEUR * np.minimum((t - .13) / .12, 1), np.clip((t - T0) / B.T_MONTEE, B.LANCEUR, 1))); com = np.where(t < T0 - .02, 0, 1.0); lan = np.where(t < .13, 0, np.where(vit < .22, np.minimum((t - .13) / .05, 1), 0.0)); lan = np.convolve(lan, np.ones(882) / 882, "same")
    D = moteur(n, vit, com, rng, False, lan, cale=T0); dem = filtre(melange(D, G_), bande(28, 16000, 2), False); k = int(.13 * SR); claq = transitoire([(190, 9, 1.0), (640, 14, .6), (1500, 22, .7), (3300, 30, .4)], .11, rng) * eff(boucle) * 2.2; dem[k:k + len(claq)] += claq[:n - k]
    Td = T0 + .22 * B.T_MONTEE; debraye = np.where((t > Td) & (t < Td + .33), 1, 0); f_ = 900 * np.exp(-(t - Td).clip(0) / .22); dem += debraye * np.exp(-(t - Td).clip(0) / .11) * np.sin(2 * np.pi * np.cumsum(f_) / SR) * eff(boucle) * .35      # pignon du lanceur qui se dégage et ralentit
    fin = np.interp(t, (T1 + .10, T1 + .70), (1, 0)); dem *= np.sin(fin * math.pi / 2) ** 2      # la boucle prend le relais à T1 : fondu croisé
    # arrêt : l'injection est coupée, la combustion s'éteint en un quart de seconde, le moteur finit sur son élan en comprimant l'air, puis revient d'un quart de tour
    n = int(B.T_SON_ARRET * SR); t = np.arange(n) / SR; vit = np.clip(1 - t / B.T_DESCENTE, 0, 1) ** 1.0; com = np.interp(t, (0, .06, .32), (1, 1, 0)); A = moteur(n, vit, com, rng, False); arr = filtre(melange(A, G_), bande(28, 16000, 2), False)
    k = int((B.T_DESCENTE - .09) * SR); q = transitoire([(52, 4, 1.0), (88, 5, .8), (170, 7, .4), (900, 14, .12)], .30, rng) * eff(boucle) * 1.6; arr[k:k + len(q)] += q[:n - k]
    # niveau commun : la boucle fixe le gain, démarrage et arrêt le reprennent, les crêtes sont arrondies
    g = 10 ** ((CIBLE["GPU_DIESEL_BOUCLE"] + JEU - sonie(boucle)) / 20); R["GPU_DIESEL_BOUCLE"] = doux(boucle * g); R["GPU_DIESEL_DEMARRAGE"] = bords(doux(dem * g)); R["GPU_DIESEL_ARRET"] = bords(doux(arr * g), .002, .05)
    # cabine : les mêmes cycles, à travers le fuselage et l'habillage (aigus perdus)
    cab = filtre(R["GPU_DIESEL_BOUCLE"], lambda f: 1 / np.sqrt(1 + (f / 230.0) ** 2.2) / np.sqrt(1 + (f / 2200.0) ** 4), True); R["GPU_DIESEL_CABINE"] = cab * 10 ** ((CIBLE["GPU_DIESEL_CABINE"] + JEU - sonie(cab)) / 20)
    # roulage : 3 m en 5 s, roues pleines sur béton ; en 6 s, quatre tours des roues arrière (942 mm) et six de la roue avant (628 mm)
    n = 6 * SR; th = 2 * np.pi * np.arange(n) / n; e = 1 + .16 * np.sin(4 * th + .4) + .12 * np.sin(6 * th + 2.0) + .07 * np.sin(12 * th + 1.0)
    grond = filtre(bruit(n, rng, True) * e, fois(bande(45, 420, 2), modes([(78, 3, 1), (142, 4, .8), (238, 5, .5)], .5)), True); gravier = filtre(np.abs(bruit(n, rng, True)) ** 3 * np.sign(bruit(n, rng, True)) * e, bande(700, 5200, 1), True)
    k = rng.random(34) * 6; metal = pose(n, k, rng.lognormal(0, .5, 34), np.r_[1, -1.0], True); metal = filtre(metal, modes([(840, 18, 1), (1650, 25, .8), (2720, 30, .6), (4300, 35, .4)]), True)      # tôles, chaîne et fiche qui tintent un peu
    rou = grond / eff(grond) + .22 * gravier / eff(gravier) + .12 * metal / eff(metal); R["GPU_ROULAGE"] = doux(rou * 10 ** ((CIBLE["GPU_ROULAGE"] + JEU - sonie(rou)) / 20))
    # contacteur 28 V : noyau attiré, contacts qui se ferment, petit rebond, tôle du pupitre qui résonne ; 0,1 s de silence en tête, que le jeu peut sauter
    n = int(.55 * SR); x = np.zeros(n)
    for t0, g_, M in ((.100, .55, [(260, 8, 1), (980, 16, .5)]), (.112, 1.0, [(170, 6, .9), (540, 12, .8), (1350, 22, 1), (2550, 30, .8), (4200, 36, .5)]), (.124, .45, [(1350, 22, 1), (3100, 30, .8), (5200, 38, .4)]), (.139, .18, [(1500, 25, 1), (3600, 30, .7)])):
        q = transitoire(M, .30, rng) * g_; k = int(t0 * SR); m = min(len(q), n - k); x[k:k + m] += q[:m]
    x = filtre(x, bande(60, 12000, 2), False); x = x * 10 ** ((CIBLE["GPU_CONTACTEUR"] + JEU - sonie_max(x)) / 20); R["GPU_CONTACTEUR"] = bords(doux(x), .001, .05)
    return R


def transitoire(M, duree, rng):
    """coup sec : impulsion et bouffée de bruit de 1 ms dans des modes amortis ; crête ramenée à 1"""
    n = int(duree * SR); x = np.zeros(n); x[:3] = 1, -.6, .2; m = int(.001 * SR); x[:m] += rng.standard_normal(m) * .5 * np.exp(-np.arange(m) / (m / 3)); y = filtre(x, modes(M, .03), False, .3); y[-200:] *= np.linspace(1, 0, 200); return y / np.abs(y).max()


# ------------------------------------------------------------------ fichiers et contrôles
NOMS = "GPU_DIESEL_DEMARRAGE GPU_DIESEL_BOUCLE GPU_DIESEL_CABINE GPU_DIESEL_ARRET GPU_ROULAGE GPU_CONTACTEUR".split(); BOUCLES = ("GPU_DIESEL_BOUCLE", "GPU_DIESEL_CABINE", "GPU_ROULAGE")
def ecrit(nom, x):
    y = np.round(np.asarray(x) * 32767).astype(int); assert np.abs(y).max() <= 32767, nom
    with wave.open(os.path.join(ICI, nom + ".wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.astype("<i2").tobytes())
def lit(nom):
    with wave.open(os.path.join(ICI, nom + ".wav"), "rb") as w: assert (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, SR); return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32767


def verifie():
    ok = True
    for nom in NOMS:
        x = lit(nom); c = db(np.abs(x).max()); bon = c <= -3.0 + 1e-3; son = sonie(x) if nom in BOUCLES else sonie_max(x); d = np.abs(np.diff(x)); ligne = "%-22s %5.2f s  crête %6.2f dB  %s %.1f LUFS" % (nom, len(x) / SR, c, "sonie" if nom in BOUCLES else "sonie de crête", son)
        if nom in BOUCLES:                                                        # raccord : le saut du dernier au premier échantillon ne dépasse pas les sauts habituels ; deux copies bout à bout : rien entre les fréquences entières
            s = abs(x[0] - x[-1]); s2 = abs(x[1] - 2 * x[0] + x[-1]); d2 = np.abs(np.diff(x, 2)); y = np.concatenate([x[-SR:], x[:SR]]); m = 441; w = np.hanning(m)      # clic : fenêtre de 10 ms posée sur le raccord, énergie au-delà de 9 kHz comparée à celle de toutes les autres places
            H = lambda c, z: np.sum(np.abs(np.fft.rfft(z[c - m // 2:c - m // 2 + m] * w))[int(9000 * m / SR):] ** 2); ici = H(SR, y); ail = np.array([H(c, x) for c in range(m, len(x) - m, 97)]); r = s <= np.percentile(d, 99.9) and s2 <= np.percentile(d2, 99.9) and ici <= np.percentile(ail, 99)
            bon &= r; ligne += " ; raccord %s (saut %.4f, 99,9 %% des sauts sous %.4f ; aigus au raccord %+.1f dB par rapport à la médiane, 99 %% des places sous %+.1f)" % ("bon" if r else "MAUVAIS", s, np.percentile(d, 99.9), 10 * np.log10(ici / np.median(ail)), 10 * np.log10(np.percentile(ail, 99) / np.median(ail)))
        else: r = abs(x[0]) <= 1 / 32767 and abs(x[-1]) <= 1 / 32767; bon &= r; ligne += " ; bords à zéro %s" % ("oui" if r else "NON")
        print(ligne + ("" if bon else "   <-- FAUTE")); ok &= bon
    # spectre de la boucle : raies à 28,6 Hz et multiples, raie de l'alternateur à 400,4 Hz
    x = lit("GPU_DIESEL_BOUCLE"); n = len(x); A = np.abs(np.fft.rfft(x)) / n * 2; L = db(A); f0 = SR / n; raies = []
    for k in range(1, 41):
        i = int(round(k * F_ALLUM / f0)); vois = np.r_[L[i - 12:i - 2], L[i + 3:i + 13]]; raies.append((k, k * F_ALLUM, L[i] - np.median(vois), L[i] == L[i - 2:i + 3].max(), L[i]))
    bons = [k for k, _, m, pic, _ in raies if m > 10 and pic]; print("raies d'allumage : 28,6 Hz et multiples ; nettes (10 dB au-dessus du fond, sommet local) pour les rangs", bons)
    print("  premiers rangs : " + ", ".join("%d x 28,6 = %.1f Hz : %+.0f dB sur le fond" % (k, f, m) for k, f, m, _, _ in raies[:8])); ok &= len([k for k in bons if k <= 12]) >= 10
    i = int(round(POLES * TOUR / f0)); fond = np.median(np.r_[L[i - 40:i - 4], L[i + 5:i + 41]]); haut = np.argmax(A[int(20 / f0):]) + int(20 / f0); print("alternateur : raie à %.1f Hz, %+.0f dB sur le fond local, %.0f dB sous la raie la plus forte (%.1f Hz) : discret" % (i * f0, L[i] - fond, L[haut] - L[i], haut * f0)); ok &= L[i] - fond > 6 and L[haut] - L[i] > 12
    print("RÉSULTAT :", "tout est bon" if ok else "FAUTES"); return ok


if __name__ == "__main__":
    if "verifie" not in sys.argv:
        for nom, x in fabrique().items(): ecrit(nom, x)
        print("écrit :", ", ".join(NOMS))
    sys.exit(0 if verifie() else 1)
