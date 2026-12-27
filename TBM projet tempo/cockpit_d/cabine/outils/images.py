# Copie les images de reference dans images/ (30 au plus) et ecrit le tableau de sources.md
import os, glob
from PIL import Image
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; B = T + "cockpit/recherche/photos/brouillon/"; R = T + "cockpit_d/cabine/"; O = R + "images/"; os.makedirs(O, exist_ok=True)
C = "https://commons.wikimedia.org/wiki/File:EBACE_2023,_Le_Grand-Saconnex_(EB%s).jpg"; AX = "https://9d34f34766b82f91ce87-fa905c8c11750b1ef1f5c9ae1c86dbf6.ssl.cf2.rackcdn.com/9047/%s.jpg"; TB = "https://www.tbm.aero/medias_front/pages/tbm960/%s"
GD = "https://www.tbm.aero/medias_front/pages/0920442024_tbm_960_interior_guide.pdf"; YT = "https://www.youtube.com/watch?v=V0XP2xJzegQ&t=%ds"
MB, DH, AV = "Matti Blume, 23/05/2023, CC BY-SA 4.0", "Daher", "vendeur, annonce aircraftexchange.com n° 9047"
g = lambda s: glob.glob(B + s)[0]
G = lambda s: glob.glob(R + "travail/web/" + s)[0]
L = [
 ("01_fhahf_vers_avant", B + "img/commons/EB237653.jpg", C % "237653", MB, "Cabine de F-HAHF vers l'avant : plafond, bouches, plafonniers, dossiers [calée]"),
 ("02_fhahf_paroi_droite", B + "img/commons/EB237652.jpg", C % "237652", MB, "Paroi droite, issue, siège intermédiaire, écran, table rangée [calée]"),
 ("03_fhahf_dossier_ruban", B + "img/commons/EB237654.jpg", C % "237654", MB, "Dossier intermédiaire de face : empiècement perforé, ruban, bretelle [calée]"),
 ("04_n960mr_vers_avant", g("img/axch/OHaWm*"), AX % "OHaWm2wKq2t6FGzvJ2m9wLKSF2zlqwcgy3JZwOQMz59SI", AV, "Cabine entière vers l'avant, porte à gauche [calée]"),
 ("05_n960mr_vers_arriere", g("img/axch/TMyXP*"), AX % "TMyXPZ8ZarQHJO4LDy3NdWqdqBNcEZdkt9RNCCblv7Kvs", AV, "Cabine entière vers l'arrière, rubans allumés [calée]"),
 ("06_n960mr_table_oblique", g("img/axch/i4SnK*"), AX % "i4SnKFLRzFjh61ZFRkjofRwQKHmEk39zlsSq0idoB7Lrz", AV, "Table ouverte, sièges face à face [calée]"),
 ("07_n960mr_table_face", g("img/axch/nMLLs*"), AX % "nMLLsGOHSibWbbz6zqS6CZHvyv6aKy1TeNbFaUnmalRqn", AV, "Paroi droite de face, table, trois hublots [calée]"),
 ("08_n960mr_hublot_gauche", g("img/axch/OirPT*"), AX % "OirPTXVTEV09TemnxRRdx3mH5NI3litNjxEmmKuUeLrM7", AV, "Hublot gauche, bouton CLOSE DOOR"),
 ("09_n960mr_ecran_ambiance", g("img/axch/QAD13*"), AX % "QAD13GyIGBaZnGJ2LJKlQJSGLUiXIwnevdyR9kXbHnCgR", AV, "Écran de confort, page AMBIENT LIGHTING"),
 ("10_daher_dossiers_ruban_rouge", B + "img/cartes/013158daher_-_tbm_960_interieur__alexandre_magnan-130.jpg", "https://www.tbm.aero/medias_front/actualite/013158daher_-_tbm_960_interieur__alexandre_magnan-130.jpg", DH + ", photo Alexandre Magnan", "Sièges noirs à ruban rouge vus du poste"),
 ("11_daher_sieges_arriere_filet", g("img/tbmaero/024905*"), "https://www.tbm.aero/media/cache/scale1/medias_front/pages/024905daher_-_tbm_960_interieur__alexandre_magnan-258.webp", DH + ", photo Alexandre Magnan", "Sièges arrière, accoudoir central, filet, rubans"),
 ("12_daher_ruban_surpiqures", g("img/tbmaero/055719*"), "https://www.tbm.aero/media/cache/scale1/medias_front/pages/055719daher_-_tbm_960_interieur__alexandre_magnan-214.webp", DH + ", photo Alexandre Magnan", "Ruban et surpiqûres de très près"),
 ("13_daher_empiecement_perfore", B + "img/tbmaero/ergonomic-seating.jpg", TB % "ergonomic-seating.jpg", DH, "Perforation du cuir et ruban"),
 ("14_daher_table_koto", B + "img/tbmaero/a-range-amenities.jpg", TB % "a-range-amenities.jpg", DH, "Table ouverte en bois clair, pli, anneau porte-gobelet"),
 ("15_daher_ecran_confort", B + "img/tbmaero/flying-warm.jpg", TB % "flying-warm.jpg", DH, "Écran de confort, page CABIN COMFORT"),
 ("16_daher_commande_teinte", B + "img/tbmaero/dimmable-windows.jpg", TB % "dimmable-windows.jpg", DH, "Patte de commande de teinte"),
 ("17_daher_bouche_liseuse", B + "img/tbmaero/enlightened-traveler.jpg", TB % "enlightened-traveler.jpg", DH, "Bouche d'air avec lampe en anneau"),
 ("18_daher_cabine_jour", B + "img/tbmaero/cabine-jour.png", TB % "cabine-jour.png", DH, "Cabine de jour, hublots clairs"),
 ("19_daher_cabine_nuit", B + "img/tbmaero/cabine-nuit.png", TB % "cabine-nuit.png", DH, "Même vue de nuit, rubans allumés"),
 ("20_aopa_siege_arriere_porte", g("img/aopa/2206t_tbm_04*"), "https://www.aopa.org/-/media/Images/AOPA-Main/News-and-Media/Publications/Pilot-Magazine/2022/2206/2206p_turbine/2206t_tbm_04.jpg", "AOPA Pilot, juin 2022, photo Mike Fizer", "Siège arrière gauche vu de la porte"),
 ("21_guide_london", G("images_guide/g_p11_x76.png"), GD, DH + ", guide 2022, page 11", "Harmonie LONDON : parois de l'avion de référence, table ouverte, escalier replié [calée]"),
 ("22_guide_atacama", G("images_guide/g_p17_x129.png"), GD, DH + ", guide 2022, page 17", "Harmonie ATACAMA : sièges LIGHT SAND"),
 ("23_guide_oslo", G("images_guide/g_p21_x167.png"), GD, DH + ", guide 2022, page 21", "Harmonie OSLO : sièges BEIGE GRAY, moquette LIGHT BROWN"),
 ("24_guide_nuancier_cuirs_moquettes", G("ras_guide_p27.png"), GD, DH + ", guide 2022, page 27", "Cuirs et moquettes sur fond blanc"),
 ("25_guide_nuancier_bois_metaux", G("ras_guide_p26.png"), GD, DH + ", guide 2022, page 26", "Bois, carbone, métaux sur fond blanc"),
 ("26_guide_bandes_couleurs", G("ras_guide_p29.png"), GD, DH + ", guide 2022, page 29", "Toutes les teintes, sangles comprises"),
 ("27_guide_meubles", G("ras_guide_p36.png"), GD, DH + ", guide 2022, page 36", "Meubles bas et grand meuble"),
 ("28_reference_vers_avant", g("vid/V0XP_1604s*"), YT % 1604, "vidéo YouTube, avion de référence", "Paroi gauche et sièges avant (deux morceaux de l'image) : jonc carbone, hublots bleus, housses"),
 ("29_reference_porte_ouverte", g("vid/V0XP_1485s*"), YT % 1485, "vidéo YouTube, avion de référence", "Porte pilote et montant de cabine en plein jour (image recadrée) : mesure des couleurs"),
 ("30_guide_porte_casque", G("images_guide/g_p5_x25.png"), GD, DH + ", guide 2022, page 5", "Casque pendu au disque du plafond, ruban lumineux, anneau et sangle du filet"),
]
assert len(L) <= 30
for f in glob.glob(O + "*"): os.remove(f)
rows = []
for n, src, url, aut, desc in L:
    im = Image.open(src); im = im.convert("RGBA").convert("RGB") if im.mode in ("P", "RGBA") else im.convert("RGB")
    if n[:2] == "28": a, b = im.crop((0, 0, 345, 644)), im.crop((600, 0, 1146, 644)); im = Image.new("RGB", (901, 644), "white"); im.paste(a, (0, 0)); im.paste(b, (355, 0))   # sans les visages
    if n[:2] == "29": im = im.crop((250, 0, 1146, 644))
    if max(im.size) > 2400: k = 2400 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.save(O + n + ".jpg", quality=88, optimize=True); rows.append(f"| `{n}.jpg` | {desc} | {aut} | {url} |")
print(len(rows), "images,", round(sum(os.path.getsize(f) for f in glob.glob(O + "*")) / 1e6, 1), "Mo")
open(R + "travail/md_sources_images.txt", "w", encoding="utf-8", newline="\n").write("\n".join(rows) + "\n")
