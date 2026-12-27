# -*- coding: utf-8 -*-
"""RPN de MSFS, plus complet que atelier/commun/rpn.py (qu'il complete, sans le remplacer) : chaines, p0..p9, ?, near, etiquettes :1 g1 quit, macros @, fonctions (F:...), evenements K, B, H, et variables O/L par instance."""
import html, math, re

JETON = re.compile(r"\(\*.*?\*\)|\((>?)([A-Za-z]):(?:(\d+):)?([^()]*?)\)|('(?:[^'\\]|\\.)*'(?:_[a-z])?)|(if\{|els\{|\})|(\S+)", re.S)


def num(x):
    if isinstance(x, str):
        try: return float(x)
        except ValueError: return 0.0
    return float(x)


def vrai(x): return x not in ("", "0", 0, 0.0, None, False)


UN = {"!": lambda a: float(not vrai(a)), "not": lambda a: float(not vrai(a)), "neg": lambda a: -num(a), "/-/": lambda a: -num(a), "abs": lambda a: abs(num(a)), "flr": lambda a: float(math.floor(num(a))), "int": lambda a: float(math.floor(num(a))), "near": lambda a: float(math.floor(num(a) + .5)), "ceil": lambda a: float(math.ceil(num(a))), "dnor": lambda a: num(a) % 360, "sqrt": lambda a: math.sqrt(max(num(a), 0)), "sin": lambda a: math.sin(num(a)), "cos": lambda a: math.cos(num(a)), "tan": lambda a: math.tan(num(a)), "dgrd": lambda a: math.radians(num(a)), "rddg": lambda a: math.degrees(num(a)), "++": lambda a: num(a) + 1, "--": lambda a: num(a) - 1, "uc": lambda a: str(a).upper(), "lc": lambda a: str(a).lower(), "sign": lambda a: float((num(a) > 0) - (num(a) < 0)), "exp": lambda a: math.exp(num(a)), "log": lambda a: math.log(max(num(a), 1e-300)), "slen": lambda a: float(len(str(a))), "~": lambda a: float(~int(num(a))), "asin": lambda a: math.asin(max(-1, min(1, num(a)))), "acos": lambda a: math.acos(max(-1, min(1, num(a)))), "atg": lambda a: math.atan(num(a)), "sqr": lambda a: num(a) ** 2}
EG = lambda a, b: (a == b) if isinstance(a, str) and isinstance(b, str) else num(a) == num(b)
DE = {"+": lambda a, b: num(a) + num(b), "-": lambda a, b: num(a) - num(b), "*": lambda a, b: num(a) * num(b), "/": lambda a, b: num(a) / num(b) if num(b) else 0.0, "%": lambda a, b: math.fmod(num(a), num(b)) if num(b) else 0.0, "min": lambda a, b: min(num(a), num(b)), "max": lambda a, b: max(num(a), num(b)), "and": lambda a, b: float(vrai(a) and vrai(b)), "&&": lambda a, b: float(vrai(a) and vrai(b)), "or": lambda a, b: float(vrai(a) or vrai(b)), "||": lambda a, b: float(vrai(a) or vrai(b)), "xor": lambda a, b: float(vrai(a) != vrai(b)), "==": lambda a, b: float(EG(a, b)), "!=": lambda a, b: float(not EG(a, b)), "<": lambda a, b: float(num(a) < num(b)), ">": lambda a, b: float(num(a) > num(b)), "<=": lambda a, b: float(num(a) <= num(b)), ">=": lambda a, b: float(num(a) >= num(b)), "pow": lambda a, b: num(a) ** num(b), "atg2": lambda a, b: math.atan2(num(a), num(b)), "pmod": lambda a, b: num(a) % abs(num(b)) if num(b) else 0.0, "symb": lambda a, b: str(a)[int(num(b)):][:1], "scat": lambda a, b: str(a) + str(b), "&": lambda a, b: float(int(num(a)) & int(num(b))), "|": lambda a, b: float(int(num(a)) | int(num(b))), "<<": lambda a, b: float(int(num(a)) << int(num(b))), ">>": lambda a, b: float(int(num(a)) >> int(num(b))), "scmp": lambda a, b: float((str(a) > str(b)) - (str(a) < str(b))), "scmi": lambda a, b: float((str(a).lower() > str(b).lower()) - (str(a).lower() < str(b).lower()))}


class Fin(Exception): pass


VIDE = {}                                                                   # un seul dictionnaire vide : la cle du cache reste la meme


class Rpn:
    def __init__(s, v=None, macros=None, defauts=0.0): s.v = dict(v or {}); s.k = []; s.b = []; s.macros = macros or VIDE; s.p = []; s.lues = set(); s.ecrites = set(); s.quand = {}; s.defauts = defauts; s.inconnus = set()

    CACHE = {}

    def jetons(s, code):
        """decoupe le code une seule fois ; chaque jeton : (sorte, ...)"""
        cle = (code, id(s.macros)); L = Rpn.CACHE.get(cle)
        if L is not None: return L
        c0 = code; code = html.unescape(code); n = 0
        while "@" in code and n < 20:
            c2 = re.sub(r"@([A-Za-z0-9_]+)", lambda m: s.macros.get(m.group(1).lower(), "\0" + m.group(1)), code); n += 1
            if c2 == code: break
            code = c2
        code = code.replace("\0", "@"); L = []
        for m in JETON.finditer(code):
            if m.group(0).startswith("(*"): continue
            sens, genre, port, nom, chaine, acc, mot = m.groups()
            if acc: L.append((acc,))
            elif chaine: L.append(("ch", chaine[1:-3] if re.search(r"'_[a-z]$", chaine) else chaine[1:-1]))
            elif genre: L.append(("ecr" if sens else "lec", genre.upper(), port, nom))
            else:
                for motif, sorte in ((r"(sp|s|l)(\d+)", "reg"), (r"()p(\d+)", "par"), (r"():(\d+)", "eti"), (r"()g(\d+)", "saut")):
                    r = re.fullmatch(motif, mot)
                    if r: L.append((sorte, r.group(1), int(r.group(2)))); break
                else: L.append(("quit",) if mot == "quit" else ("mot", mot))
        Rpn.CACHE[(c0, id(s.macros))] = L; return L

    def execute(s, code, *p):
        s.p = list(p) or s.p; J = s.jetons(code); s.P, s.R = [], [0.0] * 100
        try: s.bloc(J, 0)
        except Fin: pass
        return s.P

    def saute(s, J, i):
        n = 1
        while n: n += {"if{": 1, "els{": 1, "}": -1}.get(J[i][0], 0); i += 1
        return i

    def lit(s, genre, port, nom):
        n = genre.upper() + ":" + nom.split(",")[0].strip()
        if genre.upper() == "F": return s.fonction(nom)
        s.lues.add(n); u = nom.split(",")[1].strip().lower() if "," in nom else ""; v = s.v.get(n + ", " + u, s.v.get(n, s.defauts)); return v(s) if callable(v) else v

    def fonction(s, nom):
        f = nom.split(",")[0].strip().lower(); P = s.P
        if f == "clamp": c, b, a = num(P.pop()), num(P.pop()), num(P.pop()); return min(max(a, b), c)
        if f == "lerp": b, a, t = num(P.pop()), num(P.pop()), num(P.pop()); return a + (b - a) * t
        if f == "ratio": b, a, t = num(P.pop()), num(P.pop()), num(P.pop()); return (t - a) / (b - a)
        if f == "maprange": d, c, b, a, x = [num(P.pop()) for _ in range(5)]; return c + (d - c) * min(max((x - a) / (b - a), 0), 1)
        if f == "format": g = P.pop(); n = len(re.findall(r"%[^%]*?[dfsx]", g.replace("%%", ""))); A = [P.pop() for _ in range(n)][::-1]; g2 = re.findall(r"%[^%a-zA-Z]*([dfsx])", g.replace("%%", "")); A = [int(num(a)) if t in "dx" else num(a) if t == "f" else str(a) for a, t in zip(A, g2)]; return g % tuple(A)
        if f in ("varo", "varl"): return s.v.get(("O:" if f == "varo" else "L:") + str(P.pop()), s.defauts)
        if f == "animpos": return s.v.get("ANIM:" + str(P.pop()), 0.0)
        if f == "packageversion": return 1.0
        if f == "inputaction": P.pop(); P.pop(); return 0.0          # touche de manette de jeu : aucune n'est tenue dans les essais
        s.inconnus.add("F:" + nom); return 0.0

    def bloc(s, J, i):
        P, R = s.P, s.R
        while i < len(J):
            j = J[i]; k = j[0]; i += 1
            if k == "}": return i
            if k == "if{":
                c = vrai(P.pop()); i = s.bloc(J, i) if c else s.saute(J, i)
                if i < len(J) and J[i][0] == "els{": i = s.saute(J, i + 1) if c else s.bloc(J, i + 1)
            elif k == "ch": P.append(j[1])
            elif k == "lec": P.append(s.lit(j[1], j[2], j[3]))
            elif k == "reg":
                if j[1] == "l": P.append(R[j[2]])
                else:
                    R[j[2]] = P[-1]
                    if j[1] == "sp": P.pop()
            elif k == "mot":
                if not s.simple(j[1]):
                    try: P.append(float(int(j[1], 16)) if j[1].lower().startswith("0x") else float(j[1]))
                    except ValueError: s.inconnus.add(j[1])
            elif k == "ecr": s.ecrit(*j[1:])
            elif k == "par": P.append(s.p[j[2]] if j[2] < len(s.p) else 0.0)
            elif k == "eti": pass
            elif k == "saut":                                                # saut vers une etiquette du meme texte (profondeur quelconque) : on repart de l'etiquette
                L = [n for n, x in enumerate(J) if x[0] == "eti" and x[2] == j[2]]
                if not L: raise ValueError("etiquette g%d" % j[2])
                s._saut(J, L[0] + 1); raise Fin
            elif k == "quit": raise Fin
            elif k == "els{": raise ValueError("els{ sans if{")
        return i

    def ecrit(s, G, port, nom):
        P = s.P
        if G == "K": n = int(port or 1); s.k.append((nom.strip(), [P.pop() if P else None for _ in range(n)])); s.quand.get("K", lambda *a: None)(s, nom.strip(), s.k[-1][1])
        elif G == "F":
            f = nom.strip().lower()
            if f in ("varo", "varl"): n = P.pop(); s.v[("O:" if f == "varo" else "L:") + str(n)] = P.pop()
            elif f == "keyevent": n = P.pop(); s.k.append((n, [P.pop()]))
            elif f == "inputevent": n = P.pop(); s.b.append((n, [P.pop() if P else None]))
            else: s.inconnus.add(">F:" + nom)
        elif G in "BH": n = int(port) if port else 1; A = [P.pop() for _ in range(min(n, len(P)))] if (port or P) else []; s.b.append((nom.strip(), A)); s.quand.get("B", lambda *a: None)(s, nom.strip(), A)
        else: n = G + ":" + nom.split(",")[0].strip(); s.v[n] = P.pop(); s.ecrites.add(n)

    def _saut(s, J, i):
        while i < len(J):
            i = s.bloc(J, i)                                                 # une accolade fermante ouverte avant l'etiquette est simplement franchie
            if i < len(J) and J[i][0] == "els{": i = s.saute(J, i + 1)

    def simple(s, mot):
        P = s.P; m = mot.lower() if mot not in ("d", "p", "r", "b", "c") else mot
        if m in UN: P.append(UN[m](P.pop())); return True
        if m in DE: b, a = P.pop(), P.pop(); P.append(DE[m](a, b)); return True
        if m == "?": c, b, a = P.pop(), P.pop(), P.pop(); P.append(a if vrai(c) else b); return True
        if m == "rng": x, h, l = num(P.pop()), num(P.pop()), num(P.pop()); P.append(float(l <= x <= h)); return True
        if m == "case":
            x = int(num(P.pop())); n = int(num(P.pop())); L = [P.pop() for _ in range(n)]; P.append(L[x] if 0 <= x < n else 0.0); return True      # l'indice 0 est la derniere valeur empilee
        if m == "pi": P.append(math.pi); return True
        if m == "ssub": n, d, a = int(num(P.pop())), int(num(P.pop())), str(P.pop()); P.append(a[d:d + n]); return True
        if m == "d": P.append(P[-1]); return True
        if m == "p": P.pop(); return True
        if m == "r": P[-1], P[-2] = P[-2], P[-1]; return True
        if m == "c": P.clear(); return True
        return False
