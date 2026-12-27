# -*- coding: utf-8 -*-
"""Scenarios nes de la relecture de la 0.7.0 : chacun reproduit un defaut trouve, et doit rester bon."""
import scenarios as S
from scenarios import Avion, verifie, lance, etats, R

def pousse(a, v=1): a.demar = v; a.dem_t = 0 if v else a.dem_t
# 1. courant coupe pendant la ventilation qui suit un depart manque, puis nouveau depart
a = Avion(); a.bougies_ok = False; lance(a); a.jusqua(lambda s: s.m["L_FADEC_ETAT"] == 5); a.va(8); a.bus = 0.01; a.va(20); arret = a.demar; v0 = a.m["L_VENTIL_T"]; a.bougies_ok = True; a.bus = 25; a.va(60); a.vanne = 0; pousse(a); ok = a.jusqua(lambda s: s.m["L_FADEC_ETAT"] == 4, 60)
verifie("courant coupe en ventilation, puis depart", ok and arret == 0 and v0 == 0, "etats %s ; demarreur sans courant %d, reste de ventilation %.1f" % (etats(a), arret, v0))
# 2. creux de tension sous demarreur : un seul depart compte
a = Avion(); lance(a); a.va(3); a.bus = 12; a.va(4); a.bus = 24; ok = a.jusqua(lambda s: s.m["L_FADEC_ETAT"] == 4, 60)
verifie("creux de tension a 12 V sous le demarreur", ok and a.m["L_DEM_NB"] == 1 and a.m["L_U_DEPARTS"] == 1 and a.m["L_U_DEMAR"] < .1, "departs comptes %d, usure du demarreur %.2f %%, etats %s" % (a.m["L_DEM_NB"], a.m["L_U_DEMAR"], etats(a)))
# 3. demarreur pousse pendant que le moteur ralentit encore, sans flamme possible : le FADEC reprend la main
for apres in (3, 5):
    a = Avion(); lance(a); a.jusqua(lambda s: s.m["L_FADEC_ETAT"] == 4); a.va(20); a.vanne = 0; a.arret = 1; a.va(apres); n = a.n1; e0 = a.m["L_FADEC_ETAT"]; a.arret = 0; a.bougies_ok = False; a.vanne = 0; pousse(a); a.va(100)
    verifie("demarreur %d s apres l'arret, sans flamme" % apres, a.demar == 0 and a.m["L_FADEC_CAUSE"] == 1 and a.vanne == 0, "Ng %.0f a l'appui, etat %d ; 100 s apres : demarreur %d, vanne %d, cause %d, etats %s" % (n, e0, a.demar, a.vanne, a.m["L_FADEC_CAUSE"], etats(a)))
# 4. en vol sans flamme : 80 s de demarreur au plus, et le pilote peut abandonner
a = Avion(oat=5, alt=5000, mach=.25, sol=0); a.bougies_ok = False; lance(a); t0 = a.t; a.va(100)
verifie("rallumage en vol sans flamme : 80 s au plus", a.demar == 0 and a.m["L_FADEC_CAUSE"] == 5, "cause %d, etats %s" % (a.m["L_FADEC_CAUSE"], etats(a)))
a = Avion(oat=5, alt=5000, mach=.25, sol=0); a.bougies_ok = False; lance(a); a.va(20); a.m["L_ABANDON_DEMANDE"] = 1; a.va(70)
verifie("rallumage en vol : abandon du pilote a 20 s", a.demar == 0 and a.m["L_FADEC_CAUSE"] == 4, "cause %d, etats %s" % (a.m["L_FADEC_CAUSE"], etats(a)))
# 5. Ng affiche pendant la fin du depart : jamais plus de 3 points au-dessus du vrai
a = Avion(); lance(a); pire = 0
while a.t - 1000 < 60:
    a.va(1 / 60)
    if a.n1 > 50 and a.feu: pire = max(pire, a.m["L_NG_PCT"] - a.n1)
verifie("Ng affiche a la fin du depart", pire < 3, "ecart maximal %.1f points" % pire)
# 6. drapeau demande et non obtenu : message apres 10 s ; drapeau obtenu : rien
def vole(a): a.feu = a.vanne = 1; a.n1 = 80; a.np = 1925; a.manette = 40; a.bus = 28
a = Avion(oat=5, alt=5000, mach=.25, sol=0); vole(a); a.va(5); a.m["L_BETA"] = 20; a.m["L_GND_FEATHER_DEMANDE"] = 1; a.va(9); avant = a.m["L_CAS_FEATHER_MISM"]; a.va(4); apres = a.m["L_CAS_FEATHER_MISM"]
b = Avion(); vole(b); b.manette = 0; b.va(5); b.m["L_BETA"] = 86; b.m["L_GND_FEATHER_DEMANDE"] = b.m["L_GND_FEATHER"] = 1; b.va(15)
verifie("drapeau demande et non obtenu", avant == 0 and apres == 2 and b.m["L_CAS_FEATHER_MISM"] == 0, "9 s : %d, 13 s : %d ; drapeau obtenu : %d" % (avant, apres, b.m["L_CAS_FEATHER_MISM"]))
# 7. ISA+37 au niveau de la mer : 100 % (manuel, tableau 5.9.5)
a = Avion(oat=52); vole(a); a.manette = 100; a.va(40); h = a.hist[-1]
verifie("ISA+37, niveau de la mer, plein gaz", abs(h[2] - 100) < 1.2 and h[5] > 99.5, "couple %.1f %%, disponible %.1f, Ng affiche %.1f, ITT %.0f" % (h[2], h[5], a.m["L_NG_PCT"], h[4]))
# 8. moteur use et forte chaleur : le couple ne bat pas
for alt, oat, us in ((8000, 36, 30), (6000, 40, 100), (0, 50, 60)):
    a = Avion(oat=oat, alt=alt, U_COMPR=us, U_CHAUD=us); vole(a); a.manette = 100; a.va(40); c = [h[2] for h in a.hist[-1200:]]
    verifie("moteur use a %d %%, %d ft, %d C" % (us, alt, oat), max(c) - min(c) < 1.5 and a.m["L_NG_PCT"] < 104.2, "couple %.1f a %.1f %%, disponible %.1f, Ng affiche %.1f" % (min(c), max(c), a.m["L_TRQ_DISPO"], a.m["L_NG_PCT"]))
print("%d controles, %d reussis" % (len(R), sum(R)))
