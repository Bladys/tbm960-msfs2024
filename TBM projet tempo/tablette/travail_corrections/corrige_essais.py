# -*- coding: utf-8 -*-
"""Banc et essais existants mis aux regles corrigees. A passer une seule fois. usage : corrige_essais.py <dossier ecran2>"""
import os, sys
D = os.path.join(sys.argv[1], "essai")
def rempl(nom, L):
    p = os.path.join(D, nom); s = open(p, encoding="utf-8", newline="").read(); n = "\r\n" if "\r\n" in s else "\n"
    if all(b.replace("\n", n) in s for a, b in L): print("deja fait", nom); return
    for a, b in L:
        a, b = a.replace("\n", n), b.replace("\n", n); assert s.count(a) == 1, "%s : %d fois : %s" % (nom, s.count(a), a[:120]); s = s.replace(a, b)
    open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p); print("corrige", nom, len(L))

rempl("faux_msfs.js", [
 ("		/* le jeu borne les reservoirs a leur contenance ; FAUX.sourd : noms dont il ignore l'ecriture */\n", "		/* le jeu borne les reservoirs a leur contenance et compte l'inutilisable a l'ecriture seulement : 84,05 gal ecrits, 79,55 relus (mesure en jeu le 24/12/2026) ; FAUX.sourd : noms dont il ignore l'ecriture */\n"),
 ("Math.min(150.5, Math.max(0, valeur)) : valeur;", "Math.max(0, Math.min(150.5, valeur) - 4.5) : valeur;"),
])
rempl("faux_reseau.js", [
 ("   FAUX.reseau : bon, kg, lourd, autre, vieux, court, long, passagers, inconnu, aucun, abime, coupe, muet.", "   FAUX.reseau : bon, kg, lourd, autre, vieux, court, long, passagers, inconnu, aucun, abime, coupe, muet, limite (decollage entre 7394 et 7615 lb), vide (ni carburant ni masses). FAUX.modifier(plan) : retouche d'un essai."),
 ("	const t = JSON.stringify(q);\n	FAUX.reponseBonne", "	if (r === \"limite\") { Object.assign(q.weights, { est_tow: \"7500\", est_ramp: \"7550\" }); }\n	if (r === \"vide\") { q.fuel = {}; [\"pax_weight\", \"cargo\", \"freight_added\", \"bag_count\", \"payload\", \"est_zfw\", \"est_tow\", \"est_ldw\", \"est_ramp\"].forEach(k => { delete q.weights[k]; }); }\n	if (FAUX.modifier) { FAUX.modifier(q); }\n	const t = JSON.stringify(q);\n	FAUX.reponseBonne"),
 ("FAUX.memoireTard = 1500; FAUX.jeuMuet = false;", "FAUX.memoireTard = 1500; FAUX.jeuMuet = false; FAUX.modifier = null;"),
])
rempl("banc.js", [("CONTROLE.appuyer(e); BANC.avancer(400); });", "CONTROLE.appuyer(e); BANC.avancer(700); });")])
rempl("etats.js", [
 # la tablette ignore un appui 350 ms apres une page neuve, 600 ms apres une question ou un panneau
 ("CONTROLE.appuyer(e); await BANC.attendre(300); } },", "CONTROLE.appuyer(e); await BANC.attendre(700); } },"),
 ("FAUX.reseau = \"bon\"; FAUX.sourd = null; FAUX.jeuMuet = false;\n", "FAUX.reseau = \"bon\"; FAUX.sourd = null; FAUX.jeuMuet = false; FAUX.modifier = null;\n"),
 ("[\"bon\", \"kg\", \"lourd\", \"autre\", \"vieux\", \"court\", \"long\"].forEach(", "[\"bon\", \"kg\", \"lourd\", \"autre\", \"vieux\", \"court\", \"long\", \"limite\", \"vide\"].forEach("),
 ("	L[\"vol-meteo\"] =", "	L[\"vol-route-suite\"] = { page: 2, reseau: \"long\", faire: plan(E => E.appuyer(\"vol-route-suite\", \"vol-route-suite\")) };\n	L[\"vol-meteo\"] ="),
 ("[\"lourd\", \"autre\", \"long\", \"passagers\"].forEach(", "[\"lourd\", \"autre\", \"long\", \"passagers\", \"vide\", \"limite\"].forEach("),
 ("	L[\"charge-verifie\"] =", """	L["charge-question"] = { page: 2, cas: "panne", faire: plan(E => E.appuyer("vol-tout", "charge-confirmer")) };
	L["charge-en-vol"] = { page: 4, faire: async E => { await E.appuyer("masse-repartir"); AVION.s("SIM ON GROUND", 0); await BANC.attendre(800); } };
	L["charge-ecart"] = { page: 4, faire: async E => { AVION.poserSim({ "FUELSYSTEM TANK QUANTITY:1": 100, "FUELSYSTEM TANK QUANTITY:2": 60, "PAYLOAD STATION WEIGHT:3": 60 }); await BANC.attendre(1500); await E.appuyer("masse-repartir", "charge-mode-1"); } };
	L["charge-verifie"] ="""),
 ("	L[\"charge-main\"] =", """	/* page Weight : lourd et mal centre a la fois, puis lourd seulement, puis reservoirs vides */
	const poids = (nom, w, g) => { L["masse-" + nom] = { page: 4, faire: async () => { w.forEach((x, i) => AVION.s("PAYLOAD STATION WEIGHT:" + (i + 1), x)); AVION.poserSim({ "FUELSYSTEM TANK QUANTITY:1": g, "FUELSYSTEM TANK QUANTITY:2": g }); await BANC.attendre(1500); } }; };
	poids("deux-limites", [300, 300, 300, 300, 300, 300, 220, 110], 146); poids("trois-limites", [120, 0, 300, 300, 300, 300, 220, 110], 146); poids("avant", [300, 300, 0, 0, 0, 0, 0, 0], 146); poids("vide", [187, 0, 0, 0, 0, 0, 0, 0], 0);
	/* moteur arrete apres un demarrage : les temps du dernier restent, en gris */
	L["moteur-dernier"] = { page: 3, cas: "demarrage", faire: async () => { await BANC.attendre(45000); AVION.cas = "parking"; AVION.poser({ NG_PCT: 0, NP_TR: 0, HORS_DRAPEAU: 0, DEM_T: 0, DEM_NB: 0 }); AVION.poserSim({ "GENERAL ENG COMBUSTION:1": 0, "PROP RPM:1": 0, "ENG FUEL FLOW GPH:1": 0 }); await BANC.attendre(1500); } };
	L["charge-main"] ="""),
 ("	perf(\"muet\",", """	perf("froid", async E => { await E.appuyer("perfs-temp"); await E.taper("45-"); await E.appuyer("clavier-ok"); });
	perf("rampe", async () => { AVION.poserSim({ "FUELSYSTEM TANK QUANTITY:1": 146, "FUELSYSTEM TANK QUANTITY:2": 146 }); [187, 187, 0, 0, 187, 187, 110, 32].forEach((w, i) => AVION.s("PAYLOAD STATION WEIGHT:" + (i + 1), w)); await BANC.attendre(1500); });
	perf("arriere", async E => { await E.appuyer("perfs-vent", "clavier-autre"); await E.taper("25-"); await E.appuyer("clavier-ok", "perfs-travers"); await E.taper("24"); await E.appuyer("clavier-ok"); });
	L["perf-plan-vieux"] = { page: 2, reseau: "vieux", faire: plan(async E => { AVION.s("PAYLOAD STATION WEIGHT:3", 300); await E.appuyer("vol-decollage"); await BANC.attendre(3500); }) };
	perf("muet","""),
 ("[\"bon\", \"autre\", \"inconnu\", \"aucun\", \"coupe\", \"long\"].forEach(r => tiers(", "[\"bon\", \"autre\", \"inconnu\", \"aucun\", \"abime\", \"coupe\", \"long\"].forEach(r => tiers("),
 ("	tiers(\"supprimer\",", "	tiers(\"verifie-muet\", async E => { await E.appuyer(\"reglages-id-verifier\"); await BANC.attendre(26000); }, { reseau: \"muet\" });\n	tiers(\"supprimer\","),
])
s0 = "				Date.now = (d => () => d)(Date.now() + 1000);\n				this.appuyer(e, sorte);\n				const v"
rempl("controle.js", [
 (s0, "				/* une seconde entre deux appuis : la tablette ignore ceux qui tombent sur un ecran qui vient de changer */\n				const plusTard = () => { HORLOGE.decal += 1000; };\n				plusTard();\n				this.appuyer(e, sorte);\n				const v"),
 ("if (c.ouvert) { q = \"clavier ; \"; this.appuyer(", "if (c.ouvert) { q = \"clavier ; \"; plusTard(); this.appuyer("),
 ("q += \"ECRIT AVANT L'ACCORD ; \"; }\n					this.appuyer(", "q += \"ECRIT AVANT L'ACCORD ; \"; }\n					plusTard();\n					this.appuyer("),
 ("					Date.now = (d => () => d)(Date.now() + 1000);\n					this.appuyer(e, sorte); this.appuyer(v.", "					plusTard(); this.appuyer(e, sorte); plusTard(); this.appuyer(v."),
 ("		Date.now = this.horloge;\n		return r;\n	},\n	horloge: Date.now,\n", "		return r;\n	},\n"),
 ("[1, 2, 3].forEach(i => { o[\"vol-onglet-\" + i] = \"\"; });", "[1, 2, 3].forEach(i => { o[\"vol-onglet-\" + i] = \"refus\"; });"),
 ("[12, 13, 99].forEach(i => { o[\"entretien-\" + i] = \"question ; \" + si(permis, n(\"ENTRETIEN_ORDRE\", i)); });", "[12, 13, 99].forEach(i => { o[\"entretien-\" + i] = si(permis, \"question ; \" + n(\"ENTRETIEN_ORDRE\", i)); });      /* le refus vient avant la question */"),
 ("|No SimBrief ID|Choose an airport/i", "|No SimBrief ID|Choose an airport|Airport loading/i"),
 ("[\"12\", \"13\", \"99\"].forEach(n => { this.appuyer(", "[\"12\", \"13\", \"99\"].forEach(n => { HORLOGE.decal += 1000; this.appuyer("),
 ("T.repondre(false); Date.now = (d => () => d)(Date.now() + 1000); });\n		Date.now = this.horloge;\n", "T.repondre(false); });\n"),
])
rempl("verifie_vol.js", [
 ("Array.from(A.gallons), [76, 73]);", "Array.from(A.gallons), [80.5, 77.5]);      /* a ecrire : les 4,5 gal inutilisables en plus de ce qui est relu */\n	"),
 ("K.depuisPlan(p, V2, 2); pres(\"pilote de 40 lb : pas credible, 170 lb\", K.v.pilote, 170, 0);", "K.depuisPlan(p, V2, 2); pres(\"pilote de 40 lb : garde, comme tout ce qui est a bord\", K.v.pilote, 40, 0);"),
 ("[187, 187, 2, 187, 110, 140, null]);", "[187, 187, 2, 187, 110, 149, null]);"),
 ("egal(\"moins de 90 lb sur un siege : pas un passager\", [K.v.passagers, K.v.massePassager], [0, 175]);", "egal(\"moins de 90 lb sur un siege : compte quand meme, meme total\", [K.v.passagers, K.v.massePassager], [2, 26]);"),
 ("	const V = avion({ s1: 187, s3: 175, gauche: 80, droite: 79.6 }), post = [187, 0, 175, 0, 0, 0, 0, 0];\n	egal(\"tout pris\", Array.from(O.ecartsCharge(V, post, [80, 80])), []);", "	/* ecrit 84,5 : 80 gallons relus */\n	const V = avion({ s1: 187, s3: 175, gauche: 80, droite: 79.6 }), post = [187, 0, 175, 0, 0, 0, 0, 0], E = [84.5, 84.5];\n	egal(\"tout pris\", Array.from(O.ecartsCharge(V, post, E)), []);"),
 ("O.ecartsCharge(avion({ gauche: 76, droite: 80 }), post, [80, 80])), [\"Mid left 0 lb,", "O.ecartsCharge(avion({ gauche: 76, droite: 80 }), post, E)), [\"Mid left 0 lb,"),
 ("O.ecartsCharge(avion({ gauche: 80, droite: 80 }), null, [80, 80])), []);", "O.ecartsCharge(avion({ gauche: 80, droite: 80 }), null, E)), []);"),
 ("O.ecartsCharge(avion({ gauche: 76, droite: 80 }), post, [80, 80])), [\"Mid left 0 kg,", "O.ecartsCharge(avion({ gauche: 76, droite: 80 }), post, E)), [\"Mid left 0 kg,"),
 ("egal(\"travers au-dela de 20 kt : refuse\", r.R.etat, \"non\");", "egal(\"travers au-dela de 20 kt, valeur demontree : une reserve, pas un refus\", [r.R.etat, r.R.graves], [\"juste\", 0]);"),
])
rempl("verifie_pistes.js", [
 ("	atterrissage: PERFS.atterrissage.map(", "	remise: PERFS.remise.map(g => ({ lb: g.lb, ias: g.ias, alt: g.alt, isa: g.isa, vz: g.vz })).sort(parMasse),\n	atterrissage: PERFS.atterrissage.map("),
 # J6 : 2 s de branchement [2050 ms ici], puis 8 s de silence
 ("egal(x[0] + \", jeu muet\", [s.n, s.t, s.r], [1, 8000,", "egal(x[0] + \", jeu muet : 8 s de silence apres les 2 s du branchement\", [s.n, s.t, s.r], [1, 10050,"),
 ("	/* reponse qui arrive apres les 8 s : l'erreur est deja partie, la page n'est pas rappelee */\n", "	/* le branchement ne prend rien sur les 8 s laissees au jeu : une reponse en 6,5 s est bonne des la premiere demande */\n	for (const x of [[\"charger\", [\"KJFK\"]], [\"metar\", [\"KJFK\"]]]) {\n		j = new Jeu({ retard: 6500, metars: { KJFK: { icao: \"KJFK\", metarString: METARS[0][0] } } });\n		s = await j.demander(x[0], ...x[1]);\n		egal(x[0] + \", premiere demande, reponse en 6,5 s\", [s.n, s.r.erreur, s.t > 8000 && s.t < 10050], [1, \"\", true]);\n	}\n	/* reponse qui arrive apres les 8 s : l'erreur est deja partie, la page n'est pas rappelee */\n"),
 ("		j = new Jeu({ retard: 6500, metars: { KJFK: { icao: \"KJFK\", metarString: METARS[0][0] } } });\n		s = await j.demander(x[0], ...x[1]);\n		egal(x[0] + \", reponse en retard\", [s.n, s.t, s.r], [1, 8000,", "		j = new Jeu({ retard: 8500, metars: { KJFK: { icao: \"KJFK\", metarString: METARS[0][0] } } });\n		s = await j.demander(x[0], ...x[1]);\n		egal(x[0] + \", reponse en retard\", [s.n, s.t, s.r], [1, 10050,"),
 ("	j = new Jeu({ retard: 6500 });\n	await j.demander", "	j = new Jeu({ retard: 8500 });\n	await j.demander"),
 ("\"Aircraft position not available\"", "\"Airplane position not available\""),
 ("egal(\"recherche perdue\", [s.n, s.t, s.r.erreur], [1, 8000, MUET]);", "egal(\"recherche perdue\", [s.n, s.t, s.r.erreur], [1, 10050, MUET]);"),
 ("egal(q + \", rien du decollage\", [r.vr, r.v50, r.couple, r.vz], [null, null, null, null]);", "egal(q + \", rien du decollage\", [r.vr, r.v50, r.couple], [null, null, null]);"),
 ("	MONTEES.forEach(x =>", "	/* tableau 5.10.10, page 498 : remise des gaz, train sorti, volets LDG ; lu a la main */\n	[[6594, 0, 0, 1565, 90], [6594, 8000, 30, 1345, 90], [6594, 4000, -20, 1545, 90], [7110, 0, 0, null, 93], [6994, 0, 0, 1420, 93]].forEach(x => { const r = calc(\"atterrissage\", x[0], x[1], x[2]); if (x[3] !== null) { val(\"p.498 remise des gaz \" + x.slice(0, 3).join(\" \"), r.vz, x[3]); } val(\"p.498 vitesse \" + x[0], r.iasRemise, x[4], 0); });\n	MONTEES.forEach(x =>"),
 ("e(5000, { travers: 20.3 }).limites], [\"non\", [", "e(5000, { travers: 20.3 }).limites], [\"juste\", ["),
 ("e(null, { travers: 25 }).etat], [\"\", 1820, null, \"\", \"non\"]);", "e(null, { travers: 25 }).etat], [\"\", 1820, null, \"\", \"\"]);"),
 ("\"Colder than ISA -35: figures for ISA -35\"]]);", "\"Colder than ISA -35: figures for ISA -35\", \"Climb: figures for 5,794 lb, ISA -20\"]]);"),
 ("[\"Below 2,500 kg: figures for 2,500 kg\"]]);", "[\"Below 2,500 kg: figures for 2,500 kg\", \"Climb: figures for 2,628 kg\"]]);"),
 ("[rk.etat, rk.limites], [\"non\", [\"Crosswind 27 kt,", "[rk.etat, rk.limites], [\"juste\", [\"Crosswind 27 kt,"),
])
