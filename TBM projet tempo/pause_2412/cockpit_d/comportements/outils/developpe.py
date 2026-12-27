# -*- coding: utf-8 -*-
"""Developpe un fichier de comportements avec les gabarits du kit Asobo_EX1, sans le jeu : pour lire ce que devient vraiment chaque commande.
Regles suivies : pages Model Behaviors Parameters et Program Template XML Properties (poste/doc). python developpe.py fichier.xml [ID de composant] """
import html, os, re, sys
from rpn2 import Rpn, num, vrai

KIT = "C:/MSFS 2024 SDK/ModelBehaviorDefs"
BAL = re.compile(r"<!--.*?-->|<\?.*?\?>|<!\[CDATA\[(.*?)\]\]>|<(/?)([^\s<>/]+)((?:\s+[^\s=<>/]+\s*=\s*(?:\"[^\"]*\"|'[^']*'))*)\s*(/?)>|([^<]+)", re.S); ATT = re.compile(r"([^\s=<>/]+)\s*=\s*(?:\"([^\"]*)\"|'([^']*)')")


class N:
    __slots__ = ("nom", "att", "enf", "txt")
    def __init__(s, nom, att=None): s.nom, s.att, s.enf, s.txt = nom, att or {}, [], ""


def lit(f):
    """analyse tolerante : une fermeture qui ne correspond pas ferme l'element ouvert le plus proche du meme nom, sinon le dernier."""
    t = open(f, encoding="utf-8-sig", errors="replace").read(); R = N("#"); P = [R]
    for m in BAL.finditer(t):
        cd, ferme, nom, att, seul, txt = m.groups()
        if cd is not None: P[-1].txt += cd
        elif nom:
            if ferme:
                noms = [x.nom for x in P]
                if nom in noms[1:]:
                    while P[-1].nom != nom: P.pop()
                    P.pop()
                elif len(P) > 1: P.pop()
            else:
                e = N(nom, {a: html.unescape(b or c) for a, b, c in ATT.findall(att)}); P[-1].enf.append(e)
                if not seul: P.append(e)
        elif txt and txt.strip(): P[-1].txt += html.unescape(txt)
    return R


class Kit:
    def __init__(s): s.gab, s.pfn, s.mac, s.ie, s.vus, s.notes, s.src = {}, {}, {}, {}, set(), [], {}

    def inclut(s, f, base):
        f = f.replace("\\\\", "/").replace("\\", "/"); f = re.sub("(?i)^asobo_ex1", "Asobo_EX1", f); p = os.path.normpath(os.path.join(base, f))
        if p.lower() in s.vus: return
        s.vus.add(p.lower())
        if not os.path.exists(p): s.notes.append("fichier absent : " + p); return
        s.definit(lit(p), os.path.dirname(p), p)

    def definit(s, R, base, f):
        for e in R.enf:
            if e.nom in ("ModelBehaviors", "CompileBehaviors", "ModelInfo", "Behaviors"): s.definit(e, base, f)
            elif e.nom == "Include":
                if "RelativeFile" in e.att: s.inclut(e.att["RelativeFile"], base)
                else: s.inclut(e.att.get("ModelBehaviorFile", e.att.get("Path", "")), KIT)
            elif e.nom == "Template":
                s.gab[e.att["Name"]] = e; s.src[e.att["Name"]] = f
                for a in e.enf:
                    if a.nom == "TemplateAlias": s.gab[a.txt.strip()] = e
            elif e.nom == "ParametersFn": s.pfn[e.att["Name"]] = e; s.src[e.att["Name"]] = f
            elif e.nom == "Macro": s.mac[e.att["Name"].lower()] = e.txt.strip()
            elif e.nom == "InputEvent": s.ie[e.att["ID"]] = e


class Noms(dict):
    """noms de parametres sans distinction de casse : le kit ecrit POS_PUSH_CODE et lit POS_Push_CODE (ASOBO_Setup_Button_Base_Parameters puis ASOBO_Setup_Custom_XStates_Parameters)"""
    def __init__(s, L=()): dict.__init__(s); s.ecrit = {}; s.update(L)
    def __setitem__(s, n, v): dict.__setitem__(s, n.upper(), v); s.ecrit[n.upper()] = n
    def items(s): return [(s.ecrit[n], v) for n, v in dict.items(s)]
    def __getitem__(s, n): return dict.__getitem__(s, n.upper())
    def __contains__(s, n): return dict.__contains__(s, n.upper())
    def get(s, n, d=None): return dict.get(s, n.upper(), d)
    def update(s, L):
        for n, v in (L.items() if isinstance(L, dict) else L): s[n] = v


STRUCT = {"Condition", "Switch", "Loop"}; SAUVE = {"SaveParameters", "LoadParameters", "RemoveSavedParameters"}


class Dev:
    def __init__(s, kit): s.k = kit; s.S = [Noms()]; s.sauve = {}; s.pile = []; s.notes = []; s.lus = set()

    # --- parametres
    def a(s, n): return any(n in d for d in reversed(s.S))
    def val(s, n):
        for d in reversed(s.S):
            if n in d: return d[n]
        return None
    def note(s, t): s.notes.append("[%s] " % next((p for p in s.pile if p.startswith("Component:")), "?") + " > ".join(s.pile[-4:]) + " : " + t)

    def sub(s, t):
        for _ in range(12):
            t0 = t; t = re.sub(r"@([A-Za-z0-9_]+)", lambda m: s.k.mac.get(m.group(1).lower(), m.group(0)), t)
            def f(m):
                v = s.val(m.group(1))
                if v is None: s.note("parametre non defini #%s#" % m.group(1)); return "\1%s\1" % m.group(1)
                s.lus.add(m.group(1)); return v
            t = re.sub(r"#([A-Za-z0-9_\-]+)#", f, t)
            if t == t0: break
        return t.replace("\1", "#")

    # --- tests
    def cond(s, A):
        if "CheckSavedParameters" in A:                                     # avec Check, Valid ou NotEmpty : le parametre est cherche dans la sauvegarde
            sv = s.sauve.get(s.sub(A["CheckSavedParameters"]))
            if "Check" in A: return sv is not None and s.sub(A["Check"]) in sv
            return sv is not None
        if "Valid" in A: v = s.val(s.sub(A["Valid"])); return v is not None and v.strip() not in ("", "0", "False", "false", "FALSE")
        if "NotEmpty" in A: v = s.val(s.sub(A["NotEmpty"])); return v is not None and v.strip() != ""
        if "Check" in A:
            v = s.val(s.sub(A["Check"]))
            if "Match" in A: return v is not None and v.strip() == s.sub(A["Match"]).strip()
            if "Different" in A: return v is None or v.strip() != s.sub(A["Different"]).strip()
            return v is not None
        if "CheckSavedParameters" in A: return s.sub(A["CheckSavedParameters"]) in s.sauve
        if "Contains" in A: return s.a(s.sub(A["Contains"]))
        if "IsVersion" in A: return A["IsVersion"] == "2"
        if "IsVersionAtLeast" in A: return 2 >= int(A["IsVersionAtLeast"])
        if "HasRevision" in A: return True
        if "EvaluateAsBool" in A: r = Rpn(macros=s.k.mac).execute(s.sub(A["EvaluateAsBool"])); return bool(r) and vrai(r[-1])
        raise ValueError("condition inconnue %s" % A)

    def operande(s, e):
        t = s.sub(e.txt.strip())
        if e.nom == "Text": return s.val(t) if s.a(t) else t
        if e.nom in ("Number", "Value", "Constant"):
            if re.fullmatch(r"[-+]?[\d.]+(e[-+]?\d+)?", t): return float(t)
            if s.a(t): return num(s.val(t))
            r = Rpn(macros=s.k.mac).execute(t); return num(r[-1]) if r else 0.0
        return s.test(e)

    def test(s, e):
        n = e.nom; E = e.enf
        if n in ("Test", "While"): return s.test(E[0])
        if n == "Arg": return s.cond(e.att)
        if n == "And": return all(s.test(x) for x in E)
        if n == "Or": return any(s.test(x) for x in E)
        if n == "Not": return not s.test(E[0])
        a, b = s.operande(E[0]), s.operande(E[1])
        if n in ("Equal", "StringEqual"): return a == b if isinstance(a, float) or isinstance(b, float) else str(a) == str(b)
        return {"Greater": lambda: a > b, "Lower": lambda: a < b, "GreaterOrEqual": lambda: a >= b, "LowerOrEqual": lambda: a <= b}[n]()

    def branche(s, e):
        """elements a parcourir pour Condition et Switch"""
        if e.nom == "Condition":
            T = [x for x in e.enf if x.nom == "Test"]; r = s.test(T[0]) if T else s.cond(e.att); vf = {x.nom: x.enf for x in e.enf if x.nom in ("True", "False")}
            if vf: return vf.get("True" if r else "False", [])
            return [x for x in e.enf if x.nom != "Test"] if r else []
        if "Param" in e.att:
            v = s.val(s.sub(e.att["Param"])); v = "" if v is None else v.strip()
            for c in e.enf:
                if c.nom == "Case" and s.sub(c.att["Value"]).strip() == v: return c.enf
        else:
            for c in e.enf:
                if c.nom == "Case" and s.cond(c.att): return c.enf
        for c in e.enf:
            if c.nom == "Default": return c.enf
        return []

    def boucle(s, e, corps):
        """corps(elements) est appele a chaque tour, puis pour Then"""
        St = next(x for x in e.enf if x.nom == "Setup"); g = {x.nom: x for x in St.enf}; Do = next((x.enf for x in e.enf if x.nom == "Do"), []); Th = next((x.enf for x in e.enf if x.nom == "Then"), []); txt = lambda n, d=None: s.sub(g[n].txt.strip()) if n in g else d; s.S.append(Noms({"\0boucle": ""})); B = s.S[-1]; p, v = txt("Param"), txt("Value")
        if "Parameters" in g:
            for a, b in s.collecte(g["Parameters"].enf):
                s.S.append(Noms({"\0tour": ""}))
                if p: s.S[-1][p] = a
                if v: s.S[-1][v] = b
                corps(Do); s.S.pop()
        else:
            entier = lambda t: int(num((Rpn(macros=s.k.mac).execute(t) or [0])[-1])); i, inc = entier(txt("From", "0")), entier(txt("Inc", "1")); to = entier(txt("To")) if "To" in g else None; n = 0
            while True:
                if to is not None and ((inc > 0 and i > to) or (inc < 0 and i < to)): break
                if to is None and n >= 64: s.note("boucle arretee a 64"); break
                if p: B[p] = str(i)
                if "While" in g and not s.test(g["While"]): break
                s.S.append(Noms({"\0tour": ""})); corps(Do); s.S.pop(); i += inc; n += 1
            if p: B[p] = str(i)
        corps(Th); s.S.pop()

    # --- collecte de definitions de parametres : liste (nom, valeur)
    def collecte(s, L, bloc=None, defaut=False):
        """ce que rendent une fonction ou un chargement est visible tout de suite des elements suivants du meme bloc (le kit s'en sert : ASOBO_Setup_Event_Parameters) ; un parametre simple ne l'est qu'apres le bloc (documentation)"""
        neuf = bloc is None; R = []
        if neuf: bloc = Noms({"\0bloc": ""}); s.S.append(bloc)
        def voit(r):
            for n, v in r:
                if not (defaut and s.a(n)): bloc[n] = v
            return r
        for e in L:
            if e.nom in ("Condition", "Switch"): R += s.collecte(s.branche(e), bloc, defaut)
            elif e.nom == "Loop": s.boucle(e, lambda c: R.extend(s.collecte(c, bloc, defaut)))
            elif e.nom == "UseParametersFn": R += voit(s.appelle(e))
            elif e.nom in SAUVE: R += voit(s.sauvegarde(e))
            elif e.nom == "Parameters": s.definit(e)
            else: R.append((s.sub(e.nom), s.valeur(e)))
        if neuf: s.S.pop()
        return R

    def valeur(s, e):
        t = s.sub(e.txt.strip()); p = e.att.get("Process")
        if not p: return t
        if p == "Param": v = s.val(t); return "" if v is None else v
        if p == "Macro": return s.sub(s.k.mac.get(t.lower(), ""))
        q = Rpn(macros=s.k.mac)
        try: r = q.execute(t)
        except IndexError: s.note("Process %s : pile vide dans %r" % (p, t)); r = []
        if q.inconnus: s.note("Process %s : jetons inconnus %s dans %r" % (p, q.inconnus, t))
        r = r[-1] if r else ""; return str(int(num(r))) if p == "Int" else "%.6f" % num(r) if p == "Float" else str(r)

    def appelle(s, e):
        n = s.sub(e.att["Name"])
        if n not in s.k.pfn: s.note("fonction inconnue " + n); return []
        D = s.collecte(e.enf); s.S.append(Noms(D)); s.pile.append(n); R = []; s.corps_fn(s.k.pfn[n].enf, R); s.pile.pop(); s.S.pop(); return R

    def corps_fn(s, L, R):
        for e in L:
            if e.nom == "Parameters": s.definit(e)
            elif e.nom == "ReturnParameters": R += s.collecte(e.enf)
            elif e.nom in ("Condition", "Switch"): s.corps_fn(s.branche(e), R)
            elif e.nom == "Loop": s.boucle(e, lambda c: s.corps_fn(c, R))
            elif e.nom in SAUVE: s.sauvegarde(e)
            elif e.nom == "UseParametersFn": s.appelle(e)
            else: s.note("dans une fonction : <%s>" % e.nom)

    def definit(s, e):
        D = s.collecte(e.enf, None, e.att.get("Type", "Override") == "Default"); vie = e.att.get("Lifetime"); k = len(s.S) - 1
        if vie == "Loop":
            while k and "\0boucle" not in s.S[k]: k -= 1
        elif vie is None:
            while k and ("\0boucle" in s.S[k] or "\0bloc" in s.S[k]): k -= 1
        for n, v in D:
            if e.att.get("Type", "Override") == "Default" and s.a(n): continue
            s.S[k][n] = v

    def sauvegarde(s, e):
        i = s.sub(e.att["ID"])
        if e.nom == "LoadParameters": return list(s.sauve.get(i, {}).items())
        if e.nom == "RemoveSavedParameters": s.sauve.pop(i, None); return []
        D = s.collecte(e.enf); A = s.sub(e.att.get("Append", "")); d = s.sauve.setdefault(i, Noms()) if A else Noms()
        for n, v in D:
            if A == "Default" and n in d: continue
            d[n] = v
        s.sauve[i] = d; return []

    # --- execution : fabrique des elements de sortie
    def execute(s, L, out):
        for e in L:
            n = e.nom
            if n == "Parameters" and not s.param_ie: s.definit(e)
            elif n in ("DefaultTemplateParameters", "OverrideTemplateParameters"): e.att["Type"] = n[:-18]; s.definit(e)
            elif n in SAUVE: s.sauvegarde(e)
            elif n in ("Condition", "Switch"): s.execute(s.branche(e), out)
            elif n == "Loop": s.boucle(e, lambda c: s.execute(c, out))
            elif n in ("TemplateAlias", "Include", "Template", "ParametersFn", "Macro", "InputEvent", "ReturnParameters"): pass
            elif n == "UseParametersFn": s.appelle(e)
            elif n in ("UseTemplate", "UseInputEvent"):
                T, c = (s.k.gab, "Name") if n == "UseTemplate" else (s.k.ie, "ID"); g = s.sub(e.att[c])
                if g not in T: s.note("%s inconnu : %s" % (n, g)); continue
                s.S.append(Noms(s.collecte(e.enf))); s.pile.append(g); s.execute(T[g].enf, out); s.pile.pop(); s.S.pop()
            elif n == "Extend":
                g = s.sub(e.att["Target"]); s.pile.append("Extend " + g); s.execute([x for x in s.k.ie[g].enf], out) if g in s.k.ie else s.note("extension inconnue " + g); s.execute(e.enf, out); s.pile.pop()
            else:
                o = N(s.sub(n), {a: s.sub(b) for a, b in e.att.items()}); out.enf.append(o); s.S.append(Noms()); s.pile.append(n + (":" + o.att["ID"] if "ID" in o.att else ""))
                o.txt = s.sub(e.txt.strip()) if e.txt.strip() else ""
                if n in ("Inc", "Dec", "Set", "Binding"):                  # leurs <Parameters> contiennent des <Param>, ce ne sont pas des definitions
                    for x in e.enf:
                        if x.nom == "Parameters": p = N("Parameters"); o.enf.append(p); s.execute(x.enf, p)
                        else: s.execute([x], o)
                else: s.execute(e.enf, o)
                s.pile.pop(); s.S.pop()
    param_ie = False


def texte(e, d=0, tout=False):
    """elements non vides, indentes"""
    i = "  " * d; a = "".join(' %s="%s"' % x for x in e.att.items() if x[1] != "" or tout); L = [t for t in (texte(x, d + 1, tout) for x in e.enf) if t]; t = re.sub(r"\s+", " ", e.txt.strip())
    if not L and not t and not a and not tout: return ""
    return "%s<%s%s>%s" % (i, e.nom, a, t) + ("\n" + "\n".join(L) if L else "")


def charge(f):
    k = Kit(); R = lit(f); k.definit(R, os.path.dirname(f), f); M = [x for x in R.enf if x.nom in ("ModelInfo", "ModelBehaviors")][0]; B = [x for x in M.enf if x.nom in ("Behaviors", "CompileBehaviors")]; d = Dev(k); out = N("sortie")
    for b in B: d.execute(b.enf, out)
    return k, d, out


if __name__ == "__main__":
    k, d, out = charge(sys.argv[1]); ids = sys.argv[2:]
    def cherche(e):
        if e.nom == "Component" and e.att.get("ID") in ids: print(texte(e)); return
        for x in e.enf: cherche(x)
    print(texte(out)) if not ids else cherche(out); print("NOTES", len(d.notes))
    for n in list(dict.fromkeys(d.notes))[:60]: print("  ", n)
