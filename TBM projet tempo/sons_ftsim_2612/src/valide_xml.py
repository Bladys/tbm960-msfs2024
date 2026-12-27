# -*- coding: utf-8 -*-
"""Passe le contrôle des générateurs existants (pages officielles, emplacements, unités, fichiers) sur l'ancien et le nouveau sound.xml : aucune faute nouvelle n'est admise. Contrôle aussi que le reste n'a pas bougé."""
import contextlib, io, os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(ICI, "..", "..")); sys.path[:0] = [T + "/sons/src"]
import verifier_sons_nuit as V
from commun import lire_wav
B = T + "/sons_ftsim_2612/sortie"; W = B + "/wav"; P = "/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/presets/Rays/TBM960_Sons930/sound"
def passe(d, wavs):
    V.DOSSIER = d; r = V.regles(); racine, sons = V.lire_sons(r); V.ECHECS.clear(); o = io.StringIO()
    with contextlib.redirect_stdout(o): V.controle_xml(racine, sons, r, wavs)
    return racine, sons, [l for l in o.getvalue().splitlines() if l.startswith(("ÉCHEC", "RÉUSSI"))]
ET0 = V.ET.parse
def sans_paquet(p):
    """L'ancien contrôle ne connaît ni le paquet principal ni les bruits de commandes : sections vérifiées ailleurs, écartées ici."""
    a = ET0(p); r = a.getroot(); [r.remove(q) for q in list(r) if q.tag in ("WwisePackages", "AnimationSounds")]; return a
V.ET = type("ET", (), dict(parse=staticmethod(sans_paquet))); ok = True
for pose, src in (("pose_source", T + "/refonte/avion/projet" + P), ("pose_integration", T + "/cockpit_d/integration/final/projet" + P)):
    anciens = {f[:-4] for f in os.listdir(src) if f.endswith(".wav")}; retires = {l.strip()[:-4] for l in open(B + "/" + pose + "/A_RETIRER.txt", encoding="utf-8") if l.strip()}; neufs = {f[:-4] for f in os.listdir(W)}
    _, sa, a = passe(src, anciens); _, sn, n = passe(B + "/" + pose, (anciens - retires) | neufs); print("\n== %s : %d sons avant, %d après" % (pose, len(sa), len(sn)))
    for x, y in zip(a, n): print("  avant", x[:230]); print("  après", y[:230])
    def fautes(L): return {m for l in L if l.startswith("ÉCHEC") for m in l.split(" : ", 1)[-1].split(" ")}
    neuves = {q for q in fautes(n) - fautes(a) if q.strip()}; print("  fautes nouvelles :", neuves or "aucune")
    net = lambda s: re.sub(r"\t\t<!--[^\n]*-->\r?\n", "", s); bl = lambda p, moi: [m for m in re.findall(r"\t+<Sound [^\n]*(?:/>|>\r?\n(?:\t[^\n]*\n)+?\t+</Sound>)", net(open(p, encoding="utf-8", newline="").read())) if not re.search(moi, m)]
    x, y = bl(src + "/sound.xml", r'FileName="(p_|b_|tur_|hel_lib_|inv_|dem_vent_)'), bl(B + "/" + pose + "/sound.xml", r'FileName="f_'); print("  entrées gardées : %d, identiques au caractère près : %s" % (len(x), x == y)); ok &= x == y
for f in sorted(os.listdir(W)):
    i, x = lire_wav(W + "/" + f); ok &= i == (1, 2, 44100, "NONE") and abs(x).max() < .999
print("\nwav mono 16 bits 44,1 kHz sans écrêtage, et reste intact :", ok)
