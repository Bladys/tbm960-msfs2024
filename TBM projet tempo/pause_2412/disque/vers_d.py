# -*- coding: utf-8 -*-
"""vers_d.py <lot> [essai] : deplace un lot du disque C vers D:/cache_et_journaux. Copie (robocopy), comparaison fichier par fichier (empreinte), puis seulement l'original est retire ; un raccourci de dossier (jonction) garde l'ancien chemin valable si le lot le demande.
Un dossier touche depuis moins d'une heure, verrouille, ou qui contient deja un raccourci est laisse en place. Lots : journaux, compilation, visualstudio, travail."""
import os, sys, re, time, json, subprocess, hashlib, ctypes, stat
from concurrent.futures import ThreadPoolExecutor
LOT = sys.argv[1]; ESSAI = "essai" in sys.argv[2:]; H = os.path.expanduser("~"); TMP = os.path.join(H, "AppData", "Local", "Temp"); RAC = r"D:\cache_et_journaux"
WF = os.path.join(H, r".claude\projects\H--TBM-980-TBM-960\ad593b84-57c0-4319-bc90-a8f67d28efc5\subagents\workflows")
if LOT == "journaux": L = [(os.path.join(WF, n), os.path.join(RAC, "journaux_claude", "tbm960", n), True) for n in sorted(os.listdir(WF)) if n.startswith("wf_") and n not in ("wf_aucun",)]
elif LOT == "compilation": L = [(os.path.join(TMP, n), os.path.join(RAC, "compilation", n), False) for n in ("tbm960_cockpit_compilation", "tbm960_compilation", "rays_essai_matieres_compilation")]
elif LOT == "visualstudio":
    L = [(os.path.join(TMP, n), os.path.join(RAC, "temp_visual_studio", n), False) for n in sorted(os.listdir(TMP)) if re.fullmatch(r"[a-z0-9]{8}\.[a-z0-9]{3}", n) and os.path.isdir(os.path.join(TMP, n, "Feedback")) and os.path.isdir(os.path.join(TMP, n, "resources"))]
elif LOT == "travail": L = [(os.path.join(TMP, r"claude\s\190565430682"), os.path.join(RAC, "travail_claude", "190565430682"), True)]
else: sys.exit("lot inconnu")
long_ = lambda p: "\\\\?\\" + p


def liste(d):
    r, liens = {}, 0; pile = [long_(d)]; n = len(pile[0]) + 1
    while pile:
        for e in os.scandir(pile.pop()):
            s = e.stat(follow_symlinks=False)
            if s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT: liens += 1; continue
            if e.is_dir(follow_symlinks=False): pile.append(e.path)
            else: r[e.path[n:]] = (s.st_size, s.st_mtime)
    return r, liens


def empreinte(f):
    h = hashlib.blake2b(digest_size=16)
    with open(f, "rb", buffering=0) as x:
        while True:
            b = x.read(4 << 20)
            if not b: return h.digest()
            h.update(b)


def libre(d): return __import__("shutil").disk_usage(d).free / 2**30


def dit(*a):
    t = time.strftime("%H:%M:%S ") + " ".join(map(str, a)); print(t.encode("ascii", "replace").decode(), flush=True)
    if not ESSAI: os.makedirs(RAC, exist_ok=True); open(os.path.join(RAC, "deplacements.txt"), "a", encoding="utf-8").write(t + "\n")


tot = fait = 0; dit("lot", LOT, ":", len(L), "dossiers ; libre C %.1f Go, D %.1f Go" % (libre("C:\\"), libre("D:\\")), "(essai, rien n'est deplace)" if ESSAI else "")
for src, dst, lien in L:
    nom = os.path.basename(src)
    try:
        if not os.path.isdir(src): dit("  absent", nom); continue
        if os.lstat(src).st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT: dit("  deja un raccourci", nom); continue
        a, liens = liste(src); t = sum(v[0] for v in a.values()); m = max([v[1] for v in a.values()] or [0]); tot += t
        if liens: dit("  LAISSE", nom, ": contient", liens, "raccourcis"); continue
        if time.time() - m < 3600: dit("  LAISSE", nom, ": utilise il y a moins d'une heure"); continue
        if libre("D:\\") * 2**30 < t + 40 * 2**30: dit("  LAISSE", nom, ": pas assez de place sur D"); break
        if ESSAI: print("  %-34s %6.2f Go %6d fichiers" % (nom, t / 2**30, len(a))); fait += t; continue
        os.makedirs(dst, exist_ok=True); c = subprocess.run(["robocopy", src, dst, "/E", "/COPY:DAT", "/DCOPY:DAT", "/R:1", "/W:1", "/XJ", "/MT:8", "/NFL", "/NDL", "/NJH", "/NJS", "/NP"], capture_output=True).returncode
        b, _ = liste(dst); k = list(a)
        if c >= 8 or {x: v[0] for x, v in a.items()} != {x: v[0] for x, v in b.items()}: dit("  LAISSE", nom, ": copie incomplete, code", c); continue
        with ThreadPoolExecutor(6) as ex: faux = [x for x, ok in zip(k, ex.map(lambda x: empreinte(long_(os.path.join(src, x))) == empreinte(long_(os.path.join(dst, x))), k)) if not ok]
        if faux: dit("  LAISSE", nom, ":", len(faux), "fichiers differents"); continue
        vieux = src + ".vers_D"
        try: os.rename(src, vieux)
        except OSError as e: dit("  LAISSE", nom, ": verrouille,", e.strerror); continue
        if lien:
            r = subprocess.run(["cmd", "/c", "mklink", "/J", src, dst], capture_output=True)
            if r.returncode or len(liste(src)[0]) != len(a): dit("  RACCOURCI REFUSE", nom); subprocess.run(["cmd", "/c", "rmdir", src]); os.rename(vieux, src); continue
        subprocess.run(["cmd", "/c", "rd", "/s", "/q", long_(vieux)], capture_output=True); fait += t
        dit("  deplace %s : %.2f Go, %d fichiers%s" % (nom, t / 2**30, len(a), " (reste a retirer : " + vieux + ")" if os.path.exists(vieux) else ""))
    except Exception as e: dit("  LAISSE", nom, ":", type(e).__name__, str(e)[:150])
dit("FIN", LOT, ": %.1f Go sur %.1f ; libre C %.1f Go, D %.1f Go" % (fait / 2**30, tot / 2**30, libre("C:\\"), libre("D:\\")))
