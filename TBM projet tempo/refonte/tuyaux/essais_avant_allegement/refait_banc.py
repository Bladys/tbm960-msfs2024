"""refait le banc a partir du fichier commun relu maintenant : mes remplacements, mes etiquettes, les autres fichiers copies.  python refait_banc.py <src commun> <src du banc>"""
import sys, os, subprocess
C, B = sys.argv[1:3]; I = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(I, "..", "..", "..")); py = [sys.executable, "-X", "utf8", "-B"]
lire = lambda p: open(p, encoding="utf-8").read()
for nom, outil, marque in (("pieces_alentour.py", "remplace.py", "def _sans_bord("), ("decors.py", "pose_decors.py", "marquage_gaine")):
    a, n = os.path.join(C, nom), os.path.join(B, nom)
    if marque in lire(a): import shutil; shutil.copy2(a, n); print(nom, ": deja pose, copie telle quelle"); continue
    t = n + ".neuf"; r = subprocess.run(py + [os.path.join(I, outil), a, t], capture_output=True, text=True, encoding="utf-8"); print(r.stdout[:200], r.stderr[-400:])
    if r.returncode: sys.exit(1)
    os.replace(t, n)
sys.exit(subprocess.run(py + [os.path.join(I, "synchro.py")]).returncode)
