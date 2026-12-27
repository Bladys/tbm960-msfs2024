B = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cabine_parois/"
def rem(f, L):
    s = open(B + f, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    compile(s, f, "exec"); open(B + f, "w", encoding="utf-8", newline="\n").write(s)
rem("src/pieces_fus_cabine_parois.py", [
 ('aj(q, "PORTE_CASQUES", "Crochets à casque rabattables du plafond", ec=(0, 8, 0), angle=40, densite=.9)\n    aj(coupelles(), "COUPELLES_FILET"', 'u, v = coupelles(); aj(q + v, "PORTE_CASQUES", "Crochets à casque rabattables du plafond, embases chromées du filet", ec=(0, 8, 0), angle=40, densite=.9)\n    aj(u, "COUPELLES_FILET"'),
 ('"Coupelles claires où s\'accroche la sangle haute du filet", "[P] Daher, [E] cotes"', '"Coupelles claires de l\'arche, où s\'accroche la sangle haute du filet", "[M] N960MR (place), [P] Daher (forme)"'),
])
rem("outils/rustines.py", [
 ('''def applique(nom, s):
    if nom == "pieces_fus_vitrage.py": s = vitrage(s)
''', '''def retire(nom, s):
    """enleve ma version deja publiee, pour que la retouche se repose sur un texte neuf"""
    if nom == "finitions.py" and "    # cabine_parois : " in s: i = s.index("    # cabine_parois : "); m = "    # fin cabine_parois\\n"; j = s.index(m) + len(m); s = s[:i] + s[j:]
    if nom == "patine_fus.py" and "def _parois(F):" in s: i = s.index("def _parois(F):"); m = "# fin _parois\\n\\n\\n"; j = s.index(m) + len(m); s = (s[:i] + s[j:]).replace("_parois(F); ", "")
    return s


def harmonise(s):
    """couleur commune des garnitures hautes : LIGHT SAND (205 193 173), palette 4.4 de faits_cabine.md. Hors de mes lignes : a appliquer par l'assembleur (outils/harmonise_garniture.py)"""
    a, b = '"garniture_claire": ((.560, .535, .480),', '"garniture_claire": ((.610, .533, .418),'
    if b in s: return s
    assert s.count(a) == 1, ("garniture_claire", s.count(a)); return s.replace(a, b)


def applique(nom, s):
    s = retire(nom, s)
    if nom == "pieces_fus_vitrage.py": s = vitrage(s)
'''),
 ("        if b in s and a not in s: continue        # deja fait\n", "        if b in s: continue                       # deja fait\n"),
])
rem("outils/arbre.py", [
 ('''    s = R.applique(f, R.lis(os.path.join(A, "fuselage", f))); y =''', '''    s = R.applique(f, R.lis(os.path.join(A, "fuselage", f))); s = R.harmonise(s) if f == "finitions.py" else s; y ='''),
])
open(B + "outils/harmonise_garniture.py", "w", encoding="utf-8", newline="\n").write('''# -*- coding: utf-8 -*-
"""Pour l'assembleur : met la garniture claire de la porte, de l'issue et de leurs hublots (finition `garniture_claire`) dans la couleur unique de la cabine, LIGHT SAND 205 193 173.
usage : python harmonise_garniture.py <dossier refonte/avion/src/fuselage>          (relit, remplace une ligne ou s'arrete, verifie, puis os.replace)"""
import sys, os, shutil, time
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rustines as R
f = os.path.join(sys.argv[1], "finitions.py"); s = R.lis(f); n = R.harmonise(s)
if n == s: print("deja fait"); sys.exit()
compile(n, f, "exec"); d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "avant", "harmonise_" + time.strftime("%H%M%S")); os.makedirs(d); shutil.copy2(f, d); t = f + ".neuf_parois"
open(t, "w", encoding="utf-8", newline="\\n").write(n); assert R.lis(f) == s, "le fichier a change pendant l'ecriture : relancer"; os.replace(t, f); print("garniture_claire harmonisee")
''')
s = open(B + "outils/tour.sh", encoding="utf-8").read(); a = 'C 1024 ${ETAPES:-dc} > "$J" 2>&1\n'; assert s.count(a) == 1
s = s.replace(a, 'C ${TAILLE:-1024} ${ETAPES:-dc} > "$J" 2>&1 || { echo "ARRET essai" >> "$J"; exit 1; }\n'); open(B + "outils/tour.sh", "w", encoding="utf-8", newline="\n").write(s); print("ok")
