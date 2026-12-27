# -*- coding: utf-8 -*-
"""Fait tourner TBM960_POSTE.xml sans le jeu : gabarits developpes (developpe.py), clics, evenements B, boucles, contre un modele simple des systemes de l'avion et les automatismes deja presents (helice, train, aile, fuselage, exterieur).
python simule.py : joue les scenarios et ecrit le compte rendu. Les evenements K prennent effet une image plus tard, comme dans le jeu."""
import re, sys, glob, os, random
import xml.etree.ElementTree as ET
import developpe as D, rpn2

R = "H:/TBM 980/TBM 960/"; T = R + "TBM projet tempo/"; F = T + "poste/sortie/model/TBM960_POSTE.xml"
PAQ = R + "paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/"
AUTRES = [T + "avion/projet/model/" + n for n in ("TBM960_HELICE.xml", "TBM960_TRAIN.xml", "TBM960_AILE_GAUCHE.xml", "TBM960_FUSELAGE.xml")] + [PAQ + "common/model/exterior.xml"]
un = lambda t: re.sub(r"\s+", " ", (t or "").strip())


def tous(e, nom): return [x for x in e.enf if x.nom == nom] + [y for x in e.enf for y in tous(x, nom)]
def directs(e, nom): return [x for x in e.enf if x.nom == nom]


class Vues(dict):
    """variables de la seance ; celles du genre O: sont propres au composant en cours"""
    def __init__(s): super().__init__(); s.o = {}
    def _d(s, k): return s.o if isinstance(k, str) and k.startswith("O:") else None
    def get(s, k, d=None): o = s._d(k); return o.get(k, d) if o is not None else dict.get(s, k, d)
    def __getitem__(s, k): o = s._d(k); return o[k] if o is not None else dict.__getitem__(s, k)
    def __setitem__(s, k, v):
        o = s._d(k)
        if o is not None: o[k] = v
        else: dict.__setitem__(s, k, v)


class Cmp: pass


def charge(f=F):
    k, d, out = D.charge(f); assert not d.notes, d.notes[:3]; C = {}
    for c in [x for x in tous(out, "Component") if x.att.get("ID")]:
        i = c.att["ID"]
        if c not in directs(directs(out, "CompileBehaviors")[0] if directs(out, "CompileBehaviors") else out, "Component"): continue
        q = Cmp(); q.id = i; q.o = {}; q.presets = {}; q.boucles = []; q.clic = {}; q.anims = []; q.emis = []
        for p in tous(c, "Preset"):
            if not p.att.get("ID"): continue
            P = dict(val="", init="", Set="", Inc="", Dec="", alias={}, bulle="", unite="")
            P["bulle"] = " ".join(un(x.txt) for x in tous(p, "TTValue") if x.att.get("RPN") == "True")
            P["unite"] = "".join(un(x.txt) for v in directs(p, "Value") for x in directs(v, "Units")).lower()
            for v in directs(p, "Value"): P["val"] = "".join(un(x.txt) for x in directs(v, "Code")); P["init"] = "".join(un(x.txt) for x in directs(v, "Init"))
            for n in ("Set", "Inc", "Dec"):
                for v in directs(p, n):
                    P[n] = " ".join(un(x.txt) for x in directs(v, "Code"))
                    for b in tous(v, "Binding"):
                        if b.att.get("Alias"): P["alias"][b.att["Alias"]] = (n, [un(x.txt) for x in tous(b, "Param")])
            q.presets[p.att["ID"]] = P
        for m in tous(c, "MouseRect"):
            for n in ("IMDefault", "IMDrag"):
                for x in tous(m, "IMCodeInstances"): q.clic[n] = " ".join(un(y.txt) for y in directs(x, n))
        for u in tous(c, "Update"): q.boucles.append((u.att, un(u.txt)))
        for a in tous(c, "Animation"): q.anims.append((a.att.get("Name"), " ".join(un(x.txt) for x in tous(a, "Code"))))
        for e in tous(c, "EmissiveFactor"): q.emis.append(" ".join(un(x.txt) for x in tous(e, "Code")))
        q.vis = [" ".join(un(x.txt) for x in tous(e, "Code")) for e in tous(c, "Visibility")]; C[i] = q
    return C, k


def autres():
    L = []
    for f in AUTRES:
        for c in ET.parse(f).getroot().iter("Component"):
            for t in c.iter("UseTemplate"):
                u = t.find("UPDATE_CODE"); h = t.find("UPDATE_FREQUENCY")
                if u is not None: L.append((c.get("ID"), float(h.text) if h is not None else 30., un(u.text)))
    return L


class Vol:
    """avion simplifie : batterie, generatrice, groupe de parc, vanne, raccord, pompe, demarreur, regime, feux, train, volets, compensateurs"""
    def __init__(s, C, graine=1, **etat):
        s.C = C; s.v = Vues(); s.r = rpn2.Rpn(); s.r.v = s.v; s.t = 0.; s.n = 0; s.journal = []; s.attente = []; s.trace = []; s.calme = False; s.alea = random.Random(graine); s.phase = {}
        s.A = dict(bat=0, alt=0, ext=0, prise=0, vanne=0, racc=1, pompe=0, dem=0, all=0, comb=0, ng=0., gaz=0., sol=1, taxi=0, att=0, nav=0, ecl=0, cab=0, cof=0, rec=0, train=1, jambes=100., volets=0, vit=0., haut=0., parc=1, prof=0., dirr=0., ail=0., fg=60., fd=60., bg=0., bd=0., verrou=0, jour=1, lux=3000., decroch=0, avio=0)
        s.A.update(etat); s.r.quand["K"] = lambda r, n, a: s.attente.append((n, a)); s.r.quand["B"] = lambda r, n, a: s.b(n, a); s.aut = autres(); s.publie(); s.pub_b()

    # --- variables lues
    def publie(s):
        a = s.A; s.alim = float(bool(a["bat"] or a["ext"] or (a["alt"] and a["ng"] > 50 and a["comb"]))); V = s.v; j = a["jambes"]
        gen = float(a["alt"] and a["comb"] and a["ng"] > 50 and not a["ext"])
        for n, x in {"ELECTRICAL MASTER BATTERY:1": a["bat"], "ELECTRICAL GENERATOR SWITCH:1": a["alt"], "ELECTRICAL GENERATOR ACTIVE:1": gen, "ELECTRICAL GENERATOR VOLTAGE:1": 28. * gen, "EXTERNAL POWER AVAILABLE:1": a["prise"], "EXTERNAL POWER ON:1": a["ext"], "FUELSYSTEM VALVE SWITCH:1": a["vanne"], "FUELSYSTEM JUNCTION SETTING:1": a["racc"], "FUELSYSTEM PUMP SWITCH:1": a["pompe"], "FUELSYSTEM PUMP ACTIVE:1": float(a["pompe"] and s.alim),
                     "GENERAL ENG STARTER:1": a["dem"], "GENERAL ENG STARTER ACTIVE:1": float(a["dem"] and s.alim), "TURB ENG IGNITION SWITCH EX1:1": a["all"], "TURB ENG IS IGNITING:1": float(a["all"] == 2 or (a["all"] == 1 and a["dem"])), "GENERAL ENG COMBUSTION:1": a["comb"], "TURB ENG N1:1": a["ng"], "GENERAL ENG THROTTLE LEVER POSITION:1": a["gaz"], "SIM ON GROUND": a["sol"], "LIGHT TAXI:'CircuitPhareTrain'_n": a["taxi"], "LIGHT LANDING:'CircuitAtterrissage'_n": a["att"], "LIGHT NAV:'CircuitNavigation'_n": a["nav"],
                     "LIGHT STROBE:'CircuitEclats'_n": a["ecl"], "LIGHT RECOGNITION:'CircuitCabine'_n": a["cab"], "LIGHT LOGO:'CircuitCoffre'_n": a["cof"], "GEAR HANDLE POSITION": a["train"], "GEAR CENTER POSITION": j, "GEAR LEFT POSITION": j, "GEAR RIGHT POSITION": j, "GEAR TOTAL PCT EXTENDED": j, "FLAPS HANDLE INDEX": a["volets"], "AIRSPEED INDICATED": a["vit"], "PLANE ALT ABOVE GROUND MINUS CG": a["haut"], "BRAKE PARKING POSITION": a["parc"], "ELEVATOR TRIM PCT": a["prof"], "RUDDER TRIM PCT": a["dirr"],
                     "AILERON TRIM PCT": a["ail"], "FUELSYSTEM TANK QUANTITY:1": a["fg"], "FUELSYSTEM TANK QUANTITY:2": a["fd"], "BRAKE LEFT POSITION EX1": a["bg"], "BRAKE RIGHT POSITION EX1": a["bd"], "GENERAL ENG OIL PRESSURE:1": 100. if a["ng"] > 40 else a["ng"], "PROP RPM:1": 1600. if a["comb"] else 0., "TURB ENG ITT:1": 600. if a["comb"] else 20., "ENG TORQUE:1": 24.42 * max(0., a["gaz"]) if a["comb"] else 0., "GROUND VELOCITY": a["vit"], "STALL WARNING": a["decroch"], "VERTICAL SPEED": 0., "AMBIENT LIGHT SENSOR": a["lux"], "PROP FEATHER SWITCH:1": 0.}.items(): V["A:" + n] = float(x)
        for c in ("CircuitPanneau", "CircuitTrain", "CircuitVolets"): V["A:CIRCUIT ON:'%s'_n" % c] = s.alim
        V["A:CIRCUIT ON:'CircuitAvionique'_n"] = float(s.alim and a["avio"]); V["A:AVIONICS MASTER SWITCH:1"] = float(a["avio"]); V["A:ELECTRICAL BUS VOLTAGE:'BusPrincipal'_n"] = 24.5 * s.alim
        V["A:FLAPS HANDLE INDEX, number"] = float(a["volets"]); V["A:GENERAL ENG THROTTLE LEVER POSITION:1, position 16k"] = a["gaz"] / 100 * 16384; V["E:SIMULATION TIME"] = s.t; V["E:TIME OF DAY"] = float(a["jour"]); V["A:ANIMATION DELTA TIME"] = 1 / 30.; V["A:SIM DISABLED"] = 0.

    def b(s, nom, a):
        """evenement d'entree B : trouve la commande et execute son code"""
        for q in s.C.values():
            for i, P in q.presets.items():
                for n in ("Set", "Inc", "Dec"):
                    if nom == i + "_" + n: s.trace.append((round(s.t, 2), "B", nom, a)); return s.code(q, P[n], *a)
                if nom in P["alias"]: n, p = P["alias"][nom]; s.trace.append((round(s.t, 2), "B", nom, a)); return s.code(q, P[n], *[s.vaut(q, x) for x in p])
        s.journal.append("evenement B inconnu " + nom)

    def vaut(s, q, c):
        o, r = s.v.o, rpn2.Rpn(); r.v = s.v; s.v.o = q.o; x = r.execute(c); s.v.o = o; return float(x[-1])

    def vaut2(s, q, c):
        o, r = s.v.o, rpn2.Rpn(); r.v = s.v; s.v.o = q.o; x = r.execute(c); s.v.o = o; s.r.inconnus |= r.inconnus; return x[-1] if x else None

    def code(s, q, c, *p):
        """execute un code dans le contexte d'un composant, puis remet a jour les valeurs B"""
        if not c: return
        o, r = s.v.o, s.r; s.v.o = q.o if q is not None else {}; garde = (r.p, getattr(r, "P", []), getattr(r, "R", [])); r.p = []
        try: r.execute(c, *p) if p else r.execute(c, 0.)
        finally: s.v.o = o; r.p, r.P, r.R = garde
        if not s.calme: s.pub_b()

    def pub_b(s):
        for q in s.C.values():
            for i, P in q.presets.items():
                if P["val"]:
                    o, r = s.v.o, rpn2.Rpn(); r.v = s.v; s.v.o = q.o
                    x = r.execute(P["val"]); s.v.o = o
                    if x:
                        dict.__setitem__(s.v, "B:" + i, x[-1])
                        if P["unite"] == "position 16k": dict.__setitem__(s.v, "B:" + i + ", percent over 100", x[-1] / 16384); dict.__setitem__(s.v, "B:" + i + ", percent", x[-1] / 163.84)

    # --- ordres au simulateur
    def k(s, n, a):
        A = s.A; x = [float(y) if not isinstance(y, str) else y for y in a if y is not None]; s.trace.append((round(s.t, 2), "K", n, x)); v = x[0] if x else 0.
        if n == "MASTER_BATTERY_ON": A["bat"] = 1
        elif n == "MASTER_BATTERY_OFF": A["bat"] = 0
        elif n == "AVIONICS_MASTER_SET": A["avio"] = int(v)
        elif n == "ALTERNATOR_ON": A["alt"] = 1
        elif n == "ALTERNATOR_OFF": A["alt"] = 0
        elif n == "SET_EXTERNAL_POWER": assert x[0] == "GroupeParc", x; A["ext"] = int(bool(x[1] and A["prise"]))
        elif n == "FUELSYSTEM_VALVE_OPEN": A["vanne"] = 1
        elif n == "FUELSYSTEM_VALVE_CLOSE": A["vanne"] = 0
        elif n == "FUELSYSTEM_PUMP_SET": assert x[0] == 1, x; A["pompe"] = int(x[1])
        elif n == "FUELSYSTEM_JUNCTION_SET": assert x[0] == 1, x; A["racc"] = int(x[1])
        elif n == "TURBINE_IGNITION_SWITCH_SET1": A["all"] = int(v)
        elif n == "STARTER1_SET": A["dem"] = int(v)
        elif n in ("TAXI_LIGHTS_SET", "LANDING_LIGHTS_SET", "NAV_LIGHTS_SET", "STROBES_SET", "RECOGNITION_LIGHTS_SET", "LOGO_LIGHTS_SET"): c = {"CircuitPhareTrain": "taxi", "CircuitAtterrissage": "att", "CircuitNavigation": "nav", "CircuitEclats": "ecl", "CircuitCabine": "cab", "CircuitCoffre": "cof", "CircuitReconnaissance": "rec"}[x[1]]; A[c] = int(bool(x[0]))
        elif n == "GEAR_SET": A["train"] = 1 if A["sol"] else int(v)
        elif n == "PARKING_BRAKE_SET": A["parc"] = int(v)
        elif n == "ELEVATOR_TRIM_SET": A["prof"] = max(-16383., min(16384., v))
        elif n == "RUDDER_TRIM_SET_EX1": A["dirr"] = v
        elif n == "AILERON_TRIM_SET_EX1": A["ail"] = v
        elif n == "AXIS_LEFT_BRAKE_SET": A["bg"] = (v + 16383) / 32766 * 100
        elif n == "AXIS_RIGHT_BRAKE_SET": A["bd"] = (v + 16383) / 32766 * 100
        elif n == "THROTTLE1_SET": A["gaz"] = v / 16384 * 100
        elif n == "AUTOPILOT_OFF": pass
        else: s.journal.append("ordre non prevu " + n)

    def moteur(s, dt):
        A = s.A
        if A["dem"] and s.alim and A["ng"] >= 46.5: A["dem"] = 0
        tourne = A["dem"] and s.alim
        if A["vanne"] and A["ng"] > 8 and (A["comb"] or tourne or A["all"] == 2): A["comb"] = 1
        if not A["vanne"] or A["ng"] < 5: A["comb"] = 0
        cible, tau = (54. + max(0, A["gaz"]) * .5, 6.) if A["comb"] else (16., 3.) if tourne else (0., 8.); A["ng"] += (cible - A["ng"]) * dt / tau
        c = 100. if A["train"] else 0.; A["jambes"] += max(-dt * 12, min(dt * 12, c - A["jambes"])) if s.alim else 0
        if "FLAPS" and isinstance(s.v.get("A:FLAPS HANDLE INDEX"), float): pass
        if A["comb"]: q = "fg" if A["racc"] == 2 else "fd" if A["racc"] == 3 else "fg"; A[q] = max(0., A[q] - 60 / 3600. * dt)

    # --- temps
    def pas(s, dt=1 / 30.):
        F_ = s.attente; s.attente = []
        for n, a in F_: s.k(n, a)
        f = s.v.get("A:FLAPS HANDLE INDEX"); s.A["volets"] = int(max(0, min(2, round(f)))) if f is not None else 0
        s.moteur(dt); s.t += dt; s.n += 1; s.publie(); s.pub_b(); s.calme = True
        for i, hz, c in s.aut: s.tourne(("X", i), hz, None, c)
        for q in s.C.values():
            for j, (att, c) in enumerate(q.boucles):
                if att.get("Once"): 
                    if (q.id, j) not in s.phase: s.phase[(q.id, j)] = 1; s.code(q, c)
                    continue
                s.tourne((q.id, j), float(att.get("Frequency", 30)), q, c)
            for i, P in q.presets.items():
                if P["init"] and s.n % 3 == 0: s.code(q, P["init"])
        s.calme = False; s.pub_b()

    def tourne(s, cle, hz, q, c):
        f = s.phase.get(cle); f = s.alea.random() if f is None else f + min(hz, 30.) / 30.
        if f >= 1 - 1e-9: f -= 1; s.phase[cle] = f; s.code(q, c)
        else: s.phase[cle] = f

    def attend(s, sec):
        for _ in range(int(round(sec * 30))): s.pas()

    # --- joueur
    def clic(s, ident, ev="WheelUp", y=.5, x=0., tenu=0., mode="IMDefault"):
        q = s.C[ident]; V = s.v; V["M:Event"] = ev; V["M:RelativeY"] = y; V["M:RelativeX"] = x; V["M:InputType"] = 0.; s.trace.append((round(s.t, 2), "clic", ident, ev)); s.code(q, q.clic[mode])
        if ev == "Lock": s.attend(tenu or .1); V["M:Event"] = "Unlock"; s.code(q, q.clic[mode])
        s.pas()

    def met(s, preset, pos, laisse=.5):
        """met une commande a une position nommee, comme le ferait un clic ou une touche affectee"""
        s.b(preset + "_" + pos, []); s.attend(laisse)

    def cmd(s, n): return s.v.get("L:TBM960_" + n, 0.)
    def pct(s, ident): q = s.C[ident]; o = s.v.o; s.v.o = q.o; r = rpn2.Rpn(); r.v = s.v; x = {n: round(float(r.execute(c)[-1]), 1) for n, c in q.anims}; s.v.o = o; return x
    def lampe(s, ident): q = s.C[ident]; o = s.v.o; s.v.o = q.o; r = rpn2.Rpn(); r.v = s.v; x = float(r.execute(q.emis[0])[-1]); s.v.o = o; return x
    def visible(s, ident): q = s.C[ident]; o = s.v.o; s.v.o = q.o; r = rpn2.Rpn(); r.v = s.v; x = float(r.execute(q.vis[0])[-1]); s.v.o = o; return bool(x)
    def ordres(s, depuis=0.): return [(t, n, a) for t, g, n, a in s.trace if g == "K" and t >= depuis]
