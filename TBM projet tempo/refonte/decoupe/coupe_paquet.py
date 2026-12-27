# -*- coding: utf-8 -*-
"""Coupe en quatre les fichiers de reglage du module TBM960_Fuselage dans le paquet de la copie de travail. Sans effet si c'est deja fait.   python coupe_paquet.py <dossier du projet>"""
import os, re, shutil, sys
R = os.path.join(sys.argv[1], "paquet", "PackageSources", "SimObjects", "Airplanes", "Rays_TBM960_Nez"); AT = os.path.join(R, "attachments", "Rays"); F = os.path.join(AT, "TBM960_Fuselage"); NEUFS = ("Empennage", "Portes", "Cabine")
lit = lambda p: open(p, encoding="utf-8", newline="").read()


def ecrit(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True); avant = lit(p) if os.path.exists(p) else None
    if avant != t: open(p, "w", encoding="utf-8", newline="").write(t); print("ecrit", os.path.relpath(p, R))


# ---- pieces accrochees : les deux variantes restent identiques octet pour octet
AJOUT = """
; empennage, portes et cabine : detaches du fuselage pour que le jeu les mesure un par un et garde leur niveau detaille plus loin ; meme origine et meme decalage
; accroches au modele commun, jamais au fuselage : un clic se perd sur une piece attachee a une autre
[SIM_ATTACHMENT.13]
attachment_root="SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Empennage/"
attachment_file="model/TBM960_EMPENNAGE.xml"
attach_to_model="exterior"
attach_to_model_minsize=0
attach_offset=0,0,-1.10
alias="TBM960_EMPENNAGE"
; immatriculation du pied de derive [D] : memes noms et memes numeros que dans la piece TBM960_FUSELAGE et dans les livrees
vpainting_parameter.0="TBM960_IMMAT_COULEUR,white"
vpainting_parameter.1="TBM960_IMMAT_DERIVE_COULEUR,transparent"
vpainting_parameter.2="TBM960_IMMAT_DERIVE_ECHELLE,0.001"

[SIM_ATTACHMENT.14]
attachment_root="SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Portes/"
attachment_file="model/TBM960_PORTES.xml"
attach_to_model="exterior"
attach_to_model_minsize=0
attach_offset=0,0,-1.10
alias="TBM960_PORTES"

[SIM_ATTACHMENT.15]
attachment_root="SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Cabine/"
attachment_file="model/TBM960_CABINE.xml"
attach_to_model="exterior"
attach_to_model_minsize=0
attach_offset=0,0,-1.10
alias="TBM960_CABINE"
"""
P = [os.path.join(R, "presets", "Rays", v, "config", "attached_objects.cfg") for v in ("TBM960_Nez", "TBM960_Sons930")]; t = lit(P[0]); assert t == lit(P[1]); fin = "\r\n" if "\r\n" in t else "\n"
if "TBM960_EMPENNAGE" not in t:
    assert "[SIM_ATTACHMENT.12]" in t and "[SIM_ATTACHMENT.13]" not in t; t = t.rstrip("\r\n") + fin + AJOUT.replace("\n", fin)
    for p in P: ecrit(p, t)
# ---- feux : chaque lightdef avec le module qui porte son noeud et sa lampe, numerotes depuis 0 dans chaque fichier ; l'effet suit
OU = dict(FEU_GIVRE="Portes", FEU_SOUTE="Portes", FEU_QUEUE="Empennage", FEU_ECLATS_QUEUE="Empennage"); NOM = dict(Portes="des portes et du coffre", Empennage="de l'empennage", Cabine="de la cabine"); s = os.path.join(F, "config", "systems.cfg")
if os.path.exists(s):
    t = lit(s); fin = "\r\n" if "\r\n" in t else "\n"; L = re.findall(r"(?m)^lightdef\.\d+ = (Name:(\w+) .*?)\r?$", t); assert len(L) == 10, len(L); tete, _, _ = t.partition("lightdef.0"); G = {}
    for l, n in L: G.setdefault(OU.get(n, "Cabine"), []).append(l)
    assert {k: len(v) for k, v in G.items()} == dict(Portes=2, Empennage=2, Cabine=6)
    for m, v in G.items():
        ecrit(os.path.join(AT, "TBM960_" + m, "config", "systems.cfg"), tete.replace("feux du fuselage", "feux " + NOM[m]) + fin.join("lightdef.%d = %s" % (i, l) for i, l in enumerate(v)) + fin)
        for e in {re.search(r"#EffectFile:(\w+)", l).group(1) for l in v}:
            a = os.path.join(F, "effects", e + ".fx")
            if os.path.exists(a): b = os.path.join(AT, "TBM960_" + m, "effects", e + ".fx"); os.makedirs(os.path.dirname(b), exist_ok=True); shutil.move(a, b); print("deplace", os.path.relpath(b, R))
            else: assert e.startswith("LIGHT_ASOBO"), e
    assert not os.listdir(os.path.join(F, "effects")); os.rmdir(os.path.join(F, "effects")); os.remove(s); os.rmdir(os.path.dirname(s)); print("retire", os.path.relpath(s, R))
# ---- immatriculation : les numeros de section VPainting sont uniques dans tout l'avion ; les trois parametres restent declares dans les deux fichiers, avec les memes numeros que dans les livrees
p = os.path.join(F, "panel", "panel.cfg"); t = lit(p); fin = "\r\n" if "\r\n" in t else "\n"
if "[VPainting02]" in t:
    i, k = t.index("[VPainting01]"), t.index("; pied de derive"); un, deux = t[i:k], t[k:]; milieu = t[t.index("[Version]"):i]
    ecrit(p, t[:t.index("[Version]")].rstrip("\r\n") + fin + "; Le pied de derive (section VPainting02) est dans le module TBM960_Empennage ; les trois parametres restent dans les deux fichiers, comme dans les livrees" + fin * 2 + milieu + un.rstrip("\r\n") + fin)
    ecrit(os.path.join(AT, "TBM960_Empennage", "panel", "panel.cfg"), fin.join(("; TBM 960 : immatriculation du pied de derive, sur le materiau Registration_Number_Derive du modele TBM960_EMPENNAGE", "; Meme texte que sur les flancs (module TBM960_Fuselage) [D] pages Registration Numbers et panel.cfg", "; La section VPainting02 n'existe que dans ce fichier : les numeros sont uniques dans tout l'avion [D] page Modular SimObject Merging (Panel Folder)", "")) + fin + milieu + deux)
# ---- textures : celles du fuselage
for m in NEUFS: ecrit(os.path.join(AT, "TBM960_" + m, "texture", "texture.cfg"), lit(os.path.join(AT, "TBM960_Poste", "texture", "texture.cfg")))
# ---- commentaires qui nomment le module
for f, a, b in (("common/config/flight_model.cfg", "; Name : repris par les comportements du modele TBM960_FUSELAGE", "; Name : repris par les comportements du modele TBM960_PORTES"), ("common/config/systems.cfg", "; premier circuit de chaque type : les feux du module TBM960_Fuselage s'y rattachent par Index:1", "; premier circuit de chaque type : les feux des modules TBM960_Portes, TBM960_Cabine et TBM960_Empennage s'y rattachent par Index:1")):
    p = os.path.join(R, *f.split("/")); t = lit(p)
    if a in t: ecrit(p, t.replace(a, b))
