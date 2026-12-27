# -*- coding: utf-8 -*-
"""Essais des systemes hors du jeu. 1) la traduction RPN donne-t-elle les memes nombres que la source Python ? 2) scenarios : depart normal, interruptions, montee en puissance, altitude, usure, entretien."""
import sys, math, random, html, re
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/systemes"); sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils")
import rpnc, source
rpnc.TABLES.update(source.TABLES)


class Rpn:
    """petit evaluateur RPN independant, pour le code produit par rpnc"""
    def __init__(s, monde): s.m = monde
    def tourne(s, texte):
        t = html.unescape(texte); s.st = []; s.reg = {}
        J = re.findall(r"\(>?[^()]*\)|if\{|els\{|\}|[^\s()]+", t); s.J = J; s.bloc(0, len(J)); assert not s.st, ("pile non vide", s.st)
    def fin(s, i):
        n = 1
        while n:
            i += 1
            if s.J[i] in ("if{", "els{"): n += 1
            elif s.J[i] == "}": n -= 1
        return i
    def bloc(s, i, fin):
        st = s.st
        while i < fin:
            j = s.J[i]
            if j == "if{":
                c = st.pop(); f = s.fin(i)
                if c: s.bloc(i + 1, f)
                i = f + 1
                if i < fin and s.J[i] == "els{":
                    g = s.fin(i)
                    if not c: s.bloc(i + 1, g)
                    i = g + 1
                continue
            if j.startswith("(>"):
                nom = j[2:-1]
                if nom.startswith("K:"): s.m.evts.append((nom[2:], st.pop()))
                else: s.m.pose(nom, st.pop())
            elif j.startswith("("): st.append(s.m.lit(j[1:-1]))
            elif re.fullmatch(r"sp\d+", j): s.reg[int(j[2:])] = st.pop()
            elif re.fullmatch(r"l\d+", j): st.append(s.reg[int(j[1:])])
            elif j in ("+", "-", "*", "/", "%", "<", "<=", ">", ">=", "==", "!=", "and", "or", "min", "max", "pow"):
                b = st.pop(); a = st.pop()
                st.append({"+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b, "/": lambda: a / b, "%": lambda: math.fmod(a, b), "<": lambda: float(a < b), "<=": lambda: float(a <= b), ">": lambda: float(a > b), ">=": lambda: float(a >= b),
                           "==": lambda: float(a == b), "!=": lambda: float(a != b), "and": lambda: float(bool(a) and bool(b)), "or": lambda: float(bool(a) or bool(b)), "min": lambda: min(a, b), "max": lambda: max(a, b), "pow": lambda: a ** b}[j]())
            elif j in ("abs", "exp", "ln", "sin", "cos", "sqrt", "flr", "!", "neg"):
                a = st.pop(); st.append({"abs": abs, "exp": math.exp, "ln": math.log, "sin": math.sin, "cos": math.cos, "sqrt": math.sqrt, "flr": math.floor, "!": lambda x: float(not x), "neg": lambda x: -x}[j](a))
            elif j == "rand": st.append(0.5)
            else: st.append(float(j))
            i += 1


class MondeRpn(dict):
    def __init__(s, d): super().__init__(d); s.evts = []
    def lit(s, nom):
        nom = nom.strip()
        if nom.startswith("L:1:TBM960_"): return s.get("L_" + nom[11:].split(",")[0], 0.0)
        for k, v in source.SIM.items():
            if v == "(" + nom + ")": return s["A_" + k]
        raise KeyError(nom)
    def pose(s, nom, v):
        if nom.startswith("L:1:TBM960_"): s["L_" + nom[11:].split(",")[0]] = v; return
        for k, w in source.ECRIT.items():
            if html.unescape(w) == "(>" + nom + ")": s["A_" + k] = v; return
        raise KeyError(nom)


def traduit():
    T = {}
    for nom, hz, src in source.COMPOSANTS:
        c = rpnc.Rpnc(source.SIM, source.ECRIT); T[nom] = (hz, c.traduit(src), c)
    return T


if __name__ == "__main__":
    T = traduit(); ecr = {}; lues = set()
    for nom, (hz, t, c) in T.items():
        print("%-15s %2d Hz  %5d caracteres, %2d registres, lit %d variables du jeu, ecrit %d" % (nom, hz, len(html.unescape(t)), len(c.reg), len(c.simlues), len(c.ecrites)))
        for v in c.ecrites: ecr.setdefault(v, []).append(nom)
        lues |= c.lues
    print("ecrites par deux morceaux :", {k: v for k, v in ecr.items() if len(v) > 1})
    print("lues sans auteur ici :", sorted(lues - set(ecr)))
    random.seed(4); n = 0; pire = (0, "")
    plage = dict(TEMPS=(100, 200), FEU=(0, 1), DEMAR=(0, 1), VANNE=(0, 1), N1=(0, 104), N1C=(15, 104), COUPLE=(-50, 2700), NP=(0, 2100), MANETTE=(-25, 100), SOL=(0, 1), OAT=(-60, 45), PAMB=(280, 1030), DENS=(.0006, .0025), MACH=(0, .6), IAS=(0, 280), VSOL=(0, 120), HUILEP=(0, 180), HUILET=(-20, 120), BUS=(0, 28), PARC=(0, 1), BOUGIE=(0, 2), G=(0, 3), ALPHA=(-3, 20), ALPHA_D=(14, 18), GIVRE=(0, 40), DEGIVRE_H=(0, 1), SEPAR=(0, 1), SURFACE=(0, 24), QDYN=(0, 250), VOLETS=(0, 34), TRAIN=(0, 100), PROF=(-1, 1), GAUCH=(-1, 1), DIR=(-1, 1), TOUCHER=(0, 12))
    entiers = {"FREIN_PARC", "ETAT_SOL", "A_MOI", "FEU", "DEMAR", "VANNE", "SOL", "PARC", "BOUGIE", "DEGIVRE_H", "SURFACE", "SEPAR"}
    for nom, (hz, t, c) in T.items():
        code = compile(source.__dict__[{"SYS_MOTEUR": "MOTEUR", "SYS_SEQUENCE": "SEQUENCE", "SYS_LOI": "LOI", "SYS_MESSAGES": "MESSAGES", "SYS_USURE": "USURE", "SYS_ENTRETIEN": "ENTRETIEN", "SYS_VIBRATIONS": "VIBRATIONS", "SYS_EFFORTS": "EFFORTS", "SYS_TENUE": "TENUE", "SYS_DEBIT": "debit_960"}[nom]] if nom != "SYS_DEBIT" else source.debit_960.DEBIT, nom, "exec")
        for k in range(1500):
            d = {"A_" + s: (random.randint(*plage.get(s, (0, 100))) if s in entiers else random.uniform(*plage.get(s, (0, 100)))) for s in source.SIM}
            for v in c.lues: d["L_" + v] = random.choice([0, 1, 2, 3, 4, 5, random.uniform(0, 100), random.uniform(0, 1)])
            for v in ("SYS_T1", "SYS_T2", "SYS_T3", "SYS_T4", "SYS_T5", "SYS_T7"): d["L_" + v] = d["A_TEMPS"] - .033
            if nom == "SYS_LOI" and k % 3: d["L_FADEC_ETAT"] = 4; d["A_FEU"] = 1
            a = rpnc.Monde(source.SIM, **d); b = MondeRpn(d); a.tourne(code); Rpn(b).tourne(t)
            assert [(e, float(v)) for e, v in a.evts] == [(e, float(v)) for e, v in b.evts], (nom, a.evts, b.evts)
            for v in b:
                x, y = float(a.get(v, 0)), float(b[v]); e = abs(x - y) / max(1, abs(x)); n += 1
                if e > pire[0]: pire = (e, nom + " " + v)
                assert e < 1e-6, (nom, v, x, y)
    print("equivalence Python / RPN : %d valeurs comparees, pire ecart relatif %.1e (%s)" % (n, *pire))
