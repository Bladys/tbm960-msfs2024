# -*- coding: utf-8 -*-
"""Traduit une logique ecrite en Python simple vers le code des avions MSFS (RPN), et fait tourner la MEME source en Python pour les essais.

Ecriture permise : affectations, += -= *= /=, if / elif / else, calculs, comparaisons, and / or / not, a if c else b, min max abs exp ln sin cos sqrt pow floor, T(x, "nom") = table a segments droits (TABLES), ALEA() = hasard entre 0 et 1, K("EVENEMENT", valeur).
Noms : A_xxx = variable du simulateur (table SIM), L_xxx = variable de l'avion L:1:TBM960_xxx, les autres noms = registres s0 a s49, propres a une execution.
Les deux cotes d'un and / or sont toujours calcules : ne rien y mettre qui depende de l'ordre."""
import ast, math

PRE = "L:1:TBM960_"
TABLES = {}                              # nom : [(x, y), ...], x croissants ; valeur constante au-dela des bouts


def table_py(x, nom):
    P = TABLES[nom]
    if x <= P[0][0]: return P[0][1]
    for (a, u), (b, v) in zip(P, P[1:]):
        if x <= b: return u + (v - u) * (x - a) / (b - a)
    return P[-1][1]


BIN = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Mod: "%"}
CMP = {ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=", ast.Eq: "==", ast.NotEq: "!="}
FON = {"abs": "abs", "exp": "exp", "ln": "ln", "sin": "sin", "cos": "cos", "sqrt": "sqrt", "floor": "flr"}


def nombre(x):
    if isinstance(x, bool): return "1" if x else "0"
    t = repr(round(float(x), 10)); t = t[:-2] if t.endswith(".0") else t
    if "e" in t or "E" in t: t = ("%.12f" % x).rstrip("0")
    return t


class Rpnc:
    def __init__(s, sim, ecrit=()):
        s.sim = sim; s.ecrit = dict(ecrit); s.reg = {}; s.lues = set(); s.ecrites = set(); s.evts = set(); s.simlues = set()

    def r(s, nom, creer=False):
        if nom not in s.reg:
            if not creer: raise NameError("registre lu avant d'etre ecrit : " + nom)
            if len(s.reg) >= 50: raise ValueError("plus de 50 registres")
            s.reg[nom] = len(s.reg)
        return s.reg[nom]

    # ---- expressions
    def e(s, n):
        if isinstance(n, ast.Constant): return nombre(n.value)
        if isinstance(n, ast.Name):
            if n.id.startswith("L_"): s.lues.add(n.id[2:]); return "(%s%s, number)" % (PRE, n.id[2:])
            if n.id.startswith("A_"): s.simlues.add(n.id[2:]); return s.sim[n.id[2:]]
            return "l%d" % s.r(n.id)
        if isinstance(n, ast.BinOp): return "%s %s %s" % (s.e(n.left), s.e(n.right), BIN[type(n.op)])
        if isinstance(n, ast.UnaryOp):
            if isinstance(n.op, ast.Not): return s.e(n.operand) + " !"
            if isinstance(n.op, ast.USub): return nombre(-n.operand.value) if isinstance(n.operand, ast.Constant) else s.e(n.operand) + " neg"
        if isinstance(n, ast.BoolOp):
            L = [s.b(v) for v in n.values]; m = "and" if isinstance(n.op, ast.And) else "or"; return L[0] + " " + " ".join("%s %s" % (x, m) for x in L[1:])
        if isinstance(n, ast.Compare):
            assert len(n.ops) == 1, "une seule comparaison a la fois"; return "%s %s %s" % (s.e(n.left), s.e(n.comparators[0]), CMP[type(n.ops[0])])
        if isinstance(n, ast.IfExp): return "%s if{ %s } els{ %s }" % (s.b(n.test), s.e(n.body), s.e(n.orelse))
        if isinstance(n, ast.Call):
            f = n.func.id
            if f == "ALEA": return "rand"
            if f == "T":                                                     # y0 + somme des pentes x (x borne a chaque segment - debut du segment) ; x est garde dans un registre
                P = TABLES[n.args[1].value]; r = s.r("_t", True); L = ["%s sp%d %s" % (s.e(n.args[0]), r, nombre(P[0][1]))]
                for (a, u), (b, v) in zip(P, P[1:]):
                    if abs(v - u) > 1e-12: L.append("l%d %s max %s min %s - %s * +" % (r, nombre(a), nombre(b), nombre(a), nombre(round((v - u) / (b - a), 9))))
                return " ".join(L)
            a = [s.e(x) for x in n.args]
            if f in ("min", "max"): return a[0] + " " + " ".join("%s %s" % (x, f) for x in a[1:])
            if f == "pow": return "%s %s pow" % (a[0], a[1])
            if f in FON: assert len(a) == 1; return "%s %s" % (a[0], FON[f])
            raise ValueError("fonction inconnue : " + f)
        raise ValueError("ecriture non permise : " + ast.dump(n)[:120])

    def b(s, n):
        """valeur de verite 0 ou 1 : un simple nombre est compare a zero"""
        if isinstance(n, (ast.Compare, ast.BoolOp)) or (isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not)): return s.e(n)
        return s.e(n) + " 0 !="

    # ---- instructions
    def i(s, n, p=0):
        if isinstance(n, ast.AugAssign): n = ast.Assign(targets=[n.target], value=ast.BinOp(left=ast.Name(id=n.target.id), op=n.op, right=n.value))
        if isinstance(n, ast.Assign):
            assert len(n.targets) == 1; c = n.targets[0].id; v = s.b(n.value) if isinstance(n.value, (ast.BoolOp, ast.Compare)) else s.e(n.value)
            if c.startswith("L_"): s.ecrites.add(c[2:]); return ["%s (&gt;%s%s, number)" % (v, PRE, c[2:])]
            if c.startswith("A_"): return ["%s %s" % (v, s.ecrit[c[2:]])]
            return ["%s sp%d" % (v, s.r(c, True))]
        if isinstance(n, ast.If):
            L = [s.b(n.test) + " if{"] + ["\t" + x for k in n.body for x in s.i(k)] + ["}"]
            if n.orelse: L[-1] = "} els{"; L += ["\t" + x for k in n.orelse for x in s.i(k)] + ["}"]
            return L
        if isinstance(n, ast.Expr):
            if isinstance(n.value, ast.Constant): return []
            c = n.value; assert isinstance(c, ast.Call) and c.func.id == "K", "seul K(...) est permis"; s.evts.add(c.args[0].value)
            return ["%s (&gt;K:%s)" % (s.e(c.args[1]), c.args[0].value)] if len(c.args) > 1 else ["(&gt;K:%s)" % c.args[0].value]
        if isinstance(n, ast.Pass): return []
        raise ValueError("instruction non permise : " + ast.dump(n)[:120])

    def traduit(s, source):
        """rend le texte RPN deja protege pour XML"""
        L = [x for n in ast.parse(source).body for x in s.i(n)]; t = "\n".join(L)
        # les < > des comparaisons et des tests sont proteges ; les (&gt;...) le sont deja
        out = []
        for ligne in L:
            m = ligne.replace("&gt;", "\0"); m = m.replace("<", "&lt;").replace(">", "&gt;"); out.append(m.replace("\0", "&gt;"))
        return "\n".join(out)


class Monde(dict):
    """fait tourner la source en Python : A_xxx, L_xxx dans un dictionnaire, L inconnu = 0"""
    def __init__(s, sim, **k): super().__init__(k); s.sim = sim; s.evts = []; s.alea = lambda: 0.5
    def __missing__(s, k):
        if k.startswith("L_"): return 0.0
        if k.startswith("A_"): raise KeyError("variable du simulateur non fournie : " + k)
        raise KeyError(k)

    def tourne(s, code):
        g = {"__builtins__": {}, "min": min, "max": max, "abs": abs, "exp": math.exp, "ln": math.log, "sin": math.sin, "cos": math.cos, "sqrt": math.sqrt, "pow": pow, "floor": math.floor, "T": table_py, "ALEA": s.alea, "K": lambda n, v=0: s.evts.append((n, v))}
        for k in [k for k in s if not k[:2] in ("A_", "L_")]: del s[k]                      # les registres ne survivent pas d'une image a l'autre
        exec(code, g, s)
        for k in list(s):
            if isinstance(s[k], bool): s[k] = float(s[k])
