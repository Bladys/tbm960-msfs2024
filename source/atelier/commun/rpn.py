# -*- coding: utf-8 -*-
"""Petit simulateur des codes RPN de MSFS (notation polonaise inverse), pour essayer un comportement sans le simulateur : r = Rpn(variables) ; r.execute(code) -> pile.
Compris : nombres, + - * / % min max neg abs flr dnor and or ! == != < > <= >=, sp0/s0/l0, if{ } els{ }, lecture (A:nom, unite) (L:1:nom, unite) (E:nom, unite), ecriture (>L:1:nom, unite), evenements (>K:2:NOM) avec 'Nom'_n.
Les unites sont ignorees : les valeurs de r.v sont deja dans l'unite demandee. r.k : liste des evenements envoyes."""
import re, html, math

JETON = re.compile(r"\((>?)([A-Z]):(?:(\d+):)?([^()]*?)\)|('[^']*'_n)|(if\{|els\{|\})|(\S+)")


class Rpn:
    def __init__(self, v=None): self.v, self.k, self.lues = dict(v or {}), [], set()

    def execute(self, code):
        J = [m for m in JETON.finditer(re.sub(r"\(\*.*?\*\)", " ", html.unescape(code)))]; self.P, self.R = [], [0.0] * 50; i = self._bloc(J, 0, True); assert i == len(J), "accolade fermante de trop"; return self.P

    def _saute(self, J, i):
        n = 1
        while n: n += {"if{": 1, "els{": 1, "}": -1}.get(J[i].group(6), 0); i += 1
        return i

    def _bloc(self, J, i, fait):
        P, R = self.P, self.R
        while i < len(J):
            sens, genre, port, nom, chaine, acc, mot = J[i].groups(); i += 1
            if acc == "}": return i
            if acc == "if{":
                c = P.pop(); i = self._bloc(J, i, True) if c else self._saute(J, i)
                if i < len(J) and J[i].group(6) == "els{": i = self._saute(J, i + 1) if c else self._bloc(J, i + 1, True)
                continue
            if chaine: P.append(chaine[1:-3]); continue
            if genre:
                n = genre + ":" + nom.split(",")[0].strip()
                if genre == "K": self.k.append((nom.strip(), [P.pop() for _ in range(int(port or 1))]) if sens else None)
                elif sens: self.v[n] = P.pop()
                else: self.lues.add(n); P.append(self.v.get(n, 0.0))
                continue
            m = re.fullmatch(r"(sp|s|l)(\d+)", mot)
            if m:
                q, r = m.group(1), int(m.group(2))
                if q == "l": P.append(R[r])
                else: R[r] = P[-1]; P.pop() if q == "sp" else None
                continue
            if mot in ("!", "neg", "abs", "flr", "dnor", "d"):
                a = P.pop(); P.extend([a, a] if mot == "d" else [{"!": lambda: float(not a), "neg": lambda: -a, "abs": lambda: abs(a), "flr": lambda: math.floor(a), "dnor": lambda: a % 360}[mot]()]); continue
            if mot in ("+", "-", "*", "/", "%", "min", "max", "and", "or", "==", "!=", "<", ">", "<=", ">="):
                b, a = P.pop(), P.pop(); P.append(float({"+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b, "/": lambda: a / b, "%": lambda: a % b, "min": lambda: min(a, b), "max": lambda: max(a, b), "and": lambda: bool(a) and bool(b), "or": lambda: bool(a) or bool(b), "==": lambda: abs(a - b) < 1e-9, "!=": lambda: abs(a - b) >= 1e-9, "<": lambda: a < b, ">": lambda: a > b, "<=": lambda: a <= b, ">=": lambda: a >= b}[mot]())); continue
            P.append(float(mot))
        return i
