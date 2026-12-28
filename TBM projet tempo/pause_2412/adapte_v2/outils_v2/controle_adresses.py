# controle_adresses.py : verifie qu'aucun script ou reglage de la V2 ne vise le projet d'origine. Lecture seule, une a deux minutes.
import os, re, sys, time
from concurrent.futures import ProcessPoolExecutor
RACINE = "H:/TBM 960 V2/TBM 960"; T = "TBM projet tempo/"; t0 = time.time()
TYPES = (".py", ".sh", ".ps1", ".js", ".mjs", ".cjs", ".cmd", ".bat", ".cs", ".cpp", ".json", ".xml", ".cfg", ".html", ".css", ".ini", ".toml", ".lst")
# versions gardees de l'original, bibliotheques, journaux des anciennes equipes, traces : jamais executes
SAUF = re.compile(r"^(TBM projet tempo/(stable_[^/]+|copie_securite_blender|refs|venv/Lib|outils_v2|cockpit_d/integration/final/essai/paquet/Packages/rays-aircraft-tbm960-cockpit)|HORS_DU_DOSSIER)(/|$)")
VISE = re.compile(rb"(?i)[A-Z]:[\\/]+TBM(?: |\\ |%20)980[\\/]|/h/TBM(?: |\\ )980/|422729026642[\\/]+scratchpad[\\/\"']|projects[\\/]+H--TBM-980|cache_et_journaux[\\/]+compilation(?!_v2)")
NOMS = re.compile(rb"(?i)rays-aircraft-tbm960-(?:nez|cockpit)(?![a-z0-9])|Rays_TBM960_(?:Nez|Cockpit)(?![a-z0-9])")
# mots qui citent un ancien nom sans agir : a completer seulement apres lecture
CONNUS = {T + "pause_2412/copie_v2/laisse.json", T + "pause_2412/github/avion.lst", T + "pause_2412/github/sources.lst"}      # listes d'inventaire, jamais executees


def l(p): return "\\\\?\\" + p.replace("/", "\\")


def lit(r):
    b = open(l(RACINE + "/" + r), "rb").read(); s = []
    if b[:2] == b"\xff\xfe": b = b.decode("utf-16", "replace").encode("utf-8")
    m = VISE.search(b)
    if m: s.append(("ADRESSE", b[max(0, m.start() - 40):m.end() + 60].decode("utf8", "replace").replace("\n", " ")))
    b = re.sub(rb"stable_[A-Za-z0-9]+[\\/]+rays-aircraft-tbm960-(?:nez|cockpit)", b"", b); m = NOMS.search(b)
    if m: s.append(("NOM", b[max(0, m.start() - 40):m.end() + 60].decode("utf8", "replace").replace("\n", " ")))
    return r, s


if __name__ == "__main__":
    F = []; pile = [RACINE]
    while pile:
        for e in os.scandir(l(pile.pop())):
            q = e.path[4:].replace("\\", "/"); r = q[len(RACINE) + 1:]
            if SAUF.match(r) or e.stat(follow_symlinks=False).st_file_attributes & 0x400: continue
            if e.is_dir(follow_symlinks=False): pile.append(q)
            elif e.name.lower().endswith(TYPES): F.append(r)
    F.sort(); n = 0
    with ProcessPoolExecutor(6) as p:
        for r, s in p.map(lit, F, chunksize=80):
            if s and r not in CONNUS:
                n += 1
                if n <= 40: print(r, s)
    c = os.path.realpath("H:/TBM960V2").replace("\\", "/"); ok = c.lower() == (RACINE + "/" + T).rstrip("/").lower()
    if not ok: print("LE RACCOURCI H:\\TBM960V2 mene a", c)
    print(len(F), "fichiers relus en %d s" % (time.time() - t0)); print("RESULTAT : la copie est isolée" if not n and ok else "RESULTAT : %d fichier(s) à corriger" % (n + (not ok))); sys.exit(1 if n or not ok else 0)
