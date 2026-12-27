# -*- coding: utf-8 -*-
"""
perf.py : calculateur de performances et de roulage du TBM 960, hors du jeu.

Il lit flight_model.cfg, engines.cfg et systems.cfg, applique les formules que la documentation de MSFS 2024 donne
pour le modele moderne (voir formules.md), et compare le resultat au manuel officiel (table_officielle.json).
Il ne lance pas le simulateur et ne modifie aucun fichier de l'avion.

  python perf.py                                         bilan complet a 7394 lb, niveau de la mer
  python perf.py --masse 6579 --altitude 10000           autre masse, autre altitude
  python perf.py --comparer                              toutes les lignes de table_officielle.json
  python perf.py --comparer --cle AERODYNAMICS/drag_coef_gear=0.04 --cle "CONTACT_POINTS/point.0[8]=0.25"
  python perf.py --variante essai.json                   fichiers actuels et variante cote a cote (JSON : {"SECTION/cle": valeur})
  python perf.py --sol | --pilotage | --helice           une partie seulement
  python perf.py --caler polaire | freins | train_volets  retrouve un reglage a partir du manuel
  python perf.py --test                                  controles calculables a la main
  python perf.py --json sortie.json                      ecrit aussi le resultat en JSON

Section et cle sont separees par une barre oblique. [n] designe la n-ieme valeur d'une liste, comptee a partir de 0,
comme dans la documentation des points de contact.

Unites internes : pied, livre-force, slug, seconde, radian. Marques : [O] officiel, [D] documentation, [E] estimation.

Limites connues : l'helice est un disque ideal corrige d'un rendement constant, cale sur la montee et la croisiere a pleine
puissance. A faible puissance il annonce trop peu de couple (20 a 21 % a 120 noeuds en attente, le manuel dit environ 25 %).
--helice montre un second modele, par element de pale. L'inversion en roulant, les turbulences et le decollage par vent de
travers ne sont pas calcules.
"""
import argparse, copy, json, math, os, re, sys

ICI = os.path.dirname(os.path.abspath(__file__))
PAQUET = 'H:/TBM 980/TBM 960/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common/config'
G, RHO0, A0, KT = 32.174, 0.0023769, 1116.45, 1.68781
DEG = math.pi / 180

# Ce que les cfg ne disent pas : hypotheses du calculateur, toutes [E], modifiables avec --hyp nom=valeur
HYP = {
    'rendement': 0.855,      # poussee reelle / poussee d'un disque ideal de meme puissance ; cale sur le manuel (--caler polaire)
    'chute_arret': 0.15,     # perte de ce rendement a l'arret, pales presque decrochees ; nulle au-dela de l'avancement 0,9
    'chute_puissance': 2.0,  # exposant de cette perte selon le coefficient de puissance (0,25 au niveau de la mer)
    'mu_roulement': 0.02,    # base donnee par Asobo (forum 3108) [O] ; 0,017 a 0,023 releve dans le jeu sur un PC-12 [M] (essais/roulement_mesure.py)
    'frein_base': 1.0,       # coefficient de table suppose, avant toe_brakes_scale
    'renfort_frein': 2.2,    # freinage renforce a l'arret [D] ; dans le jeu il commence vers 5 noeuds et il est complet a 3 [M] (essais/freinage_mesure.py)
    'plafond_pneu': 1.0,     # frottement maximal d'un pneu sec a l'arret [D] ; 0,65 a 0,8 releve sur un PC-12, etat de la piste inconnu [M]
    'taux_rotation': 4.0,    # degres/s au cabrage du decollage
    'trainee_drapeau': 0.0075, # Cx de l'helice en drapeau pendant le plane : 0,1 x surface relative x disque (regle de Raymer)
    'deflexion': 0.0,        # 0 : l'empennage ne voit pas la deflexion de l'aile (cas suppose du simulateur), 1 : avion reel
    'cd_fact': 1.0,          # erreur possible du simulateur sur la trainee visee
    'cl_fact': 1.0,          # erreur possible du simulateur sur la portance maximale
    'delai_frein': 0.0,      # secondes entre le toucher et le freinage
}
# Incertitudes types retenues pour l'annonce (racine de la somme des carres)
INC = {'rendement': 0.035, 'cd_fact': 0.05, 'cl_fact': 0.02, 'mu_roulement': 0.005, 'taux_rotation': 1.0}


# ------------------------------------------------------------------ lecture des cfg
def _coupe(ligne):
    i = ligne.find(';')
    if i >= 0: ligne = ligne[:i]
    m = re.search(r'(?<!:)//', ligne)
    return ligne[:m.start()] if m else ligne


def nombres(txt):
    m = re.search(r'properties\s*:\s*([^#]*)', txt, re.I)
    if m: txt = m.group(1)
    out = []
    for x in txt.split(','):
        try: out.append(float(x))
        except ValueError: pass
    return out


class Cfg:
    def __init__(s, chemin):
        s.chemin, s.d = chemin, {}
        sec = ''
        for l in open(chemin, encoding='utf-8-sig', errors='replace'):
            l = _coupe(l).strip()
            if not l: continue
            if l[0] == '[' and ']' in l:
                sec = l[1:l.index(']')].strip().lower(); s.d.setdefault(sec, {}); continue
            if '=' in l:
                k, v = l.split('=', 1); s.d.setdefault(sec, {})[k.strip().lower()] = v.strip()

    def txt(s, sec, cle, defaut=None): return s.d.get(sec.lower(), {}).get(cle.lower(), defaut)

    def num(s, sec, cle, defaut=0.0):
        v = s.txt(sec, cle)
        if v is None: return defaut
        try: return float(v.split(',')[0])
        except ValueError: return defaut

    def liste(s, sec, cle): return nombres(s.txt(sec, cle, ''))

    def table(s, sec, cle):
        t = []
        for c in (s.txt(sec, cle) or '').split(','):
            if ':' in c:
                a, b = c.split(':')[:2]
                try: t.append((float(a), float(b)))
                except ValueError: pass
        return sorted(t)

    def ecrit(s, sec, cle, valeur):
        m = re.match(r'(.+)\[(\d+)\]$', cle)
        d = s.d.setdefault(sec.lower(), {})
        if m:
            cle, i = m.group(1).lower(), int(m.group(2)); brut = d.get(cle)
            if brut is None: raise KeyError(f'{sec}/{cle} absent')
            v = nombres(brut)
            while len(v) <= i: v.append(0.0)
            v[i] = float(valeur); pre = brut[:brut.lower().index('properties')] + 'Properties: ' if 'properties' in brut.lower() else ''
            d[cle] = pre + ', '.join(f'{x:g}' for x in v)
        else: d[cle.lower()] = str(valeur)


def interp(x, t):
    if not t: return 0.0
    if x <= t[0][0]: return t[0][1]
    for (a, b), (c, d) in zip(t, t[1:]):
        if x <= c: return b if c == a else b + (d - b) * (x - a) / (c - a)
    return t[-1][1]


# ------------------------------------------------------------------ atmosphere standard et vitesses
def atm(h, disa=0.0):
    """altitude pression (ft), ecart de temperature (K) -> densite (slug/ft3), vitesse du son (ft/s), delta"""
    if h <= 36089.24: Ts = 288.15 - 0.0019812 * h; d = (Ts / 288.15) ** 5.25588
    else: Ts = 216.65; d = 0.2233609 * math.exp(-(h - 36089.24) / 20805.8)
    T = Ts + disa
    return RHO0 * d * 288.15 / T, A0 * math.sqrt(T / 288.15), d


def mach_cas(cas_kt, h):
    d = atm(h)[2]; qc = (1 + 0.2 * (cas_kt * KT / A0) ** 2) ** 3.5 - 1
    return math.sqrt(5 * ((qc / d + 1) ** (2 / 7) - 1))


def cas_mach(M, h):
    d = atm(h)[2]; qc = d * ((1 + 0.2 * M * M) ** 3.5 - 1)
    return math.sqrt(5 * ((qc + 1) ** (2 / 7) - 1)) * A0 / KT


def tas_cas(cas_kt, h, disa=0.0): return mach_cas(cas_kt, h) * atm(h, disa)[1]      # ft/s


def dicho(f, a, b, n=60):
    fa = f(a)
    for _ in range(n):
        m = (a + b) / 2; fm = f(m)
        if (fm > 0) == (fa > 0): a, fa = m, fm
        else: b = m
    return (a + b) / 2


# ------------------------------------------------------------------ l'avion decrit par les cfg
NOMS = {'lisse': 0, 'up': 0, 'to': 1, 'ldg': 2}
JOLI = {0: 'lisse', 1: 'volets TO', 2: 'volets LDG'}


class Avion:
    def __init__(s, vol, moteur, systemes=None, hyp=None):
        s.vol, s.mot, s.sys = vol, moteur, systemes
        s.h = dict(HYP); s.h.update(hyp or {})
        g, a, t = 'AIRPLANE_GEOMETRY', 'AERODYNAMICS', 'FLIGHT_TUNING'
        n = vol.num
        s.S, s.b = n(g, 'wing_area'), n(g, 'wing_span'); s.AR = s.b ** 2 / s.S
        s.e = n(g, 'oswald_efficiency_factor', 0.7) or 0.7
        base = 1 / (math.pi * s.AR * s.e)
        s.K0, s.Kf = n(t, 'induced_drag_scalar', 1) * base, n(t, 'flap_induced_drag_scalar', 1) * base     # [D]
        s.CL0, s.CL0f = n(a, 'lift_coef_at_drag_zero'), n(a, 'lift_coef_at_drag_zero_flaps')
        s.CD0 = n(a, 'drag_coef_zero_lift') * n(t, 'parasite_drag_scalar', 1)
        s.CDtrain = n(a, 'drag_coef_gear')
        s.tCL = [(x, y * n(t, 'cruise_lift_scalar', 1)) for x, y in vol.table(a, 'lift_coef_aoa_table')]
        s.tM = vol.table(a, 'drag_coef_zero_lift_mach_tab'); s.tSol = vol.table(a, 'lift_coef_ground_effect_mach_table')
        haut = [p for p in s.tCL if 0 < p[0] < 0.6]; s.adec = max(haut, key=lambda p: p[1])[0]
        # volets : somme des systemes [FLAPS.N] ; portance et trainee = coef x scalaire x angle en radians x scalaire du cran [D]
        s.volets = []
        for i in range(12):
            ang = dcl = dcd = 0.0; part = 0.5; vu = False; lim = 0; surf = 1.0; camb = av = 0.0
            for sec in vol.d:
                if sec.startswith('flaps.'):
                    p = vol.liste(sec, f'flaps-position.{i}')
                    if not p: continue
                    p = p + [0, 0, 1, 1, 1, 0, 0, 0.5][len(p):]; vu = True
                    ang = max(ang, p[0]); lim = p[1]
                    dcl += n(a, 'lift_coef_flaps') * n(sec, 'lift_scalar', 1) * p[0] * DEG * p[3]
                    dcd += n(a, 'drag_coef_flaps') * n(sec, 'drag_scalar', 1) * p[0] * DEG * p[2]
                    part, surf, camb, av = p[7], p[4], p[5], p[6]
            if not vu: break
            s.volets.append(dict(angle=ang, dcl=dcl, dcd=dcd, part=part, vlim=lim, surface=surf, cambrure=camb, avance=av))
        s.angmax = max([v['angle'] for v in s.volets] or [1]) or 1
        # moteur et helice
        m = moteur.num
        s.D = m('PROPELLER', 'propeller_diameter'); s.Adisque = math.pi * s.D ** 2 / 4
        s.tr = m('PROPELLER', 'min_gov_rpm') / m('PROPELLER', 'gear_reduction_ratio', 1)
        s.tscal = m('PROPELLER', 'thrust_scalar', 1)
        ang = moteur.liste('GENERALENGINEDATA', 'ThrustAnglesPitchHeading.0') or [0, 0]
        s.i_t, s.i_l = ang[0] * DEG, (ang[1] if len(ang) > 1 else 0) * DEG
        s.zmot = (moteur.liste('GENERALENGINEDATA', 'Engine.0') or [0])[0]
        s.Cmax, s.Clim = m('TURBOPROP_ENGINE', 'maximum_torque'), m('TURBOPROP_ENGINE', 'torque_automatic_limit', 1e9)
        if s.Clim <= 0: s.Clim = 1e9
        s.pscal = m('TURBOPROP_ENGINE', 'power_scalar', 1)
        s.tN1 = moteur.table('TURBOPROP_ENGINE', 'n1_to_shaft_torque_table')
        s.tDens = moteur.table('TURBINEENGINEDATA', 'density_on_torque_table')
        s.tTr = moteur.table('TURBINEENGINEDATA', 'RPM_on_TP_torque_table')
        # masses, centrages, train
        w = 'WEIGHT_AND_BALANCE'
        s.Wbrut, s.Wvide = n(w, 'max_gross_weight'), n(w, 'empty_weight')
        s.cgvide = vol.liste(w, 'empty_weight_CG_position') or [0, 0, 0]
        s.corde = n(g, 'wing_cg_refchord') or s.S / s.b
        s.zfoyer = n(a, 'aero_center_lift') - (vol.liste(w, 'reference_datum_position') or [0])[0]      # seule cle comptee depuis l'origine du modele, pas depuis la reference [D]
        s.I0 = (n(w, 'empty_weight_pitch_MOI'), n(w, 'empty_weight_roll_MOI'), n(w, 'empty_weight_yaw_MOI'))
        s.roues, s.frottements = [], []
        for k, v in vol.d.get('contact_points', {}).items():
            if not re.match(r'point\.\d+$', k): continue
            p = nombres(v); p += [0] * (20 - len(p))
            q = dict(nom=k, z=p[1], x=p[2], y=p[3], frein=p[5], rayon=p[6], braquage=p[7], SC=p[8], R=p[9], zeta=p[10], n=p[16] or 1)
            m2 = re.search(r'name\s*:\s*([^#]+)', v, re.I)
            if m2: q['nom'] = m2.group(1).strip()
            (s.roues if int(p[0]) == 1 else s.frottements).append(q)
        s.corrige = n('CONTACT_POINTS', 'spring_exponential_fix', 0) >= 1
        if n('CONTACT_POINTS', 'set_max_compression', 0) >= 1:
            for r in s.roues: r['R'] = r['R'] / r['SC'] if r['SC'] else 1
        s.toe = systemes.num('BRAKES', 'toe_brakes_scale', 1) if systemes else 1.0
        s._sol = None

    # ---- centrage
    def cg(s, W):
        """centrage : masse a vide, chargement et carburant du cfg, puis complement reparti autour de 25 % de corde [E]"""
        m = [(s.Wvide, s.cgvide[0])]
        for k, v in s.vol.d.get('weight_and_balance', {}).items():
            if k.startswith('station_load.'):
                p = nombres(v)
                if p and p[0] > 0: m.append((p[0], p[1]))
        P = sum(a for a, _ in m); reste = W - P
        zc = [float(x) for v in s.vol.d.get('fuel_system', {}).values() for mm in [re.search(r'#Position:([^#]*)', v, re.I)] if mm and '#capacity' in v.lower() for x in mm.group(1).split(',')[:1]]
        zf = sum(zc) / len(zc) if zc else s.zfoyer
        if reste > 0: m.append((reste, zf))
        return sum(a * z for a, z in m) / sum(a for a, _ in m)

    def pct(s, z): return 25 + (s.zfoyer - z) / s.corde * 100

    # ---- portance et trainee
    def cl(s, al, v=0):
        c = interp(al, s.tCL)
        if v and v < len(s.volets):
            f = s.volets[v]; x = min(max(al / s.adec, 0), 1); c += f['dcl'] * (f['part'] + (1 - f['part']) * x)      # [D] valeur 8 du cran
        return c

    def clmax(s, v=0): return s.cl(s.adec, v) * s.h['cl_fact']

    def alpha(s, cl, v=0):
        if cl >= s.cl(s.adec, v): return s.adec
        return dicho(lambda a: s.cl(a, v) - cl, -0.35, s.adec)

    def phi(s, hsol):
        """facteur de trainee induite pres du sol (McCormick) [E] : MSFS ne publie pas sa loi de hauteur"""
        x = (16 * max(hsol, 0) / s.b) ** 2; return x / (1 + x)

    def sol_portance(s, M, hsol): return 1 + (interp(M, s.tSol) - 1) * (1 - s.phi(hsol)) if s.tSol else 1.0

    def cd(s, cl, M=0.0, v=0, train=0, hsol=None):
        f = s.volets[v] if v < len(s.volets) else dict(angle=0, dcd=0); r = f['angle'] / s.angmax
        K, c0 = s.K0 + (s.Kf - s.K0) * r, s.CL0 + (s.CL0f - s.CL0) * r          # crans intermediaires : interpolation [E]
        K *= s.phi(hsol) if hsol is not None else 1
        return (s.CD0 + K * (cl - c0) ** 2 + f['dcd'] + (s.CDtrain if train else 0) + interp(M, s.tM)) * s.h['cd_fact']

    # ---- groupe motopropulseur
    def n1_max(s):
        t = s.mot.txt('TURBINEENGINEDATA', 'corrected_commanded_Ne_table')
        if t and '::' in t:
            try:
                g, d = t.split('::'); ax = [nombres(x) for x in g.split(':')]; rang = nombres(d.split(':')[0])
                return interp(1.0, sorted(zip(ax[2], rang)))
            except Exception: pass
        return s.mot.num('TURBINEENGINEDATA', 'high_n1', 100)

    def couple(s, rho, tr=None, n1=None):
        """couple disponible (lb.ft) : produit des tables, borne par torque_automatic_limit [D]"""
        c = s.Cmax * interp(n1 if n1 else s.n1_max(), s.tN1) * s.pscal
        if s.tDens: c *= interp(rho, s.tDens)
        if s.tTr: c *= interp(tr or s.tr, s.tTr)
        return min(c, s.Clim)

    def puissance(s, rho, part=1.0): return s.couple(rho) * part * s.tr * 2 * math.pi / 60      # lb.ft/s

    def poussee(s, P, V, rho):
        """poussee d'un disque ideal, P = T (V + w) et T = 2 rho A (V + w) w, multipliee par un rendement cale sur le manuel [E]"""
        if P <= 0: return 0.0
        k = 2 * rho * s.Adisque; w = dicho(lambda w: k * (V + w) ** 2 * w - P, 0, 500, 50)
        n = s.tr / 60; J = V / (n * s.D); CP = P / (rho * n ** 3 * s.D ** 5)
        r = s.h['rendement'] - max(0, 1 - J / .9) * s.h['chute_arret'] * (CP / .25) ** s.h['chute_puissance']
        return k * (V + w) * w * max(r, .2) * s.tscal

    def pale(s, beta, tr, V, rho, N=24):
        """helice moderne : element de pale et quantite de mouvement avec les cles prop_mod_* ; la formule du jeu n'est pas publiee [E]
        rend la poussee (lb) et le couple absorbe (lb.ft) pour un calage (degres) et un regime (tr/min)
        faux en inversion des que l'avion avance (la theorie du disque ne s'y applique plus) : ne lire l'inversion qu'a l'arret"""
        m, P = s.mot.num, 'PROPELLER'; B, AR, a = m(P, 'propeller_blades', 4), m(P, 'prop_mod_aspect_ratio', 6), m(P, 'prop_mod_lift_slope_cf', 3.1)
        d0, cd0, ki, xd = m(P, 'prop_mod_aoa_lift_delta_deg', 6) * DEG, m(P, 'prop_mod_zero_lift_drag_cf', .01), m(P, 'prop_mod_lift_efficiency_cf', .5), m(P, 'prop_mod_beta_def_at_ratio', .75)
        R = s.D / 2; c = R / AR; Om = tr * 2 * math.pi / 60; T = Q = 0.0; dx = .82 / N
        for i in range(N):
            x = .18 + (i + .5) * dx; r = x * R; b = math.atan(math.tan(beta * DEG) * xd / x)                    # vrillage optimal pour ce calage [D]
            F = 2 / math.pi * math.acos(min(1, math.exp(-B / 2 * (1 - x) / max(x * math.sin(max(abs(b), .05)), .02))))
            def f(w):
                U = V + w; ph = math.atan2(U, Om * r); cl = max(min(a * (b - ph + d0), 1.5), -1.0); cd = cd0 + ki * cl * cl / (math.pi * AR); q = .5 * rho * (U * U + (Om * r) ** 2) * c * B * dx * R
                return q * (cl * math.cos(ph) - cd * math.sin(ph)), q * (cl * math.sin(ph) + cd * math.cos(ph)) * r
            t, q = f(dicho(lambda w: f(w)[0] - 4 * math.pi * rho * r * F * abs(V + w) * w * dx * R, -120, 300, 36)); T += t; Q += q
        return T * s.tscal, Q

    def pale_regulee(s, V, rho, C):
        b = dicho(lambda b: s.pale(b, s.tr, V, rho)[1] - C, 5, 70, 26); return b, s.pale(b, s.tr, V, rho)[0]

    def ralenti(s, beta, V=0.0, rho=RHO0, n1=None):
        """regime ou le couple absorbe egale le couple de la turbine au ralenti (prop_mod_use_absorbed_torque = 1) [E]"""
        n1 = n1 or s.mot.num('TURBINEENGINEDATA', 'high_idle_n1', 58.5)
        n = dicho(lambda n: s.pale(beta, n, V, rho)[1] - s.couple(rho, n, n1), 200, 2100, 28); return (n,) + s.pale(beta, n, V, rho)

    # ---- vol stabilise
    def forces(s, W, V, h, disa, v, train, part=1.0, gam=0.0, hsol=None):
        rho, a, _ = atm(h, disa); q = .5 * rho * V * V; M = V / a
        T = s.poussee(s.puissance(rho, part), V, rho) if part > 0 else 0.0
        al = 0.0
        for _ in range(4):
            cl = max((W * math.cos(gam) - T * math.sin(al + s.i_t)) / (q * s.S), 1e-3); al = s.alpha(cl, v)
        cd = s.cd(cl, M, v, train, hsol)
        return dict(T=T, D=q * s.S * cd, cl=cl, cd=cd, alpha=al, M=M, q=q, rho=rho)

    def montee(s, W, h, cas, disa=0, v=0, train=0, part=1.0):
        V = tas_cas(cas, h, disa); gam = 0.0
        for _ in range(6):
            f = s.forces(W, V, h, disa, v, train, part, gam)
            M = f['M']; psi = ((1 + .2 * M * M) ** 3.5 - 1) / (.7 * M * M * (1 + .2 * M * M) ** 2.5)
            AF = .7 * M * M * (psi - .190263)                                    # vitesse corrigee constante
            sg = (f['T'] * math.cos(f['alpha'] + s.i_t) - f['D']) / W / (1 + AF); gam = math.asin(max(min(sg, .9), -.9))
        f.update(vario=V * math.sin(gam) * 60, pente=math.tan(gam) * 100, ktas=V / KT); return f

    def meilleure_montee(s, W, h, disa=0, v=0, train=0):
        vs = s.vs(W, v); xs = [vs * 1.1 + i for i in range(0, 110)]
        r = [(s.montee(W, h, x, disa, v, train), x) for x in xs]
        a = max(r, key=lambda t: t[0]['vario']); b = max(r, key=lambda t: t[0]['pente'])
        return dict(vy=a[1], vario=a[0]['vario'], vx=b[1], pente=b[0]['pente'])

    def temps_montee(s, W, h1, cas, disa=0):
        t = x = 0.0; h = 0.0; dh = 500.0
        while h < h1 - 1:
            f = s.montee(W, h + dh / 2, cas, disa); vz = f['vario'] / 60
            if vz <= 0.5: return dict(secondes=float('inf'), nm=float('inf'))
            t += dh / vz; x += dh / vz * math.sqrt(max((f['ktas'] * KT) ** 2 - vz ** 2, 0)); h += dh
        return dict(secondes=t, nm=x / 6076.1)

    def croisiere(s, W, h, disa=0, part=1.0, v=0, train=0):
        a = atm(h, disa)[1]; bal = lambda V: (lambda f: f['T'] - f['D'])(s.forces(W, V, h, disa, v, train, part))
        Vb = tas_cas(s.vs(W, v) * 1.35, h, disa); Vh = Vb
        if bal(Vb) <= 0: return None
        while bal(Vh) > 0 and Vh < 1200: Vh *= 1.05
        V = dicho(bal, Vb, Vh, 40); f = s.forces(W, V, h, disa, v, train, part)
        f.update(ktas=V / KT, kcas=cas_mach(V / a, h), finesse=f['cl'] / f['cd'], couple=s.couple(f['rho']) / s.Cmax * 100 * part); return f

    def couple_palier(s, W, h, cas, disa=0, v=0, train=0):
        """couple (pour cent) qui tient le palier a la vitesse donnee"""
        V = tas_cas(cas, h, disa); rho = atm(h, disa)[0]; P100 = s.Cmax * s.tr * 2 * math.pi / 60
        def bal(p):
            f = s.forces(W, V, h, disa, v, train, 0); return s.poussee(p * P100, V, rho) - f['D']
        return dicho(bal, 0.0, 1.6, 40) * 100

    def vs(s, W, v=0, n=1.0): return math.sqrt(2 * n * W / (RHO0 * s.S * s.clmax(v))) / KT       # noeuds, vitesse equivalente

    def plane(s, W, h, cas=None, v=0, train=0, helice=True):
        def fin(c):
            V = tas_cas(c, h); f = s.forces(W, V, h, 0, v, train, 0.0); return f['cl'] / (f['cd'] + (s.h['trainee_drapeau'] * s.h['cd_fact'] if helice else 0)), V
        if cas is None: cas = max([s.vs(W, v) * 1.05 + i * .5 for i in range(200)], key=lambda c: fin(c)[0])
        f, V = fin(cas); return dict(kias=cas, finesse=f, vario=-V * math.sin(math.atan(1 / f)) * 60, nm_10000ft=f * 10000 / 6076.1)

    # ---- decollage et atterrissage
    def h_aile(s):
        g = s.vol.num; return s.sol(s.Wbrut)['hauteur_ref'] + g('AIRPLANE_GEOMETRY', 'wing_pos_apex_vert') + math.tan(g('AIRPLANE_GEOMETRY', 'wing_dihedral') * DEG) * .225 * s.b

    def decollage(s, W, h, vr, v50, disa=0, v=1, mu=None, simple=None):
        """simple : (poussee constante, sans air) pour les controles"""
        mu = s.h['mu_roulement'] if mu is None else mu
        rho, a, _ = atm(h, disa); P = s.puissance(rho); al = 0 if simple else s.sol(W)['assiette'] * DEG; hs = 0 if simple else s.h_aile()
        V = x = t = 0.0; dt = .02; Vr = tas_cas(vr, h, disa); i = 0; T0 = None; amax = s.adec - 2 * DEG; xr = None
        while t < 200:
            if simple: T = simple
            elif T0 is None or i % 10 == 0: T = T0 = s.poussee(P, V, rho)
            i += 1
            q = .5 * rho * V * V; M = V / a
            CL = 0 if simple else s.cl(al, v) * s.sol_portance(M, hs)
            N = W - q * s.S * CL - (0 if simple else T * math.sin(al + s.i_t))
            if V >= Vr:
                if xr is None: xr = x
                if simple: break
                al = min(al + s.h['taux_rotation'] * DEG * dt, amax)
            if N <= 0: break
            D = 0 if simple else q * s.S * s.cd(CL, M, v, 1, hs)
            acc = G / W * ((T if simple else T * math.cos(al + s.i_t)) - D - mu * N)
            if V <= 0 and acc <= 0: return dict(roulage=float('inf'), d50=float('inf'), vlof=0, duree=float('inf'))
            V += acc * dt; x += V * dt; t += dt
        if simple: return dict(roulage=x, duree=t)
        V2 = max(tas_cas(v50, h, disa), V); f = s.forces(W, (V + V2) / 2, h, disa, v, 1, 1.0)
        en = W * (50 + (V2 ** 2 - V ** 2) / (2 * G)) / max(f['T'] - f['D'], 1); arc = math.sqrt(2 * 50 * V2 ** 2 / (G * .2))      # energie, puis arrondi a 1,2 g [E]
        air = math.hypot(en, arc)
        return dict(roulage=x, d50=x + air, vlof=cas_mach(V / a, h), duree=t, alpha_envol=al / DEG)

    def mu_frein(s, V): return min(s.h['frein_base'] * s.toe, 1.0 - .1 * min(V / 150, 1))             # frottement statique du pneu : 1,0 puis 0,9 [D]

    def tenue_freins(s, W, pedale=1.0):
        """poussee (lb) que les freins serres retiennent a l'arret ; la poussee charge la roue avant et soulage les roues freinees [E]"""
        r = s.sol(W); za, zr = max(q['z'] for q in s.roues), min(q['z'] for q in s.roues); L = za - zr; m0 = s.h['mu_roulement']
        mu = min(s.h['frein_base'] * s.toe * pedale * s.h['renfort_frein'], s.h['plafond_pneu'])
        return (mu * W * (za - r['zcg']) + m0 * W * (r['zcg'] - zr)) / (L + (mu - m0) * r['hauteur_ref'])

    def atterrissage(s, W, h, vapp, vtd, disa=0, v=2, pedale=1.0, simple=None):
        rho, a, _ = atm(h, disa); Va, V = tas_cas(vapp, h, disa), tas_cas(vtd, h, disa)
        air = 0.0
        if not simple:
            f = s.forces(W, (Va + V) / 2, h, disa, v, 1, 0.0); air = W * (50 + (Va ** 2 - V ** 2) / (2 * G)) / f['D']
        x = t = 0.0; dt = .02; acc = 0.0
        if not simple:
            so = s.sol(W); al, hs, hcg, zc = so['assiette'] * DEG, s.h_aile(), so['hauteur_cg'], s.cg(W)
            av = max(s.roues, key=lambda r: r['z']); ar = min(s.roues, key=lambda r: r['z']); emp = av['z'] - ar['z']
        while V > 0 and t < 300:
            q = .5 * rho * V * V; M = V / a
            if simple: F = simple * W
            else:
                CL = s.cl(al, v) * s.sol_portance(M, hs); N = max(W - q * s.S * CL, 0)
                Nav = min(max((N * (zc - ar['z']) - W / G * acc * hcg) / emp, 0), N)
                mf = max(s.mu_frein(V) * pedale, s.h['mu_roulement']) if t >= s.h['delai_frein'] else s.h['mu_roulement']
                F = q * s.S * s.cd(CL, M, v, 1, hs) + mf * (N - Nav) + s.h['mu_roulement'] * Nav
            acc = -G / W * F; V += acc * dt; x += max(V, 0) * dt; t += dt
        return dict(roulage=x, d50=x + air, duree=t)

    # ---- train au sol
    def ressorts(s):
        """charge statique par roue a la masse brute maximale et au centrage a vide [D], raideur k0 = W / ecrasement statique"""
        if not s.roues: return []
        zc = s.cgvide[0]; av = [r for r in s.roues if r['z'] > zc]; ar = [r for r in s.roues if r['z'] <= zc]
        if not av or not ar: return []
        za, zr = sum(r['z'] for r in av) / len(av), sum(r['z'] for r in ar) / len(ar)
        for r in av: r['W'] = s.Wbrut * (zc - zr) / (za - zr) / len(av)
        for r in ar: r['W'] = s.Wbrut * (za - zc) / (za - zr) / len(ar)
        for r in s.roues: r['k0'] = r['W'] / r['SC']; r['xm'] = r['SC'] * r['R']; r['c'] = 2 * r['zeta'] * math.sqrt(r['k0'] * r['W'] / G)      # [E] pour c
        return s.roues

    def effort(s, r, x):
        """effort d'un amortisseur (lb) pour un ecrasement x (ft) ; au-dela de la butee l'effort n'augmente plus [D]"""
        x = min(max(x, 0), r['xm']); n = r['n']
        if x == 0: return 0.0
        if n == 1: return r['k0'] * x
        if s.corrige:
            R = (r['R'] + (1 - r['R']) / n) / r['SC'] ** (n - 1); return r['k0'] * x * (1 / n + (R * x ** (n - 1) - 1 / n) * x / r['xm'])
        xb = x / r['xm']; k1 = r['k0'] * n * r['R'] / (1 + (n - 1) / r['R'] ** (n - 1)); return k1 * x * (xb + (n - 1) * xb ** n) / n

    def sol(s, W):
        if s._sol and s._sol[0] == W: return s._sol[1]
        R = s.ressorts(); zc = s.cg(W)
        def bilan(H, th):
            F = [s.effort(r, -(H + r['y'] + (r['z'] - zc) * th)) for r in R]
            return sum(F) - W, sum(f * (r['z'] - zc) for f, r in zip(F, R)), F
        def hauteur(th): return dicho(lambda H: bilan(H, th)[0], 0, 20, 50)
        th = dicho(lambda t: bilan(hauteur(t), t)[1], -.12, .12, 50); H = hauteur(th); F = bilan(H, th)[2]
        o = dict(masse=W, zcg=zc, cg_pct=s.pct(zc), assiette=th / DEG, hauteur_cg=H + s.cgvide[2], hauteur_ref=H, roues=[])
        for r, f in zip(R, F):
            x = -(H + r['y'] + (r['z'] - zc) * th); k = (s.effort(r, x + 1e-4) - s.effort(r, x - 1e-4)) / 2e-4
            o['roues'].append(dict(nom=r['nom'], charge=f, part=f / W * 100, ecrasement_in=x * 12, course_in=r['xm'] * 12, course_pct=x / r['xm'] * 100, reste_in=(r['xm'] - x) * 12, raideur=k, effort_butee=s.effort(r, r['xm'])))
        o['charge_avant'] = sum(q['part'] for q, r in zip(o['roues'], R) if r['z'] > zc)
        kz = sum(q['raideur'] for q in o['roues']); o['pompage_hz'] = math.sqrt(kz * G / W) / 2 / math.pi
        c = sum(r['c'] for r in R); o['pompage_amorti'] = c / 2 / math.sqrt(kz * W / G)
        for nom, am in (('choc_butee_sans_amorti', 0), ('choc_butee_avec_amorti', 1)): o[nom] = s.choc(W, am)
        s._sol = (W, o); return o

    def choc(s, W, am):
        """vitesse verticale (ft/min) qui met les roues principales en butee, portance = poids au toucher [E]"""
        R = [r for r in s.ressorts() if r['z'] <= s.cgvide[0]]; m = W / G
        def pic(v):
            x = 0.0; dt = .0005
            for _ in range(4000):
                v += -sum(s.effort(r, x) + am * r['c'] * v for r in R) / m * dt; x += v * dt
                if v <= 0: break
            return x
        return dicho(lambda v: pic(v) - R[0]['xm'], .05, 40, 40) * 60

    def virage(s, braquage=None):
        av = max(s.roues, key=lambda r: r['z']); ar = min(s.roues, key=lambda r: r['z']); d = (braquage or av['braquage']) * DEG
        L = av['z'] - ar['z']; R = L / math.tan(d); voie = max(abs(r['x']) for r in s.roues); dz = 0.5
        return dict(braquage=d / DEG, empattement=L, rayon_axe_m=R * .3048, roue_ext_m=(R + voie) * .3048, roue_int_m=(R - voie) * .3048, diametre_saumons_m=2 * math.hypot(R + s.b / 2, dz) * .3048)

    # ---- equilibre en tangage, stabilites (ordres de grandeur [E])
    def profondeur(s, W, cas, v=0, train=0, h=0, zc=None, part=0.0, defl=None):
        """angle equivalent d'empennage (degres, cabrer +) pour l'equilibre, et butee disponible"""
        g, a, t = 'AIRPLANE_GEOMETRY', 'AERODYNAMICS', 'FLIGHT_TUNING'; n = s.vol.num
        zc = s.cg(W) if zc is None else zc; defl = s.h['deflexion'] if defl is None else defl
        St = n(g, 'htail_area') + n(g, 'elevator_area'); at = n(a, 'elevator_lift_coef', 5) * n(t, 'elevator_effectiveness', 1); zt = n(g, 'htail_pos_lon')
        f = s.forces(W, tas_cas(cas, h), h, 0, v, train, part); q = f['q']
        Mt = f['T'] * math.sin(s.i_t) * (s.zmot - zc)
        if v and v < len(s.volets): fl = s.volets[v]; Mt += q * s.S * fl['dcl'] * (fl['part'] + (1 - fl['part']) * min(max(f['alpha'] / s.adec, 0), 1)) * fl['avance']      # recul de portance des volets, valeur 7 du cran [D]
        Lt = (W * (s.zfoyer - zc) + Mt) / (s.zfoyer - zt)
        eps = defl * 2 * f['cl'] / (math.pi * s.AR); d = Lt / (q * St * at) - (f['alpha'] - eps) - n(g, 'htail_incidence') * DEG
        el = interp(q, s.vol.table(g, 'elevator_elasticity_table')) or 1
        return dict(angle=-d / DEG, butee=n(g, 'elevator_up_limit') * el * n(t, 'elevator_maxangle_scalar', 1), butee_piquer=n(g, 'elevator_down_limit') * el * n(t, 'elevator_maxangle_scalar', 1),
                    compensateur=n(g, 'elevator_trim_up_limit', n(g, 'elevator_trim_limit')) * el * n(t, 'elevator_trim_effectiveness', 1), alpha=f['alpha'] / DEG, cl=f['cl'])

    def inertie(s, W):
        """inerties chargees : vide + charges et carburant ponctuels du cfg (complement dans les reservoirs)"""
        zc = s.cg(W); Iy, Ix, Iz = s.I0; mv = s.Wvide / G; dz = s.cgvide[0] - zc; Iy += mv * dz * dz; Iz += mv * dz * dz; P = s.Wvide
        for k, v in s.vol.d.get('weight_and_balance', {}).items():
            if k.startswith('station_load.'):
                p = nombres(v)
                if p and p[0] > 0: m = p[0] / G; P += p[0]; d = p[1] - zc; Iy += m * (d * d + p[3] ** 2); Iz += m * (d * d + p[2] ** 2); Ix += m * (p[2] ** 2 + p[3] ** 2)
        res = [[float(x) for x in mm.group(1).split(',')] for v in s.vol.d.get('fuel_system', {}).values() for mm in [re.search(r'#Position:([^#]*)', v, re.I)] if mm and '#capacity' in v.lower()]
        for p in res:
            m = max(W - P, 0) / len(res) / G; d = p[0] - zc; Iy += m * d * d; Iz += m * (d * d + p[1] ** 2); Ix += m * p[1] ** 2
        return Iy, Ix, Iz

    def modes(s, W, cas, v=0, h=0):
        """mouvements propres en approximations de Bryan, avec les surfaces des cfg [E]"""
        g, a, t = 'AIRPLANE_GEOMETRY', 'AERODYNAMICS', 'FLIGHT_TUNING'; n = s.vol.num
        V = tas_cas(cas, h); rho = atm(h)[0]; q = .5 * rho * V * V; zc = s.cg(W); Iy, Ix, Iz = s.inertie(W); m = W / G
        al = s.alpha(W / (q * s.S), v); pente = (s.cl(al + .01, v) - s.cl(al - .01, v)) / .02
        St = n(g, 'htail_area') + n(g, 'elevator_area'); at = n(a, 'elevator_lift_coef', 5) * n(t, 'elevator_effectiveness', 1); lt = zc - n(g, 'htail_pos_lon')
        r = St / s.S * at; de = s.h['deflexion'] * 2 * pente / (math.pi * s.AR); aw = pente - r * (1 - de)
        Cma = aw * (s.zfoyer - zc) / s.corde - r * lt / s.corde * (1 - de); marge = -Cma / pente * 100
        Mq = -q * s.S * r * lt * lt / V / Iy; Ma = q * s.S * s.corde * Cma / Iy; Za = -q * s.S * pente / m
        w2 = -Ma + Mq * Za / V; wn = math.sqrt(max(w2, 1e-6)); ze = -(Mq + Za / V) / 2 / wn
        # lacet : surface de derive comptee deux fois par le simulateur (forum 18368 et 18692) [O]
        Sv = (n(g, 'vtail_area') + n(g, 'rudder_area')) * 2; av = n(a, 'rudder_lift_coef', 5) * n(t, 'rudder_effectiveness', 1); lv = zc - n(g, 'vtail_pos_lon')
        Nb = q * Sv * av * lv; Yb = -q * Sv * av; Nr = -Nb * lv / V; wd = math.sqrt(Nb / Iz); zd = -(Nr / Iz + Yb / m / V) / 2 / wd
        lam = (2 * s.S / s.b - n(g, 'wing_root_chord')) / n(g, 'wing_root_chord') if n(g, 'wing_root_chord') else .6; lam = max(lam, .2); ap = lambda k: -(k * Mq + Za / V) / 2 / math.sqrt(max(-Ma + k * Mq * Za / V, 1e-6)); al_ = lambda k: -(k * Nr / Iz + Yb / m / V) / 2 / wd
        facteur = lambda f, but: dicho(lambda k: f(k) - but, .2, 12, 40)
        Clp = pente / 12 * (1 + 3 * lam) / (1 + lam); tau = Ix * 2 * V / (Clp * q * s.S * s.b ** 2)
        return dict(marge_statique=marge, court_periode=2 * math.pi / (wn * math.sqrt(1 - ze * ze)) if ze < 1 else float('inf'), court_amorti=ze, lacet_periode=2 * math.pi / wd, lacet_amorti=zd, roulis_tau=tau, facteur_tangage=facteur(ap, .6), facteur_lacet=facteur(al_, .16), inerties=(Iy, Ix, Iz), phugoide=math.pi * math.sqrt(2) * V / G,
                    girations=(2 * math.sqrt(s.I0[0] * G / s.Wvide) / (n(g, 'fuselage_length') or 1), 2 * math.sqrt(s.I0[1] * G / s.Wvide) / s.b, 2 * math.sqrt(s.I0[2] * G / s.Wvide) / s.b))

    def roulis(s):
        """volant a fond : coefficient de roulis et amortissement, par tranches independantes puis par ligne portante [E]
        rend [(Cl a fond, Clp, pb/2V)] ; la facon dont le jeu calcule l'aileron n'est pas publiee"""
        g = 'AIRPLANE_GEOMETRY'; n = s.vol.num; cr = n(g, 'wing_root_chord'); ct = 2 * s.S / s.b - cr; h = s.b / 2; pa = n(g, 'aileron_span_outboard', .25) or .25
        ca = n(g, 'aileron_area') / 2 / (pa * h); d = (n(g, 'aileron_up_limit') + n(g, 'aileron_down_limit')) / 2 * DEG * n('FLIGHT_TUNING', 'aileron_effectiveness', 1)
        corde = lambda y: cr + (ct - cr) * y / h
        def tau(E): u = math.acos(1 - 2 * (1 - min(E, .6))); return (1 - (u - math.sin(u)) / math.pi) * .8          # profil mince, 20 % perdus par la viscosite
        ail = lambda y: tau(ca / corde(y)) if y > h * (1 - pa) else 0.0
        pente = (s.cl(.11) - s.cl(.09)) / .02; N = 400; Cd = Cp = 0.0
        for i in range(N): y = (i + .5) / N * h; k = 2 * pente * corde(y) * y * h / N / (s.S * s.b); Cd += k * ail(y); Cp += k * y / h
        M = 12
        def portante(al):
            A, B = [], []
            for j in range(1, M + 1):
                th = j * math.pi / 2 / (M + .5); y = math.cos(th) * h; mu = 6.0 * corde(y) / 4 / s.b; A.append([math.sin(2 * k * th) * (2 * k * mu + math.sin(th)) for k in range(1, M + 1)]); B.append(mu * al(y) * math.sin(th))
            for i in range(M):
                q = max(range(i, M), key=lambda r: abs(A[r][i])); A[i], A[q] = A[q], A[i]; B[i], B[q] = B[q], B[i]
                for r in range(i + 1, M):
                    f = A[r][i] / A[i][i]; B[r] -= f * B[i]; A[r] = [u - f * w for u, w in zip(A[r], A[i])]
            x = [0.0] * M
            for i in range(M - 1, -1, -1): x[i] = (B[i] - sum(A[i][k] * x[k] for k in range(i + 1, M))) / A[i][i]
            return math.pi * s.AR / 4 * x[0]
        return [(a * d, -b, a * d / b) for a, b in ((Cd, Cp), (portante(ail), portante(lambda y: y / h)))]

    def taux_roulis(s, cas, h=0):
        V = tas_cas(cas, h); q = .5 * atm(h)[0] * V * V; el = interp(q, s.vol.table('AIRPLANE_GEOMETRY', 'aileron_elasticity_table')) or 1
        return [x[2] * el * 2 * V / s.b / DEG for x in s.roulis()]

    def couple_moteur(s, W, cas, h=0, part=1.0, v=0):
        """effets du moteur : roulis du couple, lacet de l'axe incline, calage fixe de direction [E]"""
        g, a, t = 'AIRPLANE_GEOMETRY', 'AERODYNAMICS', 'FLIGHT_TUNING'; n = s.vol.num
        rho = atm(h)[0]; V = tas_cas(cas, h); q = .5 * rho * V * V; T = s.poussee(s.puissance(rho, part), V, rho); C = s.couple(rho) * part * n(t, 'torque_on_roll', 1); zc = s.cg(W)
        Sv = (n(g, 'vtail_area') + n(g, 'rudder_area')) * 2; av = n(a, 'rudder_lift_coef', 5) * n(t, 'rudder_effectiveness', 1); lv = zc - n(g, 'vtail_pos_lon')
        N = T * math.sin(s.i_l) * (s.zmot - zc)
        return dict(poussee=T, couple=C, cl_roulis=C / (q * s.S * s.b), portance_dissymetrique=C / (s.b / 4 * 2), lacet_axe=N, direction_axe=N / (q * Sv * av * lv) / DEG, direction_calee=.45 * n(t, 'rudder_engine_wash_on_roll', 1))

    def alarme(s, W, v=0, part=.7):
        """avertisseur : 70 % de l'incidence de decrochage, ou on_limit si stall_protection = 1 (forum 3881 [O] et page flight_model.cfg [D])"""
        if s.vol.num('STALL PROTECTION', 'stall_protection', 0) >= 1 and s.vol.num('STALL PROTECTION', 'on_limit', 0) > 0: part = min(s.vol.num('STALL PROTECTION', 'on_limit') * DEG / s.adec, 1)
        c = s.cl(part * s.adec, v); vs = s.vs(W, v); va = vs * math.sqrt(s.cl(s.adec, v) / c); return dict(incidence=part * s.adec / DEG, vitesse=va, avance=va - vs)


# ------------------------------------------------------------------ mise en forme
def fmt(x, n=0): return ('%.*f' % (n, x)).replace('.', ',') if x == x and abs(x) < 1e9 else 'impossible'


def bilan(av, W, h, disa, cfg, train):
    o = []; p = o.append; v = cfg
    p(f'MASSE {fmt(W)} lb   ALTITUDE {fmt(h)} ft   ECART ISA {disa:+.0f} K   CONFIGURATION {JOLI.get(v, v)}{", train sorti" if train else ""}')
    p(f'  centrage calcule : {fmt(av.cg(W), 2)} ft, soit {fmt(av.pct(av.cg(W)), 1)} % de la corde')
    p('DECROCHAGE (noeuds, ralenti, 1 g)')
    for i in range(len(av.volets)):
        al = av.alarme(W, i); p(f'  {JOLI.get(i, i):<11} {fmt(av.vs(W, i), 1):>6}   CL max {fmt(av.clmax(i), 2)}   avertisseur a {fmt(al["vitesse"], 1)} ({fmt(al["incidence"], 1)} degres), soit {fmt(al["avance"], 1)} kt avant')
    p(f'  a 60 degres d inclinaison, lisse : {fmt(av.vs(W, 0, 2), 1)}')
    p(f'POLAIRE {JOLI.get(v, v)}{", train sorti" if train else ""}   (Cx0 {fmt(av.CD0, 4)}, K lisse {fmt(av.K0, 4)}, K pleins volets {fmt(av.Kf, 4)})')
    p('   kt      CL     CD     finesse  incidence  trainee lb  couple de palier')
    vs = av.vs(W, v)
    for c in (70, 80, 90, 100, 110, 120, 140, 160, 180, 200, 230, 266):
        if c < vs * 1.03 or c > (av.volets[v]['vlim'] or 999): continue
        f = av.forces(W, tas_cas(c, h, disa), h, disa, v, train, 0); tq = av.couple_palier(W, h, c, disa, v, train)
        p(f'  {c:>4} {fmt(f["cl"], 3):>8} {fmt(f["cd"], 4):>7} {fmt(f["cl"] / f["cd"], 1):>8} {fmt(f["alpha"] / DEG, 1):>9} {fmt(f["D"]):>11} {fmt(tq) if tq < 159 else "plus de 159":>12} %')
    m = av.meilleure_montee(W, h, disa, v, train); p('MONTEE a plein couple')
    p(f'  meilleur vario {fmt(m["vario"])} ft/min a {fmt(m["vy"])} kt   meilleure pente {fmt(m["pente"], 1)} % a {fmt(m["vx"])} kt')
    if v == 0:
        for c in (124, 170): p(f'  a {c} kt : {fmt(av.montee(W, h, c, disa, v, train)["vario"])} ft/min')
        f = av.temps_montee(W, 28000, 124, disa); p(f'  du niveau de la mer a 28000 ft a 124 kt : {fmt(f["secondes"] / 60, 1)} min, {fmt(f["nm"])} NM')
    c = av.croisiere(W, h, disa, 1.0, v, train); p('PALIER a plein couple')
    p(f'  {fmt(c["ktas"])} kt vrais, {fmt(c["kcas"])} kt corriges, Mach {fmt(c["M"], 3)}, finesse {fmt(c["finesse"], 1)}, couple {fmt(c["couple"])} %' if c else '  pas de palier possible')
    if h < 27000 and v == 0:
        c = av.croisiere(W, 28000, disa); p(f'  a 28000 ft : {fmt(c["ktas"])} kt vrais, {fmt(c["kcas"])} kt corriges, couple {fmt(c["couple"])} %')
    p('PLANE, helice en drapeau (sa trainee est une estimation)')
    f, d = av.plane(W, h, None, v, train), av.plane(W, h, 120, v, train); g = av.plane(W, h, 120, v, train, False); p(f'  finesse maximale {fmt(f["finesse"], 1)} a {fmt(f["kias"])} kt ({fmt(f["vario"])} ft/min) ; a 120 kt : {fmt(d["finesse"], 1)} ({fmt(d["vario"])} ft/min, {fmt(d["nm_10000ft"])} NM pour 10000 ft) ; cellule seule a 120 kt : {fmt(g["finesse"], 1)}')
    p('DECOLLAGE volets TO, piste seche')
    vr = av.vs(W, 1) * 1.19; f = av.decollage(W, h, vr, vr * 1.1, disa); p(f'  rotation {fmt(vr)} kt : roulage {fmt(f["roulage"])} ft, 50 ft en {fmt(f["d50"])} ft, envol a {fmt(f["vlof"])} kt')
    p('ATTERRISSAGE volets LDG, freinage a fond, sans inversion')
    va = av.vs(W, 2) * 1.32; f = av.atterrissage(W, h, va, va * .92, disa); p(f'  approche {fmt(va)} kt : roulage {fmt(f["roulage"])} ft, 50 ft en {fmt(f["d50"])} ft (toe_brakes_scale {av.toe:g})')
    return o


def bilan_sol(av, W):
    o = []; p = o.append; r = av.sol(W)
    p(f'TRAIN AU SOL a {fmt(W)} lb, centrage {fmt(r["cg_pct"], 1)} %')
    p(f'  assiette {fmt(r["assiette"], 2)} degre, axe de l helice a {fmt(r["hauteur_ref"], 3)} ft du sol au droit du centre de gravite, {fmt(r["charge_avant"], 1)} % du poids sur la roue avant')
    for q in r['roues']: p(f'  {q["nom"]:<12} charge {fmt(q["charge"]):>5} lb   ecrasement {fmt(q["ecrasement_in"], 2)} in sur {fmt(q["course_in"], 2)} ({fmt(q["course_pct"])} %)   reste {fmt(q["reste_in"], 2)} in   effort en butee {fmt(q["effort_butee"])} lb')
    p(f'  pompage {fmt(r["pompage_hz"], 1)} Hz, amorti {fmt(r["pompage_amorti"], 2)} ; butee des roues principales atteinte a {fmt(r["choc_butee_sans_amorti"])} ft/min sans amortisseur, {fmt(r["choc_butee_avec_amorti"])} ft/min avec')
    v = av.virage(); p(f'  braquage {fmt(v["braquage"])} degres : demi-tour en {fmt(v["diametre_saumons_m"], 1)} m entre saumons, axe a {fmt(v["rayon_axe_m"], 1)} m du centre (geometrie seule ; en roulant le pneu avant glisse et le cercle s agrandit)')
    T = [av.poussee(av.puissance(RHO0), 0, RHO0)] + ([av.pale_regulee(0, RHO0, av.couple(RHO0))[1]] if av.mot.num('PROPELLER', 'prop_mod_version', 0) >= 1 else [])
    p(f'  freins serres a l arret : ils retiennent {fmt(av.tenue_freins(W))} lb ; poussee a plein couple {" a ".join(fmt(x) for x in sorted(T))} lb selon le modele d helice (manuel, decollage court : plein couple avant de lacher les freins)')
    q = [x for x in av.frottements if x['z'] < min(r2['z'] for r2 in av.roues)]
    if q:
        ar = min(av.roues, key=lambda x: x['z']); a = min((math.atan2(x['y'] - ar['y'], ar['z'] - x['z']) / DEG, x['nom']) for x in q); p(f'  la queue touche a {fmt(a[0], 1)} degres d assiette, amortisseurs detendus ({a[1]})')
    return o


def bilan_pilotage(av, W, h):
    o = []; p = o.append; p('EQUILIBRE EN TANGAGE (angle equivalent de l empennage, cabrer +) : a gauche sans deflexion, a droite avec la deflexion de l avion reel [E]')
    vsl, vsf = av.vs(W, 0), av.vs(W, 2); zav = av.zfoyer + .11 * av.corde
    for nom, c, v, tr, part, z in (('croisiere 207 kt lisse', 207, 0, 0, 1, None), ('montee 124 kt lisse', 124, 0, 0, 1, None), ('approche 85 kt LDG', 85, 2, 1, .3, None), ('decrochage lisse', vsl * 1.01, 0, 0, 0, None), ('decrochage LDG', vsf * 1.01, 2, 1, 0, None), ('decrochage LDG, centrage avant 14 %', vsf * 1.01, 2, 1, 0, zav)):
        a, b = av.profondeur(W, c, v, tr, h, z, part, 0), av.profondeur(W, c, v, tr, h, z, part, 1)
        p(f'  {nom:<36} {fmt(a["angle"], 1):>6} {fmt(b["angle"], 1):>6}   butee a cabrer {fmt(a["butee"], 1)}   compensateur {fmt(a["compensateur"], 1)}')
    p('MOUVEMENTS PROPRES, sans les amortissements ajoutes par *_stability [E]')
    for c, v in ((85, 2), (124, 0), (207, 0)):
        m = av.modes(W, c, v, h); p(f'  {c} kt : marge statique {fmt(m["marge_statique"])} % ; tangage {fmt(m["court_periode"], 1)} s, amorti {fmt(m["court_amorti"], 2)} ; lacet {fmt(m["lacet_periode"], 1)} s, amorti {fmt(m["lacet_amorti"], 2)} ; roulis {fmt(m["roulis_tau"], 2)} s ; phugoide {fmt(m["phugoide"])} s')
    m = av.modes(W, 124, 0, h); p(f'  a viser : tangage amorti 0,6 et lacet 0,16 sans amortisseur de lacet [E] ; a 124 kt il faut multiplier l amortissement naturel par {fmt(m["facteur_tangage"], 1)} en tangage et {fmt(m["facteur_lacet"], 1)} en lacet')
    k = m['girations']; p(f'  rayons de giration a vide : tangage {fmt(k[0], 3)}, roulis {fmt(k[1], 3)}, lacet {fmt(k[2], 3)} (2k/L, 2k/b, 2k/b)')
    p('ROULIS, volant a fond, sans les spoilers : fourchette ligne portante - tranches [E] ; avion reel 60 degres en 3 s environ a 85 kt LDG (BEA 2013), 60 a 70 degres/s vers 170-180 kt (presse)')
    p('  ' + ' ; '.join(f'{c} kt a {fmt(hh)} ft : {fmt(min(x))} a {fmt(max(x))} degres/s' for c, hh in ((85, 500), (124, 3000), (170, 10000), (230, 10000), (266, 10000)) for x in [av.taux_roulis(c, hh)]))
    p('ASSIETTE EN FINALE, pente de 3 degres, volets LDG, train sorti (pilotes : nez bas ; toucher 3 a 7 degres)')
    p('  ' + ' ; '.join(f'{fmt(w)} lb a {c} kt : incidence {fmt(a / DEG, 1)}, assiette {fmt(a / DEG - 3, 1)}' for w, c in ((5512, 80), (6579, 85), (7110, 85)) for a in [av.forces(w, tas_cas(c, h), h, 0, 2, 1, 0)['alpha']]))
    p('MOTEUR A PLEIN COUPLE [E]')
    for c, hh in ((90, h), (124, h), (212, 28000)):
        m = av.couple_moteur(W, c, hh); p(f'  {c} kt a {fmt(hh)} ft : couple {fmt(m["couple"])} lb.ft (coefficient de roulis {fmt(m["cl_roulis"], 4)}) ; axe a {fmt(av.i_l / DEG, 1)} degres : lacet {fmt(m["lacet_axe"])} lb.ft, comme {fmt(m["direction_axe"], 2)} degre de direction, plus {fmt(m["direction_calee"], 2)} degre cale par le simulateur')
    return o


def bilan_helice(av, W):
    o = []; p = o.append; m = av.mot.num; P = 'PROPELLER'
    p('HELICE MODERNE, element de pale avec les cles prop_mod_* [E, formule du jeu non publiee]')
    if m(P, 'prop_mod_version', 0) < 1: p('  prop_mod_version vaut 0 : ces cles ne servent pas'); return o
    p('  plein couple, regime regule : vitesse vraie, altitude, calage, poussee, rapport au disque ideal (manuel : 0,71 a l arret, puis 0,855)')
    a = copy.copy(av); a.h = dict(av.h, rendement=1, chute_arret=0)
    for V, h in ((0, 0), (60, 0), (90, 0), (124, 0), (170, 0), (243, 0), (326, 28000)):
        rho = atm(h)[0]; C = av.couple(rho); b, T = av.pale_regulee(V * KT, rho, C); p(f'  {V:>5} kt {h:>6} ft   {fmt(b, 1)} degres   {fmt(T)} lb   {fmt(T / a.poussee(C * av.tr * 2 * math.pi / 60, V * KT, rho), 2)}')
    bs = m(P, 'minimum_on_ground_beta'); mu = HYP['mu_roulement'] * W
    p(f'  ralenti sol : frottement de roulement {fmt(mu)} lb a {fmt(W)} lb ; au-dessus, l avion roule tout seul (manuel : le ralenti sol ne suffit pas pour rouler)')
    for b in sorted({1, 2, 3, 4, 6, bs}):
        n, T, Q = av.ralenti(b); p(f'  {"cfg ->" if b == bs else "":>7} calage {fmt(b, 1):>5}, si le couple absorbe revient au moteur : {fmt(n)} tr/min, {fmt(T)} lb, couple {fmt(Q / av.Cmax * 100, 1)} %')
    for b in sorted({2, 4, 6, bs}): p(f'  {"cfg ->" if b == bs else "":>7} calage {fmt(b, 1):>5} : ' + '   '.join(f'{n} tr/min {fmt(T)} lb, {fmt(Q)} lb.ft' for n in (900, 1100, 1300) for T, Q in [av.pale(b, n, 0, RHO0)]))
    br = m(P, 'minimum_reverse_beta'); T, Q = av.pale(br, 1900, 0, RHO0)
    p(f'  inversion {fmt(br, 1)} degres a l arret, 1900 tr/min : {fmt(T)} lb, l helice absorbe {fmt(Q)} lb.ft quand la turbine en donne {fmt(av.couple(RHO0, 1900, 87))} a Ng 87 % : elle s emballe si rien ne limite le regime')
    se = m(P, 'prop_betathreshold', .1) / DEG; p(f'  sous {fmt(se, 1)} degres de calage, le simulateur remplace le calcul par des constantes (prop_betathreshold) ; ralenti sol {fmt(bs, 1)}, inversion {fmt(m(P, "minimum_reverse_beta"), 1)}')
    return o


# ------------------------------------------------------------------ comparaison au manuel
def lignes(av, T):
    """genere (groupe, intitule, officiel, calcul, unite, fonction de recalcul)"""
    J = {'lisse': 0, 'TO': 1, 'LDG': 2}; et = T.get('etalonnage_KIAS_KCAS', {})
    kc = lambda x, c: interp(x, et.get(c)) if et.get(c) and et[c][0][0] <= x <= et[c][-1][0] else x
    L = []
    for r in T.get('decrochage', []): L.append(('decrochage', f"{r['masse']} lb {r['config']}", r['kias'], lambda a, r=r: a.vs(r['masse'], J[r['config']]), 'kt'))
    for r in T.get('montee', []): L.append((f"montee {r['config']}{' train sorti' if r['train'] else ''}", f"{r['masse']} lb {r['altitude']} ft {r['kias']} kt", r['vario'], lambda a, r=r: a.montee(r['masse'], r['altitude'], kc(r['kias'], r['config']), 0, J[r['config']], r['train'])['vario'], 'ft/min'))
    for r in T.get('temps_montee', []): L.append(('temps de montee', f"{r['masse']} lb FL{r['altitude'] // 100} {r['kias']} kt", r['secondes'], lambda a, r=r: a.temps_montee(r['masse'], r['altitude'], r['kias'])['secondes'], 's'))
    for r in T.get('croisiere_max', []): L.append(('croisiere maximale', f"{r['masse']} lb {r['altitude']} ft couple {r['couple']} %", r['ktas'], lambda a, r=r: (a.croisiere(r['masse'], r['altitude']) or {'ktas': 0})['ktas'], 'kt vrais'))
    for r in T.get('croisiere_eco', []): L.append(('couple de croisiere economique', f"{r['masse']} lb {r['altitude']} ft {r['ktas']} kt vrais", r['couple'], lambda a, r=r: a.couple_palier(r['masse'], r['altitude'], cas_mach(r['ktas'] * KT / atm(r['altitude'])[1], r['altitude'])), '%'))
    for r in T.get('palier', []): L.append(('couple de palier', f"{r['masse']} lb {r['altitude']} ft {r['kias']} kt", r['couple'], lambda a, r=r: a.couple_palier(r['masse'], r['altitude'], r['kias'], 0, J[r['config']], r['train']), '%'))
    for r in T.get('plane', []): L.append(('finesse planee', f"{r['masse']} lb {r['kias']} kt", r['finesse'], lambda a, r=r: a.plane(r['masse'], r['altitude'], r['kias'])['finesse'], ''))
    for r in T.get('decollage', []):
        L.append(('decollage, roulage', f"{r['masse']} lb {r['altitude']} ft", r['roulage'], lambda a, r=r: a.decollage(r['masse'], r['altitude'], r['vr'], r['v50'])['roulage'], 'ft'))
        L.append(('decollage, 50 ft', f"{r['masse']} lb {r['altitude']} ft", r['d50'], lambda a, r=r: a.decollage(r['masse'], r['altitude'], r['vr'], r['v50'])['d50'], 'ft'))
    for r in T.get('atterrissage', []):
        L.append(('atterrissage, roulage', f"{r['masse']} lb {r['altitude']} ft", r['roulage'], lambda a, r=r: a.atterrissage(r['masse'], r['altitude'], r['vapp'], r['vtd'])['roulage'], 'ft'))
        L.append(('atterrissage, 50 ft', f"{r['masse']} lb {r['altitude']} ft", r['d50'], lambda a, r=r: a.atterrissage(r['masse'], r['altitude'], r['vapp'], r['vtd'])['d50'], 'ft'))
    for r in T.get('virage_au_sol', []):
        if not r.get('frein_differentiel'): L.append(('virage au sol, palonnier a fond', f"{r['braquage']} degres sur l'avion reel", r['diametre_saumons_m'], lambda a, r=r: a.virage()['diametre_saumons_m'], 'm'))
    return L


def erreur(fab, f):
    """incertitude type de l'outil sur une grandeur"""
    base = f(fab({})); s = 0.0
    for k, d in INC.items():
        try: s += (f(fab({k: d})) - base) ** 2
        except Exception: pass
    return base, math.sqrt(s)


def comparer(fab, T, detail=True, incert=True):
    out = []; groupes = {}; base = fab({})
    for g, nom, off, f, u in lignes(base, T):
        if incert: x, e = erreur(fab, f)
        else: x, e = f(base), 0
        ec = (x - off) / off * 100; groupes.setdefault(g, []).append((ec, e / off * 100))
        ok = 'dans l incertitude' if abs(x - off) <= 2 * e else ''
        if detail: out.append(f'  {g:<32}{nom:<34}{fmt(off, 1 if off < 100 else 0):>8}{fmt(x, 1 if off < 100 else 0):>9} {u:<9}{ec:+6.1f} %' + (f'  (outil +/- {fmt(e / off * 100, 1)} %) {ok}' if incert else ''))
    out.append('RESUME PAR GROUPE : ecart moyen, ecart absolu moyen' + (', incertitude type de l outil' if incert else ''))
    for g, l in groupes.items():
        n = len(l); out.append(f'  {g:<34}{sum(a for a, _ in l) / n:+7.1f} %{sum(abs(a) for a, _ in l) / n:7.1f} %' + (f'{sum(b for _, b in l) / n:7.1f} %' if incert else '') + f'   {n} lignes')
    return out, groupes


# ------------------------------------------------------------------ calages
def caler_polaire(av, T, rend, eco=False):
    """Cx0 et K (CL0 des cfg) qui passent au mieux par les montees lisses et les croisieres maximales, pour un rendement d'helice donne ; moindres carres lineaires"""
    et = T['etalonnage_KIAS_KCAS']['lisse']; P100 = av.Cmax * av.tr * 2 * math.pi / 60; a = copy.copy(av); a.h = dict(av.h, rendement=rend); a.tscal = 1; pts = []
    for r in T['montee']:
        if r['config'] == 'lisse' and not r['train']:
            c = interp(r['kias'], et); V = tas_cas(c, r['altitude']); M = mach_cas(c, r['altitude'])
            psi = ((1 + .2 * M * M) ** 3.5 - 1) / (.7 * M * M * (1 + .2 * M * M) ** 2.5); vz = r['vario'] / 60; pts.append((r['masse'], r['altitude'], V, vz * (1 + .7 * M * M * (psi - .190263)), 1.0))
    for r in T['croisiere_max'] + (T.get('croisiere_eco', []) if eco else []): pts.append((r['masse'], r['altitude'], r['ktas'] * KT, 0.0, r['couple'] / 100))
    A11 = A12 = A22 = B1 = B2 = 0.0; L = []
    for W, h, V, vz, tq in pts:
        rho = atm(h)[0]; qS = .5 * rho * V * V * av.S; cl = W * math.sqrt(1 - (vz / V) ** 2) / qS; Th = a.poussee(tq * P100, V, rho)
        x1, x2, y = qS / Th, qS * (cl - av.CL0) ** 2 / Th, 1 - W * vz / V / Th; L.append((x1, x2, y))
        A11 += x1 * x1; A12 += x1 * x2; A22 += x2 * x2; B1 += x1 * y; B2 += x2 * y
    d = A11 * A22 - A12 * A12; c0, k = (B1 * A22 - B2 * A12) / d, (A11 * B2 - A12 * B1) / d
    return c0, k, math.sqrt(sum((c0 * a + k * b - y) ** 2 for a, b, y in L) / len(L)) * 100, len(L)


def caler(fab, T, quoi):
    o = []
    if quoi == 'polaire':
        av = fab({}); o.append(f'CALAGE DE LA POLAIRE LISSE selon le rendement d helice (poussee / poussee du disque ideal). Nos cfg : Cx0 {fmt(av.CD0, 4)}, K {fmt(av.K0, 4)}')
        o.append('  rendement   Cx0      K       residu   finesse a 120 kt et 6579 lb (cellule)   drag_coef_zero_lift / induced_drag_scalar equivalents')
        for r in (.80, .82, .84, .855, .87, .89, .91):
            c0, k, rms, n = caler_polaire(av, T, r); cl = 6579 / (.5 * RHO0 * (122.8 * KT) ** 2 * av.S)
            o.append(f'  {fmt(r, 3):>8} {fmt(c0, 4):>8} {fmt(k, 4):>8} {fmt(rms, 2):>7} % {fmt(cl / (c0 + k * (cl - av.CL0) ** 2), 1):>12}{"":<28}{c0:.4f} / {k * math.pi * av.AR * av.e:.2f}')
        o.append(f'  {n} lignes du manuel. Le manuel seul ne separe pas polaire et helice : mesurer dans le jeu la poussee (PROP THRUST) et le couple, en deduire le rendement, puis lire la ligne')
    elif quoi == 'freins':
        o.append('CALAGE DES FREINS : toe_brakes_scale qui redonne le roulage officiel, freinage a fond, sans inversion')
        for r in T['atterrissage']:
            def f(x):
                a = fab({}); a.toe = x; return a.atterrissage(r['masse'], r['altitude'], r['vapp'], r['vtd'])['roulage'] - r['roulage']
            o.append(f"  {r['masse']} lb {r['altitude']} ft : {fmt(dicho(f, .02, 1.0, 25), 3)}   (deceleration moyenne officielle {fmt((tas_cas(r['vtd'], r['altitude'])) ** 2 / 2 / r['roulage'] / G, 3)} g)")
        o.append('  valable si le coefficient de table du simulateur vaut 1 sur piste seche ; sinon regler en proportion apres une mesure dans le jeu')
        o.append('  poussee retenue a l arret, freins serres (le manuel demande de tenir a plein couple) :')
        for x in (.20, .22, .25, .28, .30, .32, .35):
            a = fab({}); a.toe = x; o.append(f'  {fmt(x, 2)} : ' + ' ; '.join(f'{fmt(a.tenue_freins(w))} lb a {fmt(w)} lb' for w in (5512, 6579, 7394)))
    elif quoi == 'train_volets':
        o.append('CALAGE DE LA TRAINEE : Cx ajoute qui redonne les montees officielles')
        J = {'TO': 1, 'LDG': 2}; et = T['etalonnage_KIAS_KCAS']
        for r in T['montee']:
            if r['config'] == 'lisse': continue
            a = fab({}); v = J[r['config']]; c = interp(r['kias'], et[r['config']]); ref = a.volets[v]['dcd']
            def f(x):
                a.volets[v]['dcd'] = x; return a.montee(r['masse'], r['altitude'], c, 0, v, 0)['vario'] - r['vario']
            x = dicho(f, 0, .3, 40); a.volets[v]['dcd'] = ref; tot = ref + (a.CDtrain if r['train'] else 0)
            o.append(f"  {r['config']:<4}{'train sorti ' if r['train'] else 'train rentre'} {r['masse']} lb {r['altitude']} ft : volets{' + train' if r['train'] else ''} {fmt(x, 4)}   nos cfg {fmt(tot, 4)}   ecart {x - tot:+.4f}")
    return o


# ------------------------------------------------------------------ controles calculables a la main
def tests(fab):
    o = []; ok = [0, 0]
    def t(nom, x, y, tol):
        b = abs(x - y) <= tol * max(abs(y), 1e-9); ok[0 if b else 1] += 1; o.append(f"  {'bon ' if b else 'FAUX'}  {nom} : {x:.5g} pour {y:.5g} attendu")
    av = fab({}); o.append('CONTROLES')
    for h, s in ((0, 1.0), (10000, .7385), (20000, .5328), (30000, .3741)): t(f'densite relative a {h} ft (atmosphere standard 1976)', atm(h)[0] / RHO0, s, .001)
    t('vitesse vraie de 100 kt corriges a 10000 ft (100 / racine de 0,7385, compressibilite negligeable)', tas_cas(100, 10000) / KT, 100 / math.sqrt(.7385), .005)
    t('aller et retour vitesse corrigee / Mach a 28000 ft', cas_mach(mach_cas(207, 28000), 28000), 207, 1e-6)
    x = copy.copy(av); x.tCL = [(-.4, -2), (0, 0), (.32, 1.6), (.5, 1)]; x.adec = .32; x.h = dict(av.h, cl_fact=1); x.S = 200.0
    t('decrochage : 6000 lb, 200 ft2, CL max 1,6', x.vs(6000), math.sqrt(2 * 6000 / (RHO0 * 200 * 1.6)) / KT, 1e-6)
    t('decrochage a 60 degres d inclinaison : racine de 2 fois plus', x.vs(6000, 0, 2) / x.vs(6000), math.sqrt(2), 1e-6)
    x.CD0, x.CL0, x.K0, x.Kf, x.CL0f, x.tM = .025, 0.0, .05, .05, 0.0, []; x.h = dict(av.h, cd_fact=1, trainee_drapeau=0); x.i_t = 0; x.S, x.volets = 200.0, [dict(angle=0, dcl=0, dcd=0, part=.5, vlim=999)]
    t('finesse maximale : 1 / (2 racine de Cx0 K)', x.plane(6000, 0)['finesse'], 1 / (2 * math.sqrt(.025 * .05)), .001)
    x = copy.copy(av); x.h = dict(av.h, rendement=1, chute_arret=0); P = 895 * 550
    t('poussee statique ideale : (2 rho A)^1/3 P^2/3', x.poussee(P, 0, RHO0), (2 * RHO0 * av.Adisque) ** (1 / 3) * P ** (2 / 3) * av.tscal, 1e-4)
    V = 300.0; T = x.poussee(P, V, RHO0) / av.tscal; w = T / (2 * RHO0 * av.Adisque * (V + (-V + math.sqrt(V * V + 2 * T / (RHO0 * av.Adisque))) / 2)); t('bilan de puissance du disque a 300 ft/s : T (V + w) = P', T * (V + w), P, 1e-4)
    t('puissance a plein couple au niveau de la mer (895 ch)', av.puissance(RHO0) / 550, 895, .005)
    t('roulage sans air ni frottement, poussee 0,2 fois le poids : V2 / (2 g 0,2)', av.decollage(7000, 0, 90, 99, 0, 1, 0.0, 1400.0)['roulage'], (90 * KT) ** 2 / (2 * G * .2), .005)
    t('freinage a 0,3 g constant : V2 / (2 g 0,3)', av.atterrissage(7000, 0, 85, 78, simple=.3)['roulage'], (78 * KT) ** 2 / (2 * G * .3), .005)
    r = av.sol(7394.0); t('somme des charges au sol = poids', sum(q['charge'] for q in r['roues']), 7394, 1e-4)
    zr = min(q['z'] for q in av.roues); za = max(q['z'] for q in av.roues); t('charge de la roue avant = bras de levier du centrage', r['charge_avant'], (r['zcg'] - zr) / (za - zr) * 100, 1e-3)
    for q in av.ressorts():
        t(f"ressort {q['nom']} : effort a l'ecrasement statique = charge statique", av.effort(q, q['SC']), q['W'], 1e-6)
        if av.corrige: n, R = q['n'], q['R']; t(f"ressort {q['nom']} : effort en butee = W R^n [R + (1 - R) / n]", av.effort(q, q['xm']), q['W'] * R ** n * (R + (1 - R) / n), 1e-6)
    y = copy.copy(av); y.corrige = not av.corrige
    for q in y.ressorts():
        if q['n'] > 1: t(f"ressort {q['nom']}, l'autre formule documentee (spring_exponential_fix = {int(y.corrige)}) : meme effort a l'ecrasement statique", y.effort(q, q['SC']), q['W'], 1e-6)
    x = copy.copy(av); x._sol = None; x.roues = [dict(q, n=1.0, R=2.0, SC=.4) for q in av.roues]; m = 7000 / G; x.ressorts(); k = sum(q['k0'] for q in x.roues if q['z'] <= av.cgvide[0])
    xm = .8; t('choc sur ressort lineaire : V = course x racine de k / m', x.choc(7000.0, 0) / 60, xm * math.sqrt(k / m), .01)
    r = av.roulis()[0]; la = (2 * av.S / av.b - av.vol.num('AIRPLANE_GEOMETRY', 'wing_root_chord')) / av.vol.num('AIRPLANE_GEOMETRY', 'wing_root_chord')
    t('roulis par tranches : amortissement = a (1 + 3 l) / 12 (1 + l), l = effilement', -r[1], (av.cl(.11) - av.cl(.09)) / .02 * (1 + 3 * la) / 12 / (1 + la), 1e-4)
    x = copy.copy(av); x.h = dict(av.h, mu_roulement=0, frein_base=1, renfort_frein=2, plafond_pneu=1); x.toe = .25; x.roues = [dict(z=-5.0), dict(z=-15.0)]; x.sol = lambda W: dict(zcg=-13.0, hauteur_ref=5.0)
    t('freins a l arret : 1000 lb, 80 % sur les roues freinees, axe a 5 ft, empattement 10 ft, coefficient 0,5 : 400 / 1,25', x.tenue_freins(1000.0), 320, 1e-9)
    v = av.virage(20); t('virage : rayon = empattement / tangente du braquage', v['rayon_axe_m'], v['empattement'] * .3048 / math.tan(20 * DEG), 1e-9)
    f = av.forces(7000, 300, 0, 0, 0, 0, 1.0); ga = math.asin((f['T'] - f['D']) / 7000); m2 = av.montee(7000, 0, 300 / KT); M = 300 / A0
    t('vario = V (T - D) / W a la correction d acceleration pres', m2['vario'], 300 * math.sin(ga) * 60 / (1 + .567 * M * M), .01)
    c = av.croisiere(7100, 28000); t('croisiere : poussee = trainee', c['T'], c['D'], .001)
    o.append(f'  {ok[0]} bons, {ok[1]} faux'); return o, ok[1]


# ------------------------------------------------------------------ ligne de commande
def main():
    p = argparse.ArgumentParser(description='Performances du TBM 960 calculees depuis les cfg', formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument('--vol', default=PAQUET + '/flight_model.cfg'); p.add_argument('--moteur', default=PAQUET + '/engines.cfg'); p.add_argument('--systemes', default=PAQUET + '/systems.cfg')
    p.add_argument('--masse', type=float, default=7394); p.add_argument('--altitude', type=float, default=0); p.add_argument('--isa', type=float, default=0)
    p.add_argument('--config', default='lisse', help='lisse, TO, LDG ou numero du cran'); p.add_argument('--train', action='store_true')
    p.add_argument('--cle', action='append', default=[], metavar='SECTION/cle=valeur'); p.add_argument('--cles', help='fichier JSON de cles a remplacer')
    p.add_argument('--hyp', action='append', default=[], metavar='nom=valeur', help='hypothese du calculateur : ' + ', '.join(HYP))
    p.add_argument('--table', default=os.path.join(ICI, 'table_officielle.json')); p.add_argument('--comparer', action='store_true'); p.add_argument('--resume', action='store_true', help='avec --comparer : les moyennes seulement')
    p.add_argument('--rapide', action='store_true', help='sans calcul d incertitude'); p.add_argument('--variante', help='fichier JSON compare aux fichiers actuels'); p.add_argument('--sol', action='store_true'); p.add_argument('--pilotage', action='store_true'); p.add_argument('--helice', action='store_true')
    p.add_argument('--caler', choices=('polaire', 'freins', 'train_volets')); p.add_argument('--test', action='store_true'); p.add_argument('--json')
    a = p.parse_args()
    cles = json.load(open(a.cles, encoding='utf-8')) if a.cles else {}
    for c in a.cle: k, v = c.split('=', 1); cles[k.strip()] = v.strip()
    hyp = {}
    for c in a.hyp:
        k, v = c.split('=')
        if k not in HYP: p.error(f'hypothese inconnue : {k}')
        hyp[k] = float(v)

    def fabrique(cles):
        f = [Cfg(a.vol), Cfg(a.moteur), Cfg(a.systemes) if a.systemes and os.path.exists(a.systemes) else None]
        for k, v in cles.items():
            if k.startswith('_'): continue
            sec, cle = k.split('/', 1); i = next((i for i, c in enumerate(f) if c and sec.lower() in c.d), 0); f[i].ecrit(sec, cle, v)
        return lambda d: Avion(f[0], f[1], f[2], {**hyp, **{k: hyp.get(k, HYP[k]) + v for k, v in d.items()}})
    fab = fabrique(cles); av = fab({}); o = []; rendu = {}; T = json.load(open(a.table, encoding='utf-8')) if os.path.exists(a.table) else {}
    if cles: o.append('CLES REMPLACEES : ' + ', '.join(f'{k} = {v}' for k, v in cles.items() if not k.startswith('_')))
    v = NOMS.get(a.config.lower(), None); v = int(a.config) if v is None else v; faux = 0
    if a.test: r, faux = tests(fab); o += r
    elif a.caler: o += caler(fab, T, a.caler)
    elif a.variante:
        var = json.load(open(a.variante, encoding='utf-8')); g2 = comparer(fabrique({**cles, **var}), T, False, False)[1]; g1 = comparer(fab, T, False, False)[1]
        o.append('ECART MOYEN AU MANUEL (et ecart absolu moyen) : fichiers actuels, puis variante')
        for g in g1: m = lambda l: f'{sum(x for x, _ in l) / len(l):+6.1f} % ({sum(abs(x) for x, _ in l) / len(l):4.1f} %)'; o.append(f'  {g:<34}{m(g1[g])}   {m(g2[g])}')
        rendu = dict(actuel={g: sum(abs(x) for x, _ in l) / len(l) for g, l in g1.items()}, variante={g: sum(abs(x) for x, _ in l) / len(l) for g, l in g2.items()})
        b = fabrique({**cles, **var})({}); o += ['', 'FICHIERS ACTUELS'] + bilan_sol(av, a.masse) + ['VARIANTE'] + bilan_sol(b, a.masse)
    elif a.comparer: r, g = comparer(fab, T, not a.resume, not a.rapide); o += r; rendu = {k: [round(x, 2) for x, _ in l] for k, l in g.items()}
    elif a.sol: o += bilan_sol(av, a.masse); rendu = av.sol(a.masse)
    elif a.pilotage: o += bilan_pilotage(av, a.masse, a.altitude)
    elif a.helice: o += bilan_helice(av, a.masse)
    else:
        o += bilan(av, a.masse, a.altitude, a.isa, v, a.train) + bilan_sol(av, a.masse) + bilan_pilotage(av, a.masse, a.altitude) + bilan_helice(av, a.masse)
        o.append('INCERTITUDE [E] : decrochage 2 %, croisiere 2 a 3 %, vario 100 a 200 ft/min, distances 10 a 15 % ; train au sol exact si la formule publiee est bien celle du jeu. Detail : --comparer')
        rendu = dict(masse=a.masse, altitude=a.altitude, decrochage=[av.vs(a.masse, i) for i in range(len(av.volets))], montee=av.meilleure_montee(a.masse, a.altitude, a.isa, v, a.train), plane=av.plane(a.masse, a.altitude, None, v, a.train), sol=av.sol(a.masse), virage=av.virage())
    if any(f['surface'] != 1 or f['cambrure'] for f in av.volets): o.append('ATTENTION : surface ou cambrure ajoutee par les volets, non calculee par cet outil')
    if any(f['avance'] for f in av.volets): o.append('  (recul du centre de portance des volets : compte dans l equilibre en tangage seulement)')
    print('\n'.join(o))
    if a.json: json.dump(rendu, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(1 if faux else 0)


if __name__ == '__main__': main()
