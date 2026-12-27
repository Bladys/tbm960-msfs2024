# -*- coding: utf-8 -*-
"""Scenarios complets des systemes, hors du jeu : un petit moteur (lois mesurees dans le jeu) + la source Python des systemes, a leurs cadences."""
import sys, math
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/systemes")
import rpnc, source
rpnc.TABLES.update(source.TABLES)
CODE = [(n, hz, compile(s, n, "exec")) for n, hz, s in source.COMPOSANTS]
N1_COUPLE = [(58.6, .0041), (71, .019), (80.6, .08), (84.9, .183), (88.9, .39), (91.9, .595), (94.4, .805), (96.8, 1.01), (99, 1.2)]
def interp(x, P):
    if x <= P[0][0]: return P[0][1]
    for (a, u), (b, v) in zip(P, P[1:]):
        if x <= b: return u + (v - u) * (x - a) / (b - a)
    return P[-1][1]

class Avion:
    """moteur du jeu : demarreur, allumage, regime commande (2e ordre mesure), couple par la table, helice a vitesse constante"""
    def __init__(s, oat=15, alt=0, mach=0, sol=1, **L):
        s.t = 1000.0; s.m = rpnc.Monde(source.SIM); m = s.m
        for k in source.SIM: m["A_" + k] = 0.0
        for k, v in source.GARDEES: m["L_" + k] = float(v)
        for k, v in L.items(): m["L_" + k] = float(v)
        s.oat, s.sol, s.mach = oat, sol, mach; s.p = 1013.25 * (1 - 6.8756e-6 * alt) ** 5.2559; s.n1 = 0.0; s.dn = 0.0; s.feu = 0; s.manette = 0; s.bus = 0; s.plafond = None; s.np = 0; s.demar = 0; s.vanne = 0; s.dem_t = 0; s.J = []; s.hist = []; s.commande = None; s.huile_c = oat; s.k = 0; s.evts = []
        m["A_BOUGIE"] = 1; s.vole = {}; s.dernier = {n: -1 for n, _, _ in CODE}; s.bougies_ok = True; s.arret = 0
    def th(s): return math.sqrt((s.oat + 273.15) * (1 + .2 * s.mach ** 2) / 288.15)
    def pas(s, dt=1 / 60):
        m = s.m; s.t += dt; s.k += 1
        # le code de la page helice : ouvre la vanne au bout de 6,75 s de demarreur
        s.dem_t = s.dem_t + dt if s.demar else 0
        if s.demar and s.dem_t > 6.75 and not s.arret and m["L_VENTIL_T"] == 0 and m["L_U_BOUGIES"] < 100: s.vanne = 1
        if s.demar and s.vanne and s.n1 > 12 and m["L_U_BOUGIES"] < 100 and s.bougies_ok: s.feu = 1
        if not s.vanne: s.feu = 0
        actif = m.get("A_NG_ACTIF", 0)
        if s.feu:
            if s.n1 < 57.5 * s.th() and not actif:
                v = 2.0 if s.plafond is None or s.n1 < s.plafond else 0; s.n1 += v * dt; s.dn = v
            else:
                but = m["A_NG_ORDRE"] if actif else 58.6 * s.th(); w, z = getattr(s, "wz", (2.6, .62)); a = w * w * (but - s.n1) - 2 * z * w * s.dn; s.dn += a * dt; s.n1 += s.dn * dt
        elif s.demar: v = min(4.2, 16.6 - s.n1); s.n1 += v * dt; s.dn = v
        else: s.dn = -max(.25, s.n1 / 12); s.n1 = max(0, s.n1 + s.dn * dt)
        if s.feu and s.n1 > 57 * s.th() and s.demar: s.demar = 0                                    # le demarreur se coupe seul
        rho = s.p * 100 / (287.05 * (s.oat + 273.15)) / 515.379; n1c = s.n1 / s.th(); dens = interp(rho, source.TABLES["DENS"])
        couple = interp(n1c, N1_COUPLE) * dens * 2442 if s.feu else 0
        regle = 1925 if (couple > 150 or not s.sol) else 1157 if s.feu and s.n1 > 50 else 0; s.np += (regle - s.np) * (1 - math.exp(-dt / 1.2))
        s.huile_c += ((95 if s.feu else s.oat) - s.huile_c) * dt / 400
        m.update(A_TEMPS=s.t, A_FEU=s.feu, A_DEMAR=s.demar, A_VANNE=s.vanne, A_N1=s.n1, A_N1C=n1c, A_COUPLE=couple, A_NP=s.np, A_MANETTE=s.manette, A_SOL=s.sol, A_OAT=s.oat, A_PAMB=s.p, A_DENS=rho, A_MACH=s.mach, A_IAS=s.vole.get("ias", 0), A_VSOL=s.vole.get("vsol", 0),
                 A_HUILEP=120 * min(1, s.n1 / 55), A_HUILET=s.huile_c, A_BUS=s.bus if s.bus else (28 if s.n1 > 50 else 0), A_ALPHA_D=16, A_ALPHA=s.vole.get("alpha", 2), A_SURFACE=4, A_BRUIT=0)
        for k, v in s.vole.items():
            if k.isupper(): m["A_" + k] = v
        m["L_DEMARREUR_T"] = s.dem_t; m["L_ARRET_POSTE"] = s.arret
        for n, hz, c in CODE:
            c_ = int(s.t * hz)
            if c_ != s.dernier[n]:
                s.dernier[n] = c_; m.evts = s.evts = []; m.tourne(c)
                for e, v in s.evts:
                    if e == "FUELSYSTEM_VALVE_CLOSE": s.vanne = 0
                    elif e == "STARTER1_SET":
                        if v and s.demar == 0: s.dem_t = 0
                        s.demar = int(v)
                    else: raise ValueError(e)
        e = int(m["L_FADEC_ETAT"])
        if not s.J or s.J[-1][1] != e: s.J.append((round(s.t - 1000, 1), e))
    def va(s, duree, f=None):
        t0 = s.t
        while s.t - t0 < duree:
            if f: f(s)
            s.pas(); s.hist.append((s.t - 1000, s.n1, s.m["A_COUPLE"] / 24.42, s.np, s.m["L_ITT_C"], s.m["L_TRQ_DISPO"], s.m.get("A_NG_ORDRE", 0)))
    def jusqua(s, cond, maxi=200):
        t0 = s.t
        while not cond(s) and s.t - t0 < maxi: s.va(1 / 60)
        return s.t - t0 < maxi

R = []
def verifie(nom, ok, dit): R.append(ok); print("%s %-44s %s" % ("PASS" if ok else "FAIL", nom, dit))
def etats(a): return " ".join("%s@%.0f" % (e, t) for t, e in a.J)
def lance(a): a.bus = 25; a.va(4); a.demar = 1; a.vole["BOUGIE"] = 1

if __name__ == "__main__":
    a = Avion(); lance(a); ok = a.jusqua(lambda s: s.m["L_FADEC_ETAT"] == 4); pic = max(h[4] for h in a.hist); a.va(60); m = a.m
    verifie("depart normal, moteur froid", ok and 600 < pic < 700 and m["L_DEM_NB"] == 1 and m["L_FADEC_VOIE"] == 2 and m["L_U_DEPARTS"] == 1, "etats %s ; pointe ITT %.0f (film 639) ; ralenti ITT %.0f (film 503-555), Ng %.1f, voie %d, usure demarreur %.2f" % (etats(a), pic, m["L_ITT_C"], a.n1, m["L_FADEC_VOIE"], m["L_U_DEMAR"]))
    for oat, attendu in ((-20, 54.9), (-38, 53.0), (40, 61.1)):
        b = Avion(oat=oat); lance(b); ok = b.jusqua(lambda s: s.m["L_FADEC_ETAT"] == 4); pic = max(h[4] for h in b.hist); b.va(40); n0 = b.n1; b.manette = 100; b.va(14); c = b.hist[-1][2]
        verifie("depart a %d C, puis plein couple" % oat, ok and abs(n0 - attendu) < .4 and [e for _, e in b.J][-1] == 4 and b.m["L_FADEC_CAUSE"] == 0 and abs(c - b.m["L_TRQ_DISPO"]) < 1.2, "etats %s ; pointe ITT %.0f ; ralenti Ng %.1f ; couple %.1f %%, disponible %.1f, Ng %.1f, ITT %.0f" % (etats(b), pic, n0, c, b.m["L_TRQ_DISPO"], b.n1, b.m["L_ITT_C"]))
    # arret puis second depart a chaud
    a.vanne = 0; a.arret = 1; a.va(60); it = m["L_ITT_C"]; at = m["L_DEM_ATTENTE"]; a.arret = 0; a.hist = []; a.J = []; a.demar = 1; ok = a.jusqua(lambda s: s.m["L_FADEC_ETAT"] == 4); pic = max(h[4] for h in a.hist)
    verifie("second depart, moteur chaud", ok and pic > 645 and m["L_FADEC_VOIE"] == 1 and m["L_DEM_NB"] == 2, "ITT avant %.0f, pointe %.0f (film 666), etats %s, attente restante au depart %.0f s" % (it, pic, etats(a), at))
    # interruptions
    a = Avion(U_BOUGIES=100); lance(a); a.va(70); m = a.m; verifie("bougies mortes : pas d'allumage", m["L_FADEC_CAUSE"] == 1 and [e for _, e in a.J][-3:] == [5, 6, 2] and a.demar == 0 and a.vanne == 0, "etats %s, cause %d, attente %.0f s" % (etats(a), m["L_FADEC_CAUSE"], m["L_DEM_ATTENTE"]))
    a = Avion(); a.bougies_ok = False; lance(a); a.va(75); m = a.m; verifie("carburant sans flamme : coupe a 13 s", m["L_FADEC_CAUSE"] == 1 and a.vanne == 0 and abs([t for t, e in a.J if e == 5][0] - [t for t, e in a.J if e == 3][0] - 19.8) < 1, "etats %s" % etats(a))
    a = Avion(); a.plafond = 35; lance(a); a.va(75); m = a.m; verifie("regime qui cale a 35 %", m["L_FADEC_CAUSE"] == 2 and a.feu == 0 and a.J[-1][1] == 2, "etats %s, cause %d" % (etats(a), m["L_FADEC_CAUSE"]))
    a = Avion(oat=38, U_BATT=100, U_CHAUD=100, U_COMPR=100); lance(a); a.m["L_ITT_C"] = 330; a.va(80); m = a.m; pic = max(h[4] for h in a.hist); verifie("batterie morte, moteur use et chaud : surchauffe", m["L_FADEC_CAUSE"] == 3 and a.feu == 0, "pointe %.0f, etats %s, cause %d, depassement garde %.0f C" % (pic, etats(a), m["L_FADEC_CAUSE"], m["L_DEP_ITT_MAX"]))
    a = Avion(); lance(a); a.va(15); a.m["L_ABANDON_DEMANDE"] = 1; a.va(60); m = a.m; verifie("pilote : abandon a 15 s", m["L_FADEC_CAUSE"] == 4 and a.J[-1][1] == 2 and a.demar == 0, "etats %s" % etats(a))
    a = Avion(); lance(a); a.va(12); a.arret = 1; a.vanne = 0; a.demar = 0; a.va(40); verifie("pilote : selecteur sur OFF pendant le depart", a.J[-1][1] == 2 and a.demar == 0 and a.vanne == 0, "etats %s" % etats(a))
    a = Avion(); a.bus = 25; a.va(4); a.m["L_VENTIL_MANUELLE"] = 1; a.demar = 1; a.va(60); m = a.m; pn = max(h[1] for h in a.hist); verifie("ventilation manuelle 30 s", [e for _, e in a.J][-3:] == [7, 6, 2] and max(h[4] for h in a.hist) < 40 and a.demar == 0 and m["L_VENTIL_MANUELLE"] == 0, "etats %s, Ng maxi %.1f, attente %.0f s" % (etats(a), pn, m["L_DEM_ATTENTE"]))
    # montee en puissance au sol
    a = Avion(); a.feu = a.vanne = 1; a.n1 = 58.6; a.np = 1157; a.va(8); L = []
    for t in (30, 45, 61, 80, 100):
        a.manette = t; a.va(12); L.append((t, a.hist[-1][2]))
    verifie("manette -> couple au sol", abs(L[1][1] - 45) < 1.5 and abs(L[2][1] - 61) < 1.5 and abs(L[4][1] - 100) < .7, " ".join("%d%%->%.1f" % x for x in L))
    a.manette = 0; a.va(15); a.hist = []; a.manette = 100; a.va(12); H = a.hist; t0 = H[0][0]; t95 = next(h[0] - t0 for h in H if h[2] > 95); verifie("ralenti -> plein couple d'un coup", max(h[2] for h in H) < 103 and 3 < t95 < 8 and a.m["L_PROT_TRQ"] == 0, "95 %% en %.1f s, maximum %.1f %%, Ng %.1f" % (t95, max(h[2] for h in H), a.n1))
    a.hist = []; a.manette = 0; a.va(10); H = a.hist; t10 = next(h[0] - H[0][0] for h in H if h[2] < 10); verifie("plein couple -> ralenti", t10 < 4 and abs(a.n1 - 58.6) < .3, "10 %% en %.1f s, Ng mini %.1f, Ng %.1f" % (t10, min(h[1] for h in H), a.n1))
    a.manette = -25; a.wz = (1.38, .34); a.hist = []; a.va(12); mx = max(h[1] for h in a.hist); verifie("inversion a fond, sans depassement", abs(a.n1 - 83.5) < .4 and mx < 84.4, "Ng %.1f, maxi %.1f, couple %.1f %%" % (a.n1, mx, a.hist[-1][2])); a.manette = 0; a.va(10); a.wz = (2.6, .62)
    b = Avion(oat=45); b.feu = b.vanne = 1; b.n1 = 61.6; b.np = 1157; b.wz = (1.38, .34); b.va(5); b.manette = -25; b.hist = []; b.va(12); mx = max(h[1] for h in b.hist); verifie("inversion a fond par 45 C", mx / b.th() < 83.5, "Ng %.1f, corrige %.1f, maxi corrige %.1f" % (b.n1, b.n1 / b.th(), mx / b.th()))
    # en vol
    a.sol = 0; a.vole = dict(ias=120, vsol=120); a.va(10); verifie("ralenti de vol", abs(a.n1 - 70) < .3, "Ng %.1f (film 70,0), couple %.1f %% (film 3-6)" % (a.n1, a.hist[-1][2])); a.manette = 50; a.va(12); c50 = a.hist[-1][2]; verifie("manette lineaire en vol", abs(c50 - 50) < 1, "50 %% -> %.1f" % c50)
    for alt, oat, mach, attendu in ((10000, -5, .35, 100), (20000, -25, .45, 100), (28000, -40, .5, None), (31000, -46, .5, None)):
        b = Avion(oat=oat, alt=alt, mach=mach, sol=0); b.feu = b.vanne = 1; b.n1 = 80; b.np = 1925; b.manette = 100; b.vole = dict(ias=170, vsol=250); b.va(40); c = b.hist[-1][2]; d = b.m["L_TRQ_DISPO"]; mx = max(h[2] for h in b.hist)
        verifie("FL%d, manette a fond" % (alt // 100), abs(c - d) < 1.2 and mx < 103.5 and (attendu is None or abs(c - attendu) < 1.2), "couple %.1f %%, disponible %.1f, Ng %.1f, ITT %.0f, correction %.2f" % (c, d, b.n1, b.m["L_ITT_C"], b.m["L_SYS_TRIM"]))
    for alt, dev, attendu in ((0, 0, 100), (0, 30, 89), (0, 37, 68), (4000, 30, 80), (8000, 20, 86), (8000, 37, 61)):
        b = Avion(oat=15 - .0019812 * alt + dev, alt=alt); b.feu = b.vanne = 1; b.n1 = 80; b.np = 1925; b.manette = 100; b.vole = dict(SEPAR=1); b.va(25); d = b.m["L_TRQ_DISPO"]
        verifie("separateur, %d ft, ISA%+d" % (alt, dev), abs(d - attendu) < 6 and abs(b.hist[-1][2] - d) < 1.5, "disponible %.0f %%, manuel %d %%, couple %.1f %%" % (d, attendu, b.hist[-1][2]))
    # colmatage du filtre, sommes d'usure, entretien
    b = Avion(U_FILTRE=100); b.feu = b.vanne = 1; b.n1 = 58.6; b.np = 1157; b.manette = 100; b.va(20); verifie("filtre bouche : contourne, message rouge", abs(b.hist[-1][2] - 100) < 1.5 and b.m["L_CAS_FILTRE"] == 3, "couple %.1f %%, message %d" % (b.hist[-1][2], b.m["L_CAS_FILTRE"]))
    b = Avion(); b.feu = b.vanne = 1; b.n1 = 90; b.np = 1925; b.sol = 0; b.manette = 85; b.vole = dict(ias=170, vsol=250); b.va(20); m = b.m; av = {k: m["L_" + k] for k, _ in source.GARDEES}; b.va(120); us = {k: (m["L_" + k] - av[k]) * 30 for k in av if k.startswith("U_") and m["L_" + k] != av[k]}
    verifie("usure par heure de croisiere", 0.9 < us["U_H_MOT"] < 1.1 and us["U_CHAUD"] < .2, " ".join("%s %.3f" % (k[2:], v) for k, v in us.items()))
    b.sol = 1; b.vole = dict(ias=80, vsol=75, TOUCHER=7.5, ROUE_G=390, ROUE_D=390, FREIN_G=60, FREIN_D=60); b.manette = 0; b.va(5); verifie("atterrissage dur compte (450 ft/min)", m["L_U_ATTER"] == 1 and m["L_U_DURS"] == 1, "pneu gauche %.2f %%, avant %.2f %%, frein %.3f %%" % (m["L_U_PNEU_G"], m["L_U_PNEU_N"], m["L_U_FREIN_G"]))
    m["L_ENTRETIEN_ORDRE"] = 2; b.va(.5); r1 = m["L_ENTRETIEN_REPONSE"]; b.vole = dict(ias=0, vsol=0); m["L_ENTRETIEN_ORDRE"] = 2; b.va(.5); r2 = m["L_ENTRETIEN_REPONSE"]; b.vanne = 0; b.arret = 1; b.va(80); m["L_ENTRETIEN_ORDRE"] = 2; b.va(.5); r3 = m["L_ENTRETIEN_REPONSE"]
    verifie("entretien : refuse en roulant, moteur en marche", (r1, r2, r3) == (-1, -2, 2) and m["L_U_PNEU_G"] == 0 and m["L_U_FREIN_G"] > 0, "reponses %d %d %d ; pneu %.2f, frein %.3f" % (r1, r2, r3, m["L_U_PNEU_G"], m["L_U_FREIN_G"]))
    m["L_ENTRETIEN_ORDRE"] = 99; b.va(.5); verifie("remise a neuf", all(m["L_" + k] == 0 for k, _ in source.GARDEES if k[:2] == "U_" and k not in ("U_ACTIF", "U_VITESSE")) and m["L_ENTRETIEN_ORDRE"] == 0, "tout a zero")
    # vibrations
    b = Avion(); b.feu = b.vanne = 1; b.n1 = 58.6; L = []
    for np_ in (300, 500, 640, 800, 1157, 1925):
        b.np = np_; m = b.m; m["A_NP"] = np_
        for i in range(60):
            m["A_TEMPS"] = b.t = b.t + 1 / 30; m["A_FEU"] = 1; m["A_ALPHA_D"] = 16; m["A_SOL"] = 1; m["A_SURFACE"] = 4; m.tourne(dict((n, c) for n, _, c in CODE)["SYS_VIBRATIONS"])
        L.append((np_, m["L_VIB_HELICE"], m["L_VIB_RESON"], m["L_VIB_NIV"]))
    verifie("vibrations : pointe au passage de 640 tr/min", max(L, key=lambda x: x[2])[0] == 640, " ".join("%d:%.1f/%.1f/%.1f" % x for x in L))
    print("%d controles, %d reussis" % (len(R), sum(R)))
