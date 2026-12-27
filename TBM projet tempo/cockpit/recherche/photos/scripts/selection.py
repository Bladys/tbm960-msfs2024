# copie les images retenues (60 au plus) dans images/ avec un nom clair et écrit la liste dans faits/faits_photos.json
import json, os, shutil
from PIL import Image

D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos"
F = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits"
B = D + "/brouillon/"
YT = "https://www.youtube.com/watch?v=%s&t=%ds"
AOPA = "https://www.aopa.org/-/media/Images/AOPA-Main/News-and-Media/Publications/Pilot-Magazine/2022/2206/2206p_turbine/"
COM = "https://commons.wikimedia.org/wiki/File:EBACE_2023,_Le_Grand-Saconnex_(%s).jpg"
GUIDE = "https://huginnaviation.com/wp-content/uploads/2025/05/DAHER-TBM-Essential-Guide.pdf (page 13)"
V0 = ("avion gris, filet orange, construit en 2025 (vidéo donnée en référence)", "post-MOD 0800, avec ANCILL", "V0XP2xJzegQ")
JB = ("N960JB", "post-MOD 0800, sans ANCILL", None)
NZ = ("N960Z (2024)", "post-MOD 0800, avec ANCILL", "2SUY8ULXEl0")
HF = ("F-HAHF, série 1409 (2022)", "pré-MOD 0800", None)
LIC_CC = "Matti Blume, CC BY-SA 4.0"
REF = "référence de travail seulement, ne pas redistribuer"

# nom, source, zone, avion, norme, adresse, licence, ce que l'image montre, qualité (5 = lecture directe des textes, 1 = ambiance)
L = [
 ("01a_planche_FWWRJ_sol_ecrans_allumes.jpg", "img/tbmaero/dashboard-2022-retouches-RVB.jpg", "planche entière", "F-WWRJ (avion d'essai, 2022)", "pré-MOD 0800", "https://www.tbm.aero/medias_front/pages/tbm960/dashboard-2022-retouches-RVB.jpg", REF, "Vue presque de face de tout le poste, moteur coupé, écrans allumés. Photo RETOUCHÉE : textes « ELECTRICAL POWER », « CONTROL » à ne pas copier.", 5),
 ("01b_planche_FHAHF_plein_jour.jpg", "img/commons/EB237656.jpg", "planche entière", HF[0], HF[1], COM % "EB237656", LIC_CC, "Planche vue de la porte pilote, lumière du jour, écrans éteints. Matières, vis, joints, bague en nid d'abeille, marchepied.", 5),
 ("01c_planche_FHAHF_en_vol.jpg", "img/aopa/2206t_tbm_07.jpg", "planche entière", HF[0], HF[1], AOPA + "2206t_tbm_07.jpg", REF, "Planche entière en vol, écrans et voyants dans leur état de croisière.", 5),
 ("01d_planche_guide2025_beige.png", "essential/img/p013_x336_1523x1105.png", "planche entière", "avion du guide Daher 2025", "post-MOD 0800", GUIDE, REF, "Tout le poste beige vu de l'arrière : sièges, moquette, sangle de secours du train, échelle repliée, extincteur.", 4),
 ("01e_planche_nuit_en_vol.png", "vid/RvUq_955s_nuit_planche.png", "planche entière", "N960JB [E]", JB[1], YT % ("RvUqWsNQA3Q", 955), REF, "La seule vue nette de toute la planche rétroéclairée de nuit : textes et cadres blancs, HomeSafe orange, arc TEMP bleu et rouge.", 4),
 ("01f_poste_en_vol_vue_arriere_droite.png", "vid/VOgr_860s_poste_en_vol.png", "planche entière", "N1253C", "pré-MOD 0800", YT % ("VOgrbLMMDSQ", 860), REF, "Poste entier en vol : plafond, pare-soleil fumés, montant central, casquette, hélice floue devant le pare-brise.", 4),
 ("01g_poste_au_sol_place_droite.png", "vid/2SUY_134s_console_poste.png", "planche entière", NZ[0], NZ[1], YT % (NZ[2], 134), REF, "Planche et console vues de la place droite, écrans allumés au sol.", 4),

 ("02a_plafond_moitie_gauche.png", "vid/V0XP_2376s.png", "panneau supérieur", V0[0], V0[1], YT % (V0[2], 2376), REF, "TEST, EXT LIGHTS, INT LIGHTS, ELECTRIC POWER : textes lisibles.", 4),
 ("02b_plafond_moitie_droite.png", "vid/V0XP_2402s.png", "panneau supérieur", V0[0], V0[1], YT % (V0[2], 2402), REF, "ENGINE / FUEL, AP / TRIMS, ELT : textes lisibles.", 4),
 ("02c_plafond_moteur_de_face_FHAHF.jpg", "img/aopa/2206t_tbm_06.jpg", "panneau supérieur", HF[0], HF[1], AOPA + "2206t_tbm_06.jpg", REF, "ENGINE / FUEL de face, garde rouge relevée, anneaux bleus allumés. La meilleure image pour les textes et les leviers.", 5),
 ("02d_plafond_moteur_en_vol.png", "vid/rSfy_85s_plafond_moteur_vol.png", "panneau supérieur", *JB[:2], YT % ("rSfyakosm7A", 85), REF, "En vol, moteur tournant : garde baissée, barre de coupure, anneaux bleus, ogives métal.", 5),
 ("02e_plafond_starter_aptrims_en_vol.png", "vid/rSfy_80s_moteur_droite.png", "panneau supérieur", *JB[:2], YT % ("rSfyakosm7A", 80), REF, "STARTER et AP / TRIMS : écrou métal, manchon rouge orangé.", 5),

 ("03a_tableau_gauche_entier.png", "vid/V0XP_2616s.png", "tableau gauche", V0[0], V0[1], YT % (V0[2], 2616), REF, "Bord gauche à quatre cadres, plaque ANCILL / HOUR METER / MICRO, volants, frein de parc.", 4),
 ("03b_degivrage_horametre.png", "vid/V0XP_2320s.png", "tableau gauche", V0[0], V0[1], YT % (V0[2], 2320), REF, "DE ICE SYSTEM de face ; capots transparents ; joint et tranche du cadre de porte.", 5),
 ("03c_degivrage_bord_gauche_NJB.png", "vid/WNnn_131s_degivrage_porte.png", "tableau gauche", *JB[:2], YT % ("WNnnKuvnjEw", 131), REF, "Bord gauche à trois cadres, CB LIGHT en bas, aérateur métal, étiquette HOLD TO UNLOCK, cuir du volant.", 4),
 ("03d_horametre_micro_premod.png", "vid/VOgr_310s_zoom_horametre_premod.png", "tableau gauche", "N1253C", "pré-MOD 0800", YT % ("VOgrbLMMDSQ", 310), REF, "Version à leviers noirs ; compteur à cadre blanc 1/10 ; mots MICRO et OFF allumés.", 4),
 ("03e_train_frein_pressurisation.png", "vid/2SUY_140s_zoom_train_frein_ecs.png", "tableau gauche", NZ[0], NZ[1], YT % (NZ[2], 140), REF, "Train, frein de parc, DUMP, BLEED, FAN, TEMP : tout dans une seule image, voyants verts allumés.", 5),
 ("03f_tableau_gauche_nuit.png", "vid/RvUq_955s_nuit_bas_gauche.png", "tableau gauche", "N960JB [E]", JB[1], YT % ("RvUqWsNQA3Q", 955), REF, "Gravures et filets éclairés, AUTO bleu clair d'INERT SEP, NORM vert.", 4),
 ("03g_bas_du_poste_vu_du_pilote.png", "vid/WNnn_48s_bas_vu_du_pilote.png", "tableau gauche", *JB[:2], YT % ("WNnnKuvnjEw", 48), REF, "Ce que voit le pilote en baissant les yeux : volant, train, ECS, console, creux du flanc gauche.", 4),

 ("04a_bandeau_haut_en_vol.png", "vid/rSfy_24s_bandeau_haut_vol.png", "centre", *JB[:2], YT % ("rSfyakosm7A", 24), REF, "MASTER, MD302, LVL, GMC 711, plaque d'immatriculation, haut des écrans.", 5),
 ("04b_homesafe_gmc_en_vol.png", "vid/rSfy_28s_homesafe_gmc_vol.png", "centre", *JB[:2], YT % ("rSfyakosm7A", 28), REF, "Bosse HomeSafe et GMC 711 sous la casquette.", 4),
 ("04c_homesafe_gros_plan.png", "vid/Z_2082_homesafe.png", "centre", V0[0], V0[1], YT % (V0[2], 2082), REF, "Bouton, anneau orange ouvert, textes, pictogramme, deux vis noyées, grain du similicuir.", 5),
 ("04d_ecs_gtc_crepuscule.png", "vid/RvUq_510s_ecs_gtc.png", "centre", "N960JB [E]", JB[1], YT % ("RvUqWsNQA3Q", 510), REF, "ECS et GTC 580 à la tombée du jour, gravures à demi éclairées.", 4),
 ("04e_homesafe_gmc_nuit.png", "vid/RvUq_955s_nuit_homesafe_gmc.png", "centre", "N960JB [E]", JB[1], YT % ("RvUqWsNQA3Q", 955), REF, "HomeSafe et GMC 711 de nuit : arcs blancs, barres blanches des modes actifs, LVL cyan.", 4),

 ("05a_tableau_droit_en_vol.png", "vid/rSfy_71s_tableau_droit.png", "tableau droit", *JB[:2], YT % ("rSfyakosm7A", 71), REF, "Vide-poche, PFD droit, DISPLAY BACKUP et BARO de la joue droite, bourrelet de casquette.", 5),
 ("05b_flanc_droit.png", "vid/V0XP_2505s.png", "tableau droit", V0[0], V0[1], YT % (V0[2], 2505), REF, "Volant droit, disjoncteurs, extincteur, accoudoir cousu, bas du flanc droit.", 4),
 ("05c_bas_droit_prise_statique.png", "vid/WNnn_57s_bas_droit_statique.png", "tableau droit", *JB[:2], YT % ("WNnnKuvnjEw", 57), REF, "Tirette ALTERNATE STATIC SOURCE, boîtier RAM AIR, creux de la poignée des palonniers.", 4),
 ("05d_ram_air_puits_pieds_droit.png", "vid/2SUY_140s_zoom_puits_droit_ramair.png", "tableau droit", NZ[0], NZ[1], YT % (NZ[2], 140), REF, "Étiquette RAM AIR, commande carrée, deux ouvertures ovales au fond du puits.", 3),

 ("06a_console_entiere.png", "vid/V0XP_2164s.png", "console", V0[0], V0[1], YT % (V0[2], 2164), REF, "Console entière, pommeau, compensateur, sélecteur, moquette, disjoncteurs.", 5),
 ("06b_console_de_dessus_FHAHF.jpg", "img/aopa/2206t_tbm_08.jpg", "console", HF[0], HF[1], AOPA + "2206t_tbm_08.jpg", REF, "La meilleure image de console : cuir, tissu des lèvres, grille des volets, tous les repères. Textes ECS « CONTROL » et « CREW » propres à cet avion.", 5),
 ("06c_console_face_arriere_selecteur.png", "vid/WNnn_174s_console_arriere.png", "console", *JB[:2], YT % ("WNnnKuvnjEw", 174), REF, "Face arrière, sélecteur, trappe, palette de volets de profil, sangle au plancher.", 4),
 ("06d_console_volets_place_droite.png", "vid/2SUY_370s_console_volets.png", "console", NZ[0], NZ[1], YT % (NZ[2], 370), REF, "Palette de volets et grille UP / TO / LDG vues de la droite.", 4),
 ("06e_pommeau_couture.png", "vid/rSfy_54s_pommeau.png", "console", *JB[:2], YT % ("rSfyakosm7A", 54), REF, "Pommeau vu de l'arrière : cuir, double couture noire, tige.", 4),
 ("06f_selecteur_carburant.png", "vid/Z_2164_selecteur.png", "console", V0[0], V0[1], YT % (V0[2], 2164), REF, "FUEL TANK SELECTOR : secteurs blancs, secteurs rouges, trait blanc, plastique poli.", 5),

 ("07a_disjoncteurs.png", "vid/Z_2505_disj.png", "disjoncteurs", V0[0], V0[1], YT % (V0[2], 2505), REF, "Panneau presque entier ; collerettes rouges FADEC CH.A et CH.B ; extincteur.", 3),
 ("07b_disjoncteurs_bloc_haut.png", "vid/Z_2505_disj_haut.png", "disjoncteurs", V0[0], V0[1], YT % (V0[2], 2505), REF, "Bloc du haut : RUD TRIM bleu, LDG GEAR blanc, MASTER vert.", 3),

 ("08a_volant_droit_de_face.png", "vid/rSfy_66s_volant_droit_entier.png", "volant", *JB[:2], YT % ("rSfyakosm7A", 66), REF, "Volant droit entier de face : la meilleure vue des deux cornes.", 5),
 ("08b_volant_gauche_de_face.png", "vid/V0XP_2275s.png", "volant", V0[0], V0[1], YT % (V0[2], 2275), REF, "Volant gauche entier, train et ECS derrière.", 4),
 ("08c_corne_compensateur.png", "vid/rSfy_66s_zoom_corne_trim.png", "volant", *JB[:2], YT % ("rSfyakosm7A", 66), REF, "Gros plan du bouton annelé de compensateur et du bouton rouge AP / TRIM DISC.", 5),

 ("09a_palonniers_gauche.png", "vid/V0XP_2255s.png", "palonniers", V0[0], V0[1], YT % (V0[2], 2255), REF, "Pédales en deux parties striées, colonne centrale, prises sous la planche, usure.", 4),

 ("10a_sieges_avant_housses.jpg", "img/commons/EB237655.jpg", "sièges", HF[0], HF[1], COM % "EB237655", LIC_CC, "Sièges avant sous housses noires, ceintures, masque, flanc droit.", 5),
 ("10b_sieges_avant_cuir_ruban_rouge.jpg", "img/aopa/2206t_tbm_04.jpg", "sièges", HF[0], HF[1], AOPA + "2206t_tbm_04.jpg", REF, "Cuir noir perforé, ruban et couture rouges.", 5),

 ("11a_porte_pilote_garniture.png", "vid/Z_2520_porte.png", "porte pilote", V0[0], V0[1], YT % (V0[2], 2520), REF, "Garniture beige : étiquettes en arc, bouton, aérateur, tirette chromée, couture.", 4),
 ("11b_porte_pilote_entiere.png", "vid/tayZ_326s_porte_pilote.png", "porte pilote", "N279SF (salon du Bourget 2023)", "pré-MOD 0800", YT % ("tayZ7J5hvlQ", 326), REF, "Porte ouverte entière, garniture deux tons, levier, cadre et gâches.", 4),
 ("11c_porte_marchepied.jpg", "img/aopa/2206t_tbm_03.jpg", "porte pilote", HF[0], HF[1], AOPA + "2206t_tbm_03.jpg", REF, "Porte ouverte et marchepied déplié.", 5),

 ("12a_plafond_details_panel_emer.png", "vid/WNnn_17s_plafond_details.png", "plafond", *JB[:2], YT % ("WNnnKuvnjEw", 17), REF, "Molette PANEL EMER, haut-parleur perforé, projecteur orientable, plafonnier, aérateur, creux du masque.", 4),
 ("12b_plafond_oxygene_aerateur.png", "vid/WNnn_124s_plafond_oxygen_aerateur.png", "plafond", *JB[:2], YT % ("WNnnKuvnjEw", 124), REF, "Interrupteur OXYGEN dans son creux, aérateur, capot du montant central.", 4),
 ("12c_plafond_equipage.png", "vid/2SUY_300s_plafond_equipage.png", "plafond", NZ[0], NZ[1], YT % (NZ[2], 300), REF, "Plafond du poste vu de l'avant, masques, montants, pare-soleil relevés.", 3),

 ("13a_plancher_sangle_secours_train.png", "RECADRE_P013", "plancher", "avion du guide Daher 2025", "post-MOD 0800", GUIDE, REF, "Moquette à lés cousus, sangle LDG GEAR EMERGENCY ACCESS PULL, trappe sous le sélecteur (recadrage).", 3),

 ("14a_paresoleil_montant_central.png", "vid/rSfy_93s_paresoleil_montant.png", "vitrages et montants", *JB[:2], YT % ("rSfyakosm7A", 93), REF, "Rail et feuille du pare-soleil, champignon rouge, capot noir du montant central.", 4),
 ("14b_paresoleil_droit.png", "vid/V0XP_2178s.png", "vitrages et montants", V0[0], V0[1], YT % (V0[2], 2178), REF, "Pare-soleil droit : platine ronde, bras articulé, feuille fumée, gouttes sur la glace.", 4),
 ("14c_parebrise_gauche.png", "vid/V0XP_2335s.png", "vitrages et montants", V0[0], V0[1], YT % (V0[2], 2335), REF, "Pare-brise gauche vu du siège, montant beige, casquette.", 3),

 ("15a_cabine_vers_avant.jpg", "img/commons/EB237653.jpg", "cabine derrière", HF[0], HF[1], COM % "EB237653", LIC_CC, "Cabine et plafond vus vers l'avant, masques, planche au fond.", 5),
 ("15b_cabine_noire_ruban_rouge.jpg", "img/cartes/013158daher_-_tbm_960_interieur__alexandre_magnan-130.jpg", "cabine derrière", "avion de présentation Daher (2022)", "TBM 960", "https://www.tbm.aero/medias_front/actualite/013158daher_-_tbm_960_interieur__alexandre_magnan-130.jpg", REF, "Cabine vue du poste : sièges noirs, ruban rouge, hublots.", 5),

 ("16a_mfd_croisiere_FL270.png", "vid/rSfy_110s_mfd_fl270_net.png", "écrans", *JB[:2], YT % ("rSfyakosm7A", 110), REF, "MFD en croisière FL270 : bandeau moteur complet et lisible.", 5),
 ("16b_pfd_droit_croisiere_FL270.png", "vid/rSfy_3s_pfd_droit_fl270.png", "écrans", *JB[:2], YT % ("rSfyakosm7A", 3), REF, "PFD droit partagé en croisière FL270, cadre du GDU, DISPLAY BACKUP.", 5),
 ("16c_mfd_capture_moteur_coupe.jpg", "img/sand/7281108791.jpg", "écrans", "TBM 960 de 2025 à vendre", "post-MOD 0800 [E]", "https://www.aircraft.com/aircraft/207121591/2025-daher-tbm-960 (image 7281108791)", REF, "Capture directe du MFD, moteur coupé : tracé exact des jauges, page Fuel and Powerplant, liste CAS.", 5),
 ("16d_pfd_mise_sous_tension.png", "vid/V0XP_2658s.png", "écrans", V0[0], V0[1], YT % (V0[2], 2658), REF, "PFD juste après la mise sous tension : bandeau moteur sur le PFD, alignement AHRS, liste CAS.", 4),
 ("16e_mfd_demarrage_NG49.png", "vid/WNnn_106s_moteur.png", "écrans", *JB[:2], YT % ("WNnnKuvnjEw", 106), REF, "Bandeau moteur pendant un vrai démarrage : NG 48,8 %, ITT 636 °C, hélice 225 tr/min, chrono 00:29.", 4),
 ("16f_planche_moteur_demarre.png", "vid/WNnn_111s_planche_allumee.png", "écrans", *JB[:2], YT % ("WNnnKuvnjEw", 111), REF, "Planche juste après le démarrage : MASTER rouge et ambre allumés, trois verts, LVL cyan.", 4),
]

if __name__ == "__main__":
    assert len(L) <= 60 and len({x[0] for x in L}) == len(L), len(L)
    os.makedirs(D + "/images", exist_ok=True)
    out = []
    for n, s, z, av, no, ad, li, mo, q in L:
        dst = D + "/images/" + n
        if s == "RECADRE_P013":
            im = Image.open(B + "essential/img/p013_x336_1523x1105.png").convert("RGB").crop((520, 760, 1000, 1105)); im.save(dst)
        else:
            shutil.copyfile(B + s, dst)
        w, h = Image.open(dst).size
        out.append(dict(zone=z, fichier=dst, taille_px="%d x %d" % (w, h), avion=av, norme=no, adresse=ad, licence=li, montre=mo, qualite_sur_5=q))
    json.dump(dict(domaine="photos", date="2026-12-23", nombre=len(out), images=out), open(F + "/faits_photos.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    z = {}
    for o in out: z[o["zone"]] = z.get(o["zone"], 0) + 1
    print(len(out), z)
