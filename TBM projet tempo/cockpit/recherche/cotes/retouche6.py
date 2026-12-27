# -*- coding: utf-8 -*-
def charge(f): return open(f, encoding="utf-8").read()
def ecrit(f, s): open(f, "w", encoding="utf-8").write(s)
def rr(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:90]); return s.replace(a, b)
# --- elements.py
s = charge("elements.py")
s = rr(s, '(("gauche", 11.478, 9.605, 19.958, 18.445), ("droit", 9.005,', '(("gauche", 11.478, 9.605, 19.958, 18.445), ("droite", 9.005,')
s = rr(s, 'x -22,6..-22,5 y -2,1 ; droite basse x -21,6..-21,9 y -10,4..-10,6', 'x -22.55, y -2.1 ; droite basse x -21.75, y -10.5')
s = rr(s, 'AV, AP, DE = "avant MOD70-0800-00", "après MOD70-0800-00", "les deux"', 'AV, AP, DE, OPT = "avant MOD70-0800-00", "après MOD70-0800-00", "les deux", "après MOD70-0800-00, seulement avec l\'option ANCILL"')
ecrit("elements.py", s)
# --- postmod3.py
s = charge("postmod3.py")
s = rr(s, 'cadre("cadre gravé CB LIGHT (colonne)", "GAU-012", (186.25, 322.5), (190.75, 378.75), (72, 391.25))', 'cadre("cadre gravé CB LIGHT (colonne)", "GAU-012", (186.25, 322.5), (190.75, 378.75), (72, 391.25)); O[-1]["norme"] = EL.OPT')
s = rr(s, '"poussoir rond lumineux", "partie blanche de 7,3 mm ; sans ANCILL, cette place reste vide")', '"poussoir rond lumineux", "partie blanche de 7,3 mm ; sans ANCILL, cette place reste vide"); O[-1]["norme"] = EL.OPT')
s = rr(s, 'O[-1].update(largeur_mm=22.0,', 'O[-1].update(norme=EL.OPT, largeur_mm=22.0,')
s = rr(s, 'Restent en place : DISPLAY BACKUP (écart 1 mm), micro de bord (0,5 mm)', 'Restent en place : DISPLAY BACKUP (écart 2 mm au plus), micro de bord (0,7 mm)')
ecrit("postmod3.py", s)
# --- ecrire_faits.py
s = charge("ecrire_faits.py")
s = rr(s, 'AV, AP, DE = EL.AV, EL.AP, EL.DE', 'AV, AP, DE, OPT = EL.AV, EL.AP, EL.DE, EL.OPT')
s = rr(s, 'n = {AV: "avant", AP: "après", DE: ""}[d["norme"]]', 'n = {AV: "avant", AP: "après", DE: "", OPT: "option"}[d["norme"]]')
s = rr(s, 'DE: "identique avant et après : à construire"}', 'DE: "identique avant et après : à construire", OPT: "à construire seulement si l\'avion a l\'option ANCILL (la figure 7.3.6 du manuel ne l\'a pas)"}')
s = rr(s, '« avant » = à ne PAS construire ; vide = identique.")', '« avant » = à ne PAS construire ; « option » = seulement avec l\'option ANCILL ; vide = identique.")\nw("- **Saillies** : estimées [E], sauf celle des voyants MASTER, mesurée.")')
s = rr(s, 'saillie_mm = ce qui dépasse de la tôle.', 'saillie_mm = ce qui dépasse de la tôle, estimé [E] sauf pour les voyants MASTER.')
i = s.index('("Centrage de référence"'); j = s.index('"")]', i) + 4
s = s[:i] + '''("Centrage, formule", "% de corde = (bras en m − 4,392) / 1,51 × 100", "D", "PIM 960, pdf 582 ; en pouces, pdf 588 : (bras − 172,93) / 59,45", "0 % à a −129,68 ; 25 % à a −144,54"), ("Centrage permis à 3 454 kg", "34,4 à 34,7 % : bras 4,912 à 4,916 m, a −150,1 à −150,3", "D", "certificat EASA.A.010, numéro 22, page 18", "à 3 354 kg : 23,8 à 35 % ; à 2 835 kg : 18 à 35,5 %"), ("Masses maximales", "rampe 3 470 kg, décollage 3 454, atterrissage 3 225, sans carburant 2 836", "D", "PIM 960, pdf 582", ""), ("Charges de soute", "avant 50 kg, arrière 100 kg, zone des sièges arrière 80 kg", "D", "PIM 960, pdf 582", "")]''' + s[j:]
s = rr(s, '"Certificat de type EASA A.010, issue 20 (déjà dans le projet)."', '"Certificat de type EASA.A.010, numéro 22, 24 avril 2026, page 18 (déjà dans le projet : ailes/recherche/cotes/tcds_easa_a010_i22.pdf)."')
s = rr(s, '"certificat de type EASA : référence 3 000 mm en avant de cette face ; le modèle a son pare-feu à −75,8"', '"certificat EASA.A.010, page 18 : référence 3 000 mm en avant de cette face ; le modèle a son pare-feu à −75,8"')
s = rr(s, '("Œil du pilote (donné)", -135.0, "D", "projet")', '("Œil du pilote (donné)", -135.0, "projet", "consigne")')
s = rr(s, '"corps 47,6 × 14,7 × 19,1 ; saillie 14,5 ; trou de panneau 11,1"', '"corps : largeur 14,7, hauteur 19,1, longueur 47,6 ; saillie dans le poste 14,5 ; trou de panneau 11,1"')
s = rr(s, '[[k, "`" + v["equation"].replace(".", ",") + "`", fr(v["inclinaison_deg"]) + "°", v.get("note", "sur la verticale, haut vers le nez")] for k, v in PLANS.items()]', '[[k, "`" + v["equation"].replace(".", ",") + "`", fr(v["inclinaison_deg"]) + "°", v["description"] + " ; " + v.get("note", "inclinaison sur la verticale, haut vers le nez")] for k, v in PLANS.items()]')
s = rr(s, 'note = re.sub(r"(^| ; )écart entre (photos|lectures) [\\d.]+ mm", "", d.get("note", "")).strip(" ;")', 'note = re.sub(r"(^| ; )écart entre (photos|lectures) [\\d.]+ mm", "", d.get("note", "")).strip(" ;"); note = re.sub(r"(?<=\\d)\\.(?=\\d)", ",", note) if "7.3.6" not in note else note; note = re.sub(r"(?<=[ (])-(?=\\d)", "−", note).replace("saillie estimée", "").strip(" ;")')
ecrit("ecrire_faits.py", s); print("ok")
