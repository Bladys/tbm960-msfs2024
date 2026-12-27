# -*- coding: utf-8 -*-
"""Remet, apres un export, les comportements poses a la main dans les fichiers model\\*.xml.
L'exportateur reecrit toute la partie CompileBehaviors d'apres src/comportements.py. Ce qui a ete ajoute ensuite dans le .xml se perdait : pour l'helice, la conduite du depart (HELICE_REGIME) et les neuf composants SYS_
ecrits par TBM projet tempo\\systemes\\assemble.py (usure, efforts, vibrations, entretien, messages). Le fuselage et ses trois voisins ont leur propre outil (decoupe) ; les ressorts, le groupe de parc et les cales ont deja le leur dans paquet.py.

    python retouches.py fige <projet> [force]       AVANT l'export : garde le .xml en service et ce que le DERNIER export avait ecrit, dans comportements_poses\\ ; relancable a tout moment
                                                    force : le .xml en service a ete retouche a la main, le garder ; force=NOM,NOM : garder ces composants-la, meme si la source a change
    python retouches.py pose <projet> [MODELE...]    APRES l'export : remet composant par composant ; sans effet au second passage
    python retouches.py verifie <projet> [MODELE...] ne touche a rien ; code 1 s'il manque quelque chose

Regle, pour chaque composant (export d'avant, .xml en service, nouvel export) :
  le nouvel export dit comme avant          -> on remet la version en service
  la version en service dit comme l'export d'avant -> on garde le nouvel export (la source a ete amelioree)
  les trois different                       -> ECHEC, rien n'est ecrit : il faut trancher (voir force=NOM)
Les niveaux de detail viennent toujours du nouvel export ; l'identifiant du modele est celui en service."""
import os, re, sys
sys.dont_write_bytecode = True; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import comportements as C
GARDE = os.environ.get("RETOUCHES") or os.path.join(ICI, "comportements_poses"); MODELES = tuple(m for m in C.MODELES if m != "TBM960_TRAIN")      # le train avant n'a que les retouches de ressorts.py, que paquet.py refait
lit = lambda p: open(p, encoding="utf-8").read(); GUID = re.compile(r'(<ModelInfo\b[^>]*?guid=")([^"]+)')


def ecrit(p, t):
    if os.path.exists(p) and lit(p) == t: return False
    open(p + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(p + ".neuf", p); return True


def blocs(t):
    """[(nom, texte)] : l'en-tete, chaque composant avec les commentaires qui le precedent, puis la fin ; recolles, ils redonnent le fichier"""
    d = t.index("<CompileBehaviors"); k = list(re.finditer(r"(?m)^[ \t]*<Include\b[^>]*/>[^\S\n]*\n", t[d:])); i = d + k[-1].end() if k else t.index("\n", d) + 1; f = t.index("</CompileBehaviors>"); f = t.rindex("\n", 0, f) + 1
    B = [("_tete", t[:i])]; pos = i
    for m in re.finditer(r'(?ms)^\t\t<Component ID="(\w+)"[^>]*?(?:/>|>.*?^\t\t</Component>)[^\S\n]*\n', t[i:f]):
        a, z = i + m.start(), i + m.end(); assert not re.sub(r"(?s)<!--.*?-->", "", t[pos:a]).strip(), "texte hors composant : " + t[pos:a][:120]; B.append((m.group(1), t[pos:z])); pos = z
    assert not re.sub(r"(?s)<!--.*?-->", "", t[pos:f]).strip(), "texte hors composant : " + t[pos:f][:120]; B += [("_fin", t[pos:f]), ("_pied", t[f:])]
    assert "".join(x for _, x in B) == t and len({n for n, _ in B}) == len(B), "decoupage en composants"; return B


def fusionne(avant, pose, neuf):
    """rend (texte, liste de ce qui est remis, liste des conflits)"""
    A, P, N = (dict(blocs(x)) for x in (avant, pose, neuf)); remis, conflits, S = [], [], {}; ordre = [n for n, _ in blocs(neuf)]
    for n in dict.fromkeys(list(ordre) + list(P)):
        a, p, x = A.get(n), P.get(n), N.get(n)
        if n in ("_tete", "_pied"): S[n] = x; continue
        if x == p or a == p: S[n] = x
        elif x == a: S[n] = p; remis.append(n)
        else: S[n] = x; conflits.append(n)
    suite = [n for n, _ in blocs(pose)]                                         # place des composants que l'export n'a pas : apres leur voisin du fichier en service
    for i, n in enumerate(suite):
        if n not in ordre and S.get(n) is not None: v = next(q for q in reversed(suite[:i]) if q in ordre); ordre.insert(ordre.index(v) + 1, n)
    t = "".join(S[n] for n in ordre if S.get(n) is not None); g = GUID.search(pose).group(2)
    if GUID.search(t).group(2) != g: t = GUID.sub(lambda m: m.group(1) + g, t, count=1); remis.append("identifiant du modele")
    return t, remis, conflits


def modeles(projet, noms): return [m for m in (noms or MODELES) if os.path.exists(os.path.join(projet, "model", m + ".xml"))]


def comme_export(t, nom):
    """ce que comportements.py ecrirait aujourd'hui a la place des comportements de t"""
    return t[:t.index("</LODS>") + 8] + C.TETE + C.MODELES[nom] + C.PIED + "</ModelInfo>\n"


def base(a, p, t, s, tranche=()):
    """L'export d'avant, composant par composant. a : la base gardee, p : le .xml garde, t : le .xml en service, s : ce que la source ecrirait aujourd'hui.
    Rend (texte, composants que la source a changes depuis le dernier export). Ceux-la gardent leur ancienne base : sinon la pose les prendrait pour une retouche a la main et remettrait l'ancienne version."""
    A, P, T, S = (dict(blocs(x)) for x in (a, p, t, s)); L, attend = [], []
    for n in list(S)[:-1] + [n for n in A if n not in S] + ["_pied"]:
        if n in ("_tete", "_pied") or T.get(n) == S.get(n) or n in tranche or (T.get(n) != P.get(n) and A.get(n) == S.get(n)): x = S.get(n)
        elif T.get(n) != P.get(n) and tranche is not None and "*" in tranche: x = S.get(n)      # force : retouche a la main faite apres la derniere garde
        else: x = A.get(n); attend += [n] if A.get(n) != S.get(n) else []
        if x is not None: L.append(x)
    return "".join(L), attend


def fige(projet, force=False, tranche=()):
    os.makedirs(GARDE, exist_ok=True); bon = True; force = force or bool(tranche)
    for m in modeles(projet, None):
        t = lit(os.path.join(projet, "model", m + ".xml")); p, a = (os.path.join(GARDE, "%s.%s.xml" % (m, x)) for x in ("pose", "export")); s = comme_export(t, m)
        if os.path.exists(p) and (not force or tranche):
            perdus = [n for n, _ in blocs(lit(p)) if n not in dict(blocs(t))]
            if perdus: print("ECHEC  %s : %s absents du .xml en service alors qu'ils sont gardes ; un export est deja passe ? faire « pose » d'abord, ou remettre l'ancien .xml (assemblage\\remplaces\\model)" % (m, ", ".join(perdus))); bon = False; continue
            if not force and fusionne(lit(a), lit(p), t)[1:] != ([], []): print("ECHEC  %s : le .xml en service n'a pas toutes les retouches gardees ; faire « pose » d'abord, ou « fige ... force » pour garder celui-ci" % m); bon = False; continue
        c = os.path.join(ICI, "comportements_poses", os.path.basename(a)); c = a if os.path.exists(a) else c if os.path.exists(c) else None      # un projet d'essai part de la base de la copie de travail
        b, attend = base(lit(c), lit(c.replace(".export.", ".pose.")), t, s, tuple(tranche) + (("*",) if force else ())) if c else (s, [])
        n = ecrit(p, t) + ecrit(a, b); d = [k for k, x in blocs(t) if dict(blocs(b)).get(k) != x and k not in ("_tete", "_pied")]; print("ok     %-14s garde%s ; a remettre apres un export : %s" % (m, "" if n else " (deja fait)", ", ".join(d) or "rien"))
        if attend: print("A VOIR %s : la source a change depuis le dernier export, l'export suivant l'apportera : %s" % (m, ", ".join(attend)))
    return bon


def pose(projet, noms=None, ecrire=True):
    """rend (nombre de fichiers corriges ou a corriger, conflits)"""
    n, K = 0, []
    for m in modeles(projet, noms):
        p, a = (os.path.join(GARDE, "%s.%s.xml" % (m, x)) for x in ("pose", "export"))
        if not os.path.exists(p): K.append("%s : rien de garde, « fige » n'a pas ete fait" % m); continue
        f = os.path.join(projet, "model", m + ".xml"); t = lit(f); u, remis, conflits = fusionne(lit(a), lit(p), t)
        if conflits: K.append("%s : %s a change des deux cotes, a trancher : corriger la source, ou garder la version en service (remettre l'ancien .xml, range dans assemblage\\remplaces\\model, puis « fige <projet> force=NOM ») ; ensuite, reposer" % (m, ", ".join(conflits))); continue
        if u != t:
            n += 1
            if ecrire: ecrit(f, u)
        print("%-14s %s" % (m, "%s : %s" % ("remis" if ecrire else "A REMETTRE", ", ".join(remis)) if u != t else "deja complet"))
    return n, K


def manquants(projet):
    """composants gardes qui ne sont plus dans les .xml en service"""
    return ["%s:%s" % (m, n) for m in modeles(projet, None) if os.path.exists(os.path.join(GARDE, m + ".pose.xml")) for n, _ in blocs(lit(os.path.join(GARDE, m + ".pose.xml"))) if not n.startswith("_") and n not in dict(blocs(lit(os.path.join(projet, "model", m + ".xml"))))]


if __name__ == "__main__":
    q, J = sys.argv[1], os.path.abspath(sys.argv[2])
    if q == "fige": sys.exit(0 if fige(J, "force" in sys.argv[3:], [n for x in sys.argv[3:] if x.startswith("force=") for n in x[6:].split(",")]) else 1)
    n, K = pose(J, sys.argv[3:], q == "pose"); [print("ECHEC ", k) for k in K]; sys.exit(1 if K or (q != "pose" and n) else 0)
