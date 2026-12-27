# -*- coding: utf-8 -*-
"""Installe le module et ses dessins dans refonte/avion/src/fuselage, et ajoute MES lignes de finitions.py ; remplace ou s'arrete, jamais un fichier casse.
python installe.py [module] [finitions] [patine]"""
import sys, os, py_compile, shutil
ICI = os.path.dirname(os.path.abspath(__file__)); Z = os.path.dirname(ICI); SF = os.path.join(os.path.dirname(Z), "avion", "src", "fuselage"); A = sys.argv[1:] or ["module", "finitions"]


def pose(nom, texte):
    t = os.path.join(SF, "_cm_" + nom); open(t, "w", encoding="utf-8", newline="\n").write(texte); py_compile.compile(t, cfile=os.path.join(ICI, "_essai.pyc"), doraise=True); os.replace(t, os.path.join(SF, nom)); print("installe", nom, len(texte))


if "module" in A:
    for n in ("dessins_fus_cabine_meubles.py", "pieces_fus_cabine_meubles.py"): pose(n, open(os.path.join(ICI, "v2", n), encoding="utf-8").read())
if "finitions" in A:
    DEB, FIN = "    # cabine_meubles : parois basses, table, soute (noms en z_ : ranges apres les autres, ils ne decalent aucun numero de finition)\n", "    # fin cabine_meubles\n"
    BLOC = DEB + open(os.path.join(ICI, "finitions_z.txt"), encoding="utf-8").read() + FIN; f = os.path.join(SF, "finitions.py"); s = open(f, encoding="utf-8").read()
    if DEB in s: i, j = s.index(DEB), s.index(FIN) + len(FIN); assert s.count(DEB) == s.count(FIN) == 1; n = s[:i] + BLOC + s[j:]
    else: a = "    # vitrages et feux (matieres sans texture : atlas \"V\" et \"L\")\n"; assert s.count(a) == 1, "repere absent"; n = s.replace(a, BLOC + a)
    if n != s: pose("finitions.py", n)
    else: print("finitions deja a jour")
if "patine" in A:
    f = os.path.join(SF, "patine_fus.py"); s = open(f, encoding="utf-8").read(); F_ = open(os.path.join(ICI, "patine_z.txt"), encoding="utf-8").read(); DEB, FIN = "def _meubles(F):\n", "# fin _meubles\n"; assert F_.startswith(DEB) and F_.endswith(FIN)
    if DEB in s: assert s.count(DEB) == s.count(FIN) == 1; n = s[:s.index(DEB)] + F_ + s[s.index(FIN) + len(FIN):]
    else:
        a = "def cabine(F):\n    _cabine(F, 141);"; assert s.count(a) == 1, "repere absent"; shutil.copy2(f, os.path.join(Z, "avant", "patine_fus.py")); n = s.replace(a, F_ + "\n\ndef cabine(F):\n    _meubles(F); _cabine(F, 141);")
    if n != s: pose("patine_fus.py", n)
    else: print("patine deja a jour")
