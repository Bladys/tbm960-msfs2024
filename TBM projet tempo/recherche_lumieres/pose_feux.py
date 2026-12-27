# -*- coding: utf-8 -*-
"""pose_feux.py : nos effets de feux exterieurs a la place de ceux d'Asobo (207 cd en position, 63 cd en eclats, trop faibles), et phares inclines vers le sol. Se relance sans dommage."""
import os, re
P = "refonte/avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_"
def fx(note, coul, inten, portee, dedans, dehors, taille, eclat=None):
    return ("; %s\n[Particle.0]\nX Scale=1.00,1.00\nY Scale=1.00,1.00\nFade In=0.75,0.75\nFade Out=0.75,0.75\n\n[ParticleAttributes.0]\nBlend Mode=2\nColor Start=%s\nColor End=%s\n\n[LightAttributes.0]\nType=spot\nSize=%.2f\nRange=%d\nIntensity=%d\nSoftness=0.35\nSpotInner=%d\nSpotOuter=%d\nVolumetric=1\nChannelInterior=0\nChannelExterior=1\n" % (note, coul, coul, taille, portee, inten, dedans, dehors)) + ("\n[Eclat]\nRate=%s\nLifetime=%s\n" % eclat if eclat else "")
E = dict(TBM960_NAV_ROUGE=fx("Feu de position rouge ; 40 cd au moins sur l'avion, renforce pour le jeu", "255,18,10", 1000, 40, 70, 110, .04),
         TBM960_NAV_VERTE=fx("Feu de position vert ; 40 cd au moins sur l'avion, renforce pour le jeu", "10,255,70", 1000, 40, 70, 110, .04),
         TBM960_NAV_BLANCHE=fx("Feu de position blanc de queue ; renforce pour le jeu", "255,248,235", 500, 40, 50, 90, .04),
         TBM960_ECLATS=fx("Feu a eclats blanc ; 400 cd effectifs au moins, soit 1 200 cd pendant un eclat d'un dixieme de seconde ; renforce pour le jeu", "240,246,255", 6000, 60, 75, 110, .05, ("0.90,0.90", "0.10,0.10")))
def ecrit(f, t):
    os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w", encoding="utf-8", newline="\n").write(t)
OU = {"Aile_Gauche": ("TBM960_NAV_ROUGE", "TBM960_ECLATS"), "Aile_Droite": ("TBM960_NAV_VERTE", "TBM960_ECLATS"), "Empennage": ("TBM960_NAV_BLANCHE", "TBM960_ECLATS")}
for m, L in OU.items():
    for n in L: ecrit(P + m + "/effects/" + n + ".fx", E[n])
CH = {"LIGHT_ASOBO_NavigationRed": "TBM960_NAV_ROUGE", "LIGHT_ASOBO_NavigationGreen": "TBM960_NAV_VERTE", "LIGHT_ASOBO_NavigationWhite": "TBM960_NAV_BLANCHE", "LIGHT_ASOBO_StrobeSimple": "TBM960_ECLATS"}
INCL = {"PhareAtterrissageGauche": 2, "PhareAtterrissageDroit": 2, "PhareRoulageGauche": 4, "PhareRoulageDroit": 4, "PhareTrainAvant": 5}      # degres vers le bas, en plus de l'axe du noeud ; signe releve sur A350, GA-8 et PA-24
for m in list(OU) + ["Train"]:
    f = P + m + "/config/systems.cfg"; t = open(f, encoding="utf-8").read()
    for a, b in CH.items(): t = t.replace("#EffectFile:%s " % a, "#EffectFile:%s " % b)
    for n, d in INCL.items(): t = re.sub(r"(Name:%s .*?#LocalRotation:)[-\d.]+,0,0" % n, r"\g<1>%d,0,0" % d, t)
    ecrit(f, t); print(m, re.findall(r"Name:(\S+) .*?LocalRotation:(\S+) #EffectFile:(\S+)", t))
f = P + "Portes/effects/TBM960_PHARE_GIVRE.fx"; t = re.sub(r"(?m)^Intensity=\d+", "Intensity=4000", open(f, encoding="utf-8").read()); ecrit(f, t)
