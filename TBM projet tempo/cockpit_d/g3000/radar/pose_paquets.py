"""pose_paquets.py [--ecrit] : pose le moteur de radar dans les deux arbres de paquet (projet et essai) : lignes de panel.cfg, module TBM960_Radar.wasm a cote de panel.cfg,
   ecrans assembles (greffons/pret et greffons/pret_c/pret). Peut etre relance : ce qui est deja en place n'est pas touche."""
import hashlib, os, re, shutil, sys
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; G = T + "cockpit_d/g3000/"; F = T + "cockpit_d/integration/final/"; S = T + "refonte/sauvegardes_2712/avant_moteur_radar/"; ECRIT = "--ecrit" in sys.argv
LIEUX = {"projet": (F + "projet/paquet/PackageSources/", "Rays_TBM960_Nez", "rays-aircraft-tbm960-nez", G + "greffons/pret/"), "essai": (F + "essai/paquet/PackageSources/", "Rays_TBM960_Cockpit", "rays-aircraft-tbm960-cockpit", G + "greffons/pret_c/pret/")}
L = "htmlgauge%02d = WasmInstrument/WasmInstrument.html?wasm_module=TBM960_Radar.wasm&wasm_gauge=RADAR, 1280, 0, 1132, 800, %d"
AJOUT = {"VCockpit01": [L % (1, 1)], "VCockpit02": [L % (1, 2), L % (2, 3)], "VCockpit03": [L % (1, 4)]}
NOTE = "; radar meteo : notre module dessine a droite de l'ecran, hors de la vue ; 66_radar_moteur.js porte son image dans le volet du radar (dernier nombre : volet)"
md = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None
def pose(src, dst, nom, lien=None):
    """lien : l'autre arbre porte deja ce fichier ; meme fichier sur le disque (lien), comme les modeles, les textures et les sons"""
    if md(src) == md(dst) and (not lien or os.path.samefile(lien, dst)): return
    print("  %s  %s" % ("ecrit " if ECRIT else "a ecrire", nom))
    if ECRIT:
        if os.path.exists(dst): os.makedirs(S, exist_ok=True); b = S + nom.replace("/", "_"); os.path.exists(b) or shutil.copy2(dst, b)
        os.makedirs(os.path.dirname(dst), exist_ok=True); (os.link(lien, dst + ".neuf") if lien else shutil.copyfile(src, dst + ".neuf")); os.replace(dst + ".neuf", dst)
def panneau(p, nom):
    t = open(p, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in t else "\n"; n = t
    for s, lignes in AJOUT.items():
        if lignes[0] in n: continue
        m = re.search(r"(?m)^\[%s\][^\[]*?^htmlgauge00 = [^\r\n]*" % s, n); assert m, (p, s); n = n[:m.end()] + nl + (NOTE + nl if s == "VCockpit01" else "") + nl.join(lignes) + n[m.end():]
    if n == t: return
    print("  %s  %s" % ("ecrit " if ECRIT else "a ecrire", nom))
    if ECRIT:
        os.makedirs(S, exist_ok=True); b = S + nom.replace("/", "_"); os.path.exists(b) or shutil.copy2(p, b); open(p + ".neuf", "w", encoding="utf-8", newline="").write(n); os.replace(p + ".neuf", p)
panneau(G + "config/panel.cfg", "config/panel.cfg")
premier = None
for k, (src, objet, copie, pret) in LIEUX.items():
    d = src + "SimObjects/Airplanes/" + objet + "/attachments/Rays/TBM960_Cockpit/panel/"; print(k); panneau(d + "panel.cfg", k + "/panel.cfg"); pose(G + "radar/travail/TBM960_Radar.wasm", d + "TBM960_Radar.wasm", k + "/TBM960_Radar.wasm", premier); premier = premier or d + "TBM960_Radar.wasm"
    j = src + "Copys/" + copie + "/G3000/"; assert os.path.isdir(j), j
    for r, _, fs in os.walk(pret):
        for f in fs: x = os.path.relpath(os.path.join(r, f), pret).replace("\\", "/"); pose(pret + x, j + x, k + "/G3000/" + x)
