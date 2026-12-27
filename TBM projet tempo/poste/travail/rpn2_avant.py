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


class Fin(Exception): pass


class Rpn:
    def __init__(s, v=None, macros=None, defauts=0.0): s.v = dict(v or {}); s.k = []; s.b = []; s.macros = macros or {}; s.p = []; s.lues = set(); s.ecrites = set(); s.quand = {}; s.defauts = defauts; s.inconnus = set()

    def jetons(s, code):
        code = html.unescape(code); n = 0
        while "@" in code and n < 20:
            c2 = re.sub(r"@([A-Za-z0-9_]+)", lambda m: s.macros.get(m.group(1).lower(), "\0" + m.group(1)), code); n += 1
            if c2 == code: break
            code = c2
        code = code.replace("\0", "@"); return [m for m in JETON.finditer(code) if not m.group(0).startswith("(*")]

    def execute(s, code, *p):
        s.p = list(p) or s.p; J = s.jetons(code); s.P, s.R = [], [0.0] * 100
        try: s.bloc(J, 0)
        except Fin: pass
        return s.P

    def saute(s, J, i):
        n = 1
        while n: n += {"if{": 1, "els{": 1, "}": -1}.get(J[i].group(6), 0); i += 1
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
        s.inconnus.add("F:" + nom); return 0.0

    def bloc(s, J, i):
        P, R = s.P, s.R; prof = 0
        while i < len(J):
            sens, genre, port, nom, chaine, acc, mot = J[i].groups(); i += 1
            if acc == "}": return i
            if acc == "if{":
                c = vrai(P.pop())
                if c: i = s.bloc(J, i)
                else: i = s.saute(J, i)
                if i < len(J) and J[i].group(6) == "els{": i = s.saute(J, i + 1) if c else s.bloc(J, i + 1)
                continue
            if chaine: P.append(chaine[1:-3] if re.search(r"'_[a-z]$", chaine) else chaine[1:-1]); continue
            if genre:
                G = genre.upper()
                if sens:
                    if G == "K": n = int(port or 1); s.k.append((nom.strip(), [P.pop() if P else None for _ in range(n)])); s.quand.get("K", lambda *a: None)(s, nom.strip(), s.k[-1][1])
                    elif G == "F":
                        f = nom.strip().lower()
                        if f in ("varo", "varl"): n = P.pop(); s.v[("O:" if f == "varo" else "L:") + str(n)] = P.pop()
                        elif f == "keyevent": n = P.pop(); s.k.append((n, [P.pop()]))
                        elif f == "inputevent": n = P.pop(); s.b.append((n, [P.pop() if P else None]))
                        else: s.inconnus.add(">F:" + nom)
                    elif G in "BH": n = int(port) if port else 1; A = [P.pop() for _ in range(min(n, len(P)))] if (port or P) else []; s.b.append((nom.strip(), A)); s.quand.get("B", lambda *a: None)(s, nom.strip(), A)
                    else: n = G + ":" + nom.split(",")[0].strip(); s.v[n] = P.pop(); s.ecrites.add(n)
                else: P.append(s.lit(genre, port, nom))
                continue
            m = re.fullmatch(r"(sp|s|l)(\d+)", mot)
            if m:
                q, r = m.group(1), int(m.group(2))
                if q == "l": P.append(R[r])
                else: R[r] = P[-1]; P.pop() if q == "sp" else None
                continue
            m = re.fullmatch(r"p(\d+)", mot)
            if m: P.append(s.p[int(m.group(1))] if int(m.group(1)) < len(s.p) else 0.0); continue
            m = re.fullmatch(r":(\d+)", mot)
            if m: continue
            m = re.fullmatch(r"g(\d+)", mot)
            if m:
                # saut vers une etiquette du meme texte (profondeur quelconque) : on repart de l'etiquette
                L = [k for k, j in enumerate(J) if j.group(7) == ":" + m.group(1)]
                if not L: raise ValueError("etiquette " + mot)
                s.bloc(J, L[0] + 1) if False else None; s._saut(J, L[0] + 1); raise Fin
            if mot == "quit": raise Fin
            if not s.simple(mot):
                try: P.append(float(int(mot, 16)) if mot.lower().startswith("0x") else float(mot))
                except ValueError: s.inconnus.add(mot)
        return i

    def _saut(s, J, i):
        while i < len(J):
            i = s.bloc(J, i)                                                 # une accolade fermante ouverte avant l'etiquette est simplement franchie
            if i < len(J) and J[i].group(6) == "els{": i = s.saute(J, i + 1)

    def simple(s, mot):
        P = s.P; m = mot.lower() if mot not in ("d", "p", "r", "b", "c") else mot
        un = {"!": lambda a: float(not vrai(a)), "not": lambda a: float(not vrai(a)), "neg": lambda a: -num(a), "/-/": lambda a: -num(a), "abs": lambda a: abs(num(a)), "flr": lambda a: float(math.floor(num(a))), "int": lambda a: float(math.floor(num(a))), "near": lambda a: float(math.floor(num(a) + .5)), "ceil": lambda a: float(math.ceil(num(a))), "dnor": lambda a: num(a) % 360, "sqrt": lambda a: math.sqrt(max(num(a), 0)), "sin": lambda a: math.sin(num(a)), "cos": lambda a: math.cos(num(a)), "tan": lambda a: math.tan(num(a)), "dgrd": lambda a: math.radians(num(a)), "rddg": lambda a: math.degrees(num(a)), "++": lambda a: num(a) + 1, "--": lambda a: num(a) - 1, "uc": lambda a: str(a).upper(), "lc": lambda a: str(a).lower(), "sign": lambda a: float((num(a) > 0) - (num(a) < 0)), "exp": lambda a: math.exp(num(a)), "log": lambda a: math.log(max(num(a), 1e-300)), "slen": lambda a: float(len(str(a)))}
        eg = lambda a, b: (a == b) if isinstance(a, str) and isinstance(b, str) else abs(num(a) - num(b)) < 1e-9
        de = {"+": lambda a, b: num(a) + num(b), "-": lambda a, b: num(a) - num(b), "*": lambda a, b: num(a) * num(b), "/": lambda a, b: num(a) / num(b) if num(b) else 0.0, "%": lambda a, b: math.fmod(num(a), num(b)) if num(b) else 0.0, "min": lambda a, b: min(num(a), num(b)), "max": lambda a, b: max(num(a), num(b)), "and": lambda a, b: float(vrai(a) and vrai(b)), "&&": lambda a, b: float(vrai(a) and vrai(b)), "or": lambda a, b: float(vrai(a) or vrai(b)), "||": lambda a, b: float(vrai(a) or vrai(b)), "xor": lambda a, b: float(vrai(a) != vrai(b)), "==": lambda a, b: float(eg(a, b)), "!=": lambda a, b: float(not eg(a, b)), "<": lambda a, b: float(num(a) < num(b)), ">": lambda a, b: float(num(a) > num(b)), "<=": lambda a, b: float(num(a) <= num(b)), ">=": lambda a, b: float(num(a) >= num(b)), "pow": lambda a, b: num(a) ** num(b), "scat": lambda a, b: str(a) + str(b), "&": lambda a, b: float(int(num(a)) & int(num(b))), "|": lambda a, b: float(int(num(a)) | int(num(b))), "<<": lambda a, b: float(int(num(a)) << int(num(b))), ">>": lambda a, b: float(int(num(a)) >> int(num(b))), "scmp": lambda a, b: float((str(a) > str(b)) - (str(a) < str(b))), "scmi": lambda a, b: float((str(a).lower() > str(b).lower()) - (str(a).lower() < str(b).lower()))}
        if m in un: P.append(un[m](P.pop())); return True
        if m in de: b, a = P.pop(), P.pop(); P.append(de[m](a, b)); return True
        if m == "?": c, b, a = P.pop(), P.pop(), P.pop(); P.append(a if vrai(c) else b); return True
        if m == "rng": x, h, l = num(P.pop()), num(P.pop()), num(P.pop()); P.append(float(l <= x <= h)); return True
        if m == "case":
            x = int(num(P.pop())); n = int(num(P.pop())); L = [P.pop() for _ in range(n)]; P.append(L[x] if 0 <= x < n else 0.0); return True      # l'indice 0 est la derniere valeur empilee
        if m == "d": P.append(P[-1]); return True
        if m == "p": P.pop(); return True
        if m == "r": P[-1], P[-2] = P[-2], P[-1]; return True
        if m == "c": P.clear(); return True
        return False
