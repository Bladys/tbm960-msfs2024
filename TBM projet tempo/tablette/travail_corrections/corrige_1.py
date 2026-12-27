# -*- coding: utf-8 -*-
"""Corrections des constats des trois relecteurs, premiere partie : calculs et regles (1_base, 2_calculs, 2b, 2c, 2d).
A passer une seule fois, apres corrige_jeu.py. Chaque passage doit exister une fois et une seule. usage : corrige_1.py <dossier qui contient source/>"""
import os, sys
D = os.path.join(sys.argv[1], "source")
def rempl(nom, L):
    p = os.path.join(D, nom); s = open(p, encoding="utf-8", newline="").read(); assert "\r" not in s, nom
    for a, b in L:
        assert s.count(a) == 1, "%s : %d fois : %s" % (nom, s.count(a), a[:110]); s = s.replace(a, b)
    open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p); print("corrige", nom, len(L))

# ------------------------------------------------------------------ 1_base.js
rempl("1_base.js", [
 # C3 P3 : seuil du message FUEL LOW, a un seul endroit
 ("	const ECART_MAX = 15;             /* ecart maximal entre les reservoirs, gallons [O] */\n",
  "	const ECART_MAX = 15;             /* ecart maximal entre les reservoirs, gallons [O] */\n	const CARBURANT_BAS = 9;          /* FUEL LOW : 9 gallons utilisables ou moins dans un reservoir [O tableau 7.8.1] */\n"),
 # C11 P27 : 3 h 05 donnait 3h04 ; une seule marque pour ce qui manque
 ("	/* heures en \"3h05\" */\n	function heures(h) {\n		if (h < 0) { return \"- -\"; }\n		const m = Math.floor(Math.min(h, 99) * 60);",
  "	/* heures en \"3h05\", jamais arrondies vers le haut ; 1e-6 : 11 100 s divisees par 3 600 font un peu moins de 185 min */\n	function heures(h) {\n		if (h < 0) { return \"-\"; }\n		const m = Math.floor(Math.min(h, 99) * 60 + 1e-6);"),
 # C10 : depassements toujours arrondis vers le haut. C12 : une masse tapee en kilos entiers
 ("	function volume(g) { return milliers(nVolume(g)) + \" \" + uniteVolume(); }\n",
  "	/* masse en trop : arrondie vers le haut, jamais \"0 lb\" */\n	const masseHaut = lb => milliers(Math.ceil(nMasse(lb) - 1e-6)) + \" \" + uniteMasse();\n	/* les limites sont en livres : en kilos entiers, la valeur affichee peut depasser la limite d'un demi-kilo sans que rien ne soit en trop */\n	const toleranceMasse = () => kg() ? 0.5 / KILO : 1e-6;\n	function volume(g) { return milliers(nVolume(g)) + \" \" + uniteVolume(); }\n"),
 # J2 J3 P1 : appuis
 ("""	/* un appui complet declenche l'action une seule fois, que le jeu envoie "click" ou seulement "mousedown" puis "mouseup" */
	function toucher(e, action) {
		let arme = false, fait = -1e9;
		const lache = () => { arme = false; e.removeAttribute("appui"); };
		const agir = () => { const t = Date.now(); lache(); if (Math.abs(t - fait) > 250) { fait = t; action(); } };
		e.addEventListener("mousedown", () => { arme = true; e.setAttribute("appui", "oui"); });
		e.addEventListener("mouseup", () => { if (arme) { agir(); } });
		e.addEventListener("mouseleave", lache);
		e.addEventListener("click", agir);
	}
""", """	/* temps en ms depuis l'ouverture de la page : l'horloge de l'ordinateur, elle, peut etre remise a l'heure */
	const montre = () => window.performance && performance.now ? performance.now() : Date.now();
	/* l'ecran vient de changer sous le doigt : le second appui d'un double appui visait l'ecran d'avant, il est ignore.
	 * [E] 350 ms pour une page, une liste ou un clavier qui s'ouvre ; 600 ms quand un panneau, une question ou un clavier se ferme ou demande un accord : un double appui de Windows va jusqu'a 500 ms */
	const CHANGE = 350, CHANGE_LONG = 600;
	let sourd = -1e9;
	const ecranChange = duree => { sourd = Math.max(sourd, montre() + (duree || CHANGE)); };

	/* un appui complet declenche l'action une seule fois, que le jeu envoie "click" ou seulement "mousedown" puis "mouseup".
	 * Un second appui en moins de 250 ms sur le meme bouton est ignore, sauf sur les boutons que l'on tape vite, chiffres, lettres, + et - : vite */
	function toucher(e, action, vite) {
		let arme = false, traite = false, fin = -1e9;
		const lache = () => { arme = false; e.removeAttribute("appui"); };
		const agir = () => { lache(); if (!vite && montre() - fin < 250) { return; } try { action(); } finally { fin = montre(); } };
		/* traite : le "click" qui suit fait partie du meme appui */
		e.addEventListener("mousedown", () => { traite = montre() < sourd; arme = !traite; if (arme) { e.setAttribute("appui", "oui"); } });
		e.addEventListener("mouseup", () => { if (arme) { traite = true; agir(); } });
		e.addEventListener("mouseleave", lache);
		e.addEventListener("click", () => { if (traite) { traite = false; return; } if (montre() >= sourd) { agir(); } });
	}
"""),
 ("			toucher(e, action);\n		}\n		mettre(texte, etat) {", "			toucher(e, action, /^([0-9A-Z.+-]|Del)$/.test(texte));\n		}\n		mettre(texte, etat) {"),
 # l'alarme LOADING LIMIT est sur toutes les pages : ce qu'elle regarde aussi
 ("\"parc\", \"gauche\", \"droite\", \"uHuile\", \"capotG\", \"capotD\"];", "\"parc\", \"gauche\", \"droite\", \"uHuile\", \"capotG\", \"capotD\",\n		\"masse\", \"s1\", \"s2\", \"s3\", \"s4\", \"s5\", \"s6\", \"s7\", \"s8\"];"),
])

# ------------------------------------------------------------------ 2_calculs.js
rempl("2_calculs.js", [
 # C10 P12 : une limite par grandeur, et le centrage sans carburant toujours dit
 ("""	/* liste des limites depassees ; vide = tout est bon. ausol : la masse au parking admise est celle du roulage */
	function limites(C, ausol) {
		const r = [], maxi = ausol ? MASSES.roulage : MASSES.decollage;
		if (C.total > maxi) { r.push("Overweight by " + masse(C.total - maxi)); }
		if (C.sans > MASSES.sansCarburant) { r.push("Over max zero fuel weight by " + masse(C.sans - MASSES.sansCarburant)); }
		/* au roulage la limite avant est la meme, decalee du carburant de roulage : 7430 a 7650 lb au lieu de 7394 a 7615 lb */
		const w = ausol && C.total > 7394 ? C.total - 35 : C.total;
		if (C.cg < interpoler(CENTRAGE_AVANT, w)) { r.push(C.total > 7394 ? "Too heavy for this C.G." : "C.G. too far forward"); }
		if (C.cg > interpoler(CENTRAGE_ARRIERE, w)) { r.push("C.G. too far aft"); }
		if (r.length === 0) {
			if (C.cgSans < interpoler(CENTRAGE_AVANT, C.sans)) { r.push("Zero fuel C.G. too far forward"); }
			if (C.cgSans > interpoler(CENTRAGE_ARRIERE, C.sans)) { r.push("Zero fuel C.G. too far aft"); }
		}
		return r;
	}
""", """	const TOLERANCE_LIMITE = 0.05;      /* lb [E] : bruit du calcul du simulateur, sous ce que l'ecran montre */
	/* chaque limite a part : { total, sans : livres en trop, 0 si rien ; cg, cgSans : la phrase, "" si le centrage est bon }. ausol : la masse au parking admise est celle du roulage */
	function ecartsLimites(C, ausol) {
		const trop = (x, maxi) => x > maxi + TOLERANCE_LIMITE ? x - maxi : 0;
		/* au roulage la limite avant est la meme, decalee du carburant de roulage : 7430 a 7650 lb au lieu de 7394 a 7615 lb */
		const w = ausol && C.total > 7394 ? C.total - 35 : C.total;
		return {
			total: trop(C.total, ausol ? MASSES.roulage : MASSES.decollage), sans: trop(C.sans, MASSES.sansCarburant),
			cg: C.cg < interpoler(CENTRAGE_AVANT, w) ? (C.total > 7394 ? "Too heavy for this C.G." : "C.G. too far forward") : C.cg > interpoler(CENTRAGE_ARRIERE, w) ? "C.G. too far aft" : "",
			cgSans: C.cgSans < interpoler(CENTRAGE_AVANT, C.sans) ? "Zero fuel C.G. too far forward" : C.cgSans > interpoler(CENTRAGE_ARRIERE, C.sans) ? "Zero fuel C.G. too far aft" : ""
		};
	}
	/* liste des limites depassees ; vide = tout est bon */
	function limites(C, ausol) {
		const e = ecartsLimites(C, ausol);
		return [e.total ? "Overweight by " + masseHaut(e.total) : "", e.sans ? "Over max zero fuel weight by " + masseHaut(e.sans) : "", e.cg, e.cgSans].filter(t => t);
	}
"""),
 # C9 : la VR du graphique 5.9, pas une ligne droite entre deux tableaux
 ("	const isa = alt => 15 - 1.9812 * alt / 1000;\n",
  """	/* rotation : masse en lb, vitesse en KIAS. Graduations de la figure page 5.9.2 [O], relevees sur l'image, et masses des tableaux 5.9 ; entre deux graduations, a 1 kt pres */
	const TABLE_VR = [[4863, 73], [4998, 74], [5134, 75], [5271, 76], [5418, 77], [5512, 77], [5553, 78], [5696, 79], [5841, 80], [5987, 81], [6136, 82], [6289, 83], [6441, 84], [6579, 85], [6595, 85],
		[6751, 86], [6910, 87], [7068, 88], [7229, 89], [7394, 90], [7615, 90]];

	const isa = alt => 15 - 1.9812 * alt / 1000;
"""),
 # P14 : le refus nomme la vraie limite. C14 : ce que le tableau garde en dehors de ses bornes
 ("	/* tableaux : liste triee par masse. Sous la plus petite valeur d'un tableau, on garde celle-ci, plus prudente ; au-dela de la plus grande, on ne calcule pas */\n	function lireTableaux(tableaux, champs, lb, alt, ecartIsa) {\n",
  "	/* tableaux : liste triee par masse. Sous la plus petite valeur d'un tableau, on garde celle-ci, plus prudente, et garde le dit ; au-dela de la plus grande, on ne calcule pas.\n	   maxi : nom de la limite de l'avion quand le tableau s'arrete la */\n	function lireTableaux(tableaux, champs, lb, alt, ecartIsa, maxi) {\n"),
 ("		if (lb > der.lb + 0.5) { return { refus: \"Weight above table limit (\" + masse(der.lb) + \")\" }; }\n",
  "		if (lb > der.lb + 0.5) { return { refus: (maxi ? \"Above max \" + maxi + \" weight (\" : \"Weight above table limit (\") + masse(der.lb) + \")\" }; }\n"),
 ("t = rang(t0.isa, ecartIsa), r = {};\n		champs.forEach(", "t = rang(t0.isa, ecartIsa), r = { garde: [] };\n		if (lb < t0.lb - 0.5) { r.garde.push(masse(t0.lb)); }\n		if (ecartIsa < t0.isa[0] - 0.05) { r.garde.push(\"ISA \" + t0.isa[0]); }\n		champs.forEach("),
 ("const dec_ = lireTableaux(D, [\"trq\", \"roulage\", \"d50\"], C.masse, C.alt, e), mon = lireTableaux(MANUEL.montee, [\"vz\"], C.masse, C.alt, e), att = lireTableaux(A, [\"roulage\", \"d50\"], C.masse, C.alt, e);\n",
  "const dec_ = lireTableaux(D, [\"trq\", \"roulage\", \"d50\"], C.masse, C.alt, e, \"takeoff\"), mon = lireTableaux(MANUEL.montee, [\"vz\"], C.masse, C.alt, e), att = lireTableaux(A, [\"roulage\", \"d50\"], C.masse, C.alt, e, \"landing\");\n		const rem = lireTableaux(MANUEL.remise, [\"vz\"], C.masse, C.alt, e);\n"),
 ("			dec_.vr = Math.round(interpoler(D.map(x => [x.lb, x.vr]), C.masse));\n", "			dec_.vr = Math.round(interpoler(TABLE_VR, C.masse));\n"),
 ("		if (!mon.refus && C.separateur) { mon.refus = \"No manual table with INERT SEP on\"; }\n",
  "		if (!mon.refus && C.separateur) { mon.refus = \"No manual table with INERT SEP on\"; }\n		/* remise des gaz, train sorti et volets LDG : la vitesse change avec la masse [O 5.10.10] */\n		if (!rem.refus) { rem.ias = Math.round(interpoler(MANUEL.remise.map(x => [x.lb, x.ias]), C.masse)); if (C.separateur) { rem.refus = \"No manual table with INERT SEP on\"; } }\n"),
 ("		return { ecartIsa: e, decollage: dec_, montee: mon, atterrissage: att };", "		return { ecartIsa: e, decollage: dec_, montee: mon, remise: rem, atterrissage: att };"),
 # C3 P3
 ("		if (total > 0 && bas < 9) { aj(2, \"FUEL LOW\", \"Less than \" + volume(9) + \" in one tank\"); }\n",
  "		if ((total > 0 || V.masse > 2000) && bas <= CARBURANT_BAS) { aj(2, \"FUEL LOW\", volume(CARBURANT_BAS) + \" usable or less in a tank\"); }\n"),
])

# ------------------------------------------------------------------ 2b_simbrief.js
rempl("2b_simbrief.js", [
 ("		/* depassements arrondis vers le haut : jamais \"0 lb over\" */\n		const livres = lb => milliers(Math.ceil(nMasse(lb) - 1e-6)) + \" \" + uniteMasse(), gallonsUS =", "		/* depassements arrondis vers le haut : jamais \"0 lb over\" */\n		const livres = masseHaut, gallonsUS ="),
 # J1 : la regle mesuree dans le jeu
 ("""		 *   gallons = [gauche, droite] a ecrire dans FUELSYSTEM TANK QUANTITY:1 et :2. Le jeu y compte les 4,5 gal inutilisables de chaque reservoir [M : 79,13 gal ecrits de chaque cote pour
		 *   1000 lb utilisables, masse lue 6650 lb], ils sont donc ajoutes ici ; dans les masses, comme dans le manuel, ils font partie de l'avion vide ;
""", """		 *   gallons = [gauche, droite] a ECRIRE dans FUELSYSTEM TANK QUANTITY:1 et :2, avec les 4,5 gal inutilisables de chaque reservoir ; le jeu les relit SANS [M le 24/12/2026 : 84,05 ecrits,
		 *   79,55 relus]. Dans les masses, comme dans le manuel, ils font partie de l'avion vide ;
"""),
 # C6 : hors du domaine a une masse que le tableau du panneau ne montre pas
 ("		 *   roulage, decollage, atterrissage, sans = chargement() a ces quatre moments ; alertes = ce qui n'est pas charge, puis les limites depassees ; notes = ce qui a ete fait.\n",
  "		 *   roulage, decollage, atterrissage, sans = chargement() a ces quatre moments ; hors = vrai si le centrage sort du domaine a un moment quelconque, meme en vol ;\n		 *   alertes = ce qui n'est pas charge, puis les limites depassees ; notes = ce qui a ete fait.\n"),
 ("return { postes: P, gallons: [plein, plein], roulage: E.R, decollage: E.T, atterrissage: E.L, sans: E.Z, alertes: alertes, notes: notes };", "return { postes: P, gallons: [plein, plein], roulage: E.R, decollage: E.T, atterrissage: E.L, sans: E.Z, hors: E.pire > 1e-6, alertes: alertes, notes: notes };"),
 # C12 : 136 kg tapes ou venus d'un plan ne sont pas "1 kg over" pour 300 lb. Les litres n'ont pas cette tolerance
 ("""			const alertes = [], notes = [], lu = cle => typeof opts[cle] === "number" && isFinite(opts[cle]) && opts[cle] >= 0 ? opts[cle] : null;
			const borne = (x, maxi, dire) => { if (x > maxi + 1e-6) { alertes.push(dire(x - maxi)); return maxi; } return x; };
			const trop = nom""", """			const alertes = [], notes = [], jeu = toleranceMasse(), lu = cle => typeof opts[cle] === "number" && isFinite(opts[cle]) && opts[cle] >= 0 ? opts[cle] : null;
			const borne = (x, maxi, dire, tolere) => { if (x > maxi + (tolere || 1e-6)) { alertes.push(dire(x - maxi)); } return Math.min(x, maxi); };
			const trop = nom"""),
 ("const pilote = borne(lu(\"pilote\") || 0, POSTES[0].max, trop(\"Pilot\")), copilote = borne(lu(\"copilote\") || 0, POSTES[1].max, trop(\"Copilot\"));", "const pilote = borne(lu(\"pilote\") || 0, POSTES[0].max, trop(\"Pilot\"), jeu), copilote = borne(lu(\"copilote\") || 0, POSTES[1].max, trop(\"Copilot\"), jeu);"),
 ("trop(n > 1 ? \"Each passenger\" : \"Passenger\")); }", "trop(n > 1 ? \"Each passenger\" : \"Passenger\"), jeu); }"),
 ("d => \"Baggage: \" + livres(d) + \" over the two compartments, not loaded\");", "d => \"Baggage: \" + livres(d) + \" over the two compartments, not loaded\", jeu);"),
 # P6 : temps a attendre avant la demande suivante
 ("		function telecharger(id, fini) {\n", "		/* ms a laisser passer avant la prochaine demande ; 0 : tout de suite */\n		function attente() { const r = derniere + ECART - Date.now(); return r > 0 && r <= ECART ? r : 0; }\n\n		function telecharger(id, fini) {\n"),
 ("	 * telecharger(id, fini)  fini({ erreur, plan })", "	 * attente()              ms a laisser passer avant la prochaine demande, 0 si elle peut partir\n	 * telecharger(id, fini)  fini({ erreur, plan })"),
 ("		return { adresse: adresse, lire: lire, telecharger: telecharger,", "		return { adresse: adresse, lire: lire, attente: attente, telecharger: telecharger,"),
])

# ------------------------------------------------------------------ 2c_pistes.js
rempl("2c_pistes.js", [
 # J6 : le delai compte le silence du jeu, pas les deux secondes du branchement
 ("	 * Terrains.preparer()                facultatif, a l'ouverture de la page : le branchement prend 2 s, autant les gagner sur le premier appel\n	 *   erreur : \"\" ou un texte a afficher, et alors terrain ou metar vaut null. fini est appele une seule fois, toujours apres le retour de l'appel, au plus tard a 8 s.\n",
  "	 * Terrains.preparer()                facultatif, peu apres l'allumage : le branchement prend 2 s, autant les gagner sur le premier appel\n	 *   erreur : \"\" ou un texte a afficher, et alors terrain ou metar vaut null. fini est appele une seule fois, toujours apres le retour de l'appel. Chaque appel a 8 s pour etre branche, puis\n	 *   8 s pour repondre, et la recherche au loin 8 s de plus : 8 s au plus quand le jeu est muet.\n"),
 ("		const TRAVERS_DEMONTRE = 20;      /* kt [O 4.5.26 et 5.7.1] ; valeur demontree, que le manuel ne presente pas comme une limite [O 1.4.2] */\n",
  "		const TRAVERS_DEMONTRE = 20;      /* kt [O 4.5.26 et 5.7.1] ; valeur demontree, que le manuel ne presente pas comme une limite [O 1.4.2] : une reserve, pas un refus */\n		const VENT_ARRIERE_TRACE = 20;    /* kt d'arriere : fin du graphique 5.7.1 [O] ; au-dela, le calcul continue avec la meme regle et le dit */\n		const FROID_DECOLLAGE = -40;      /* deg C [O 2.6.1] : temperature minimale au demarrage et au decollage */\n"),
 ("			const DELAI = 8000;             /* ms : au-dela, chaque appel repond par une erreur */", "			const DELAI = 8000;             /* ms sans reponse du jeu : au-dela, l'appel rend une erreur */"),
 ("			/* une reponse et une seule ; tardif : menage a faire quand le jeu n'a pas repondu a temps */\n", "			/* une reponse et une seule ; tardif : menage a faire quand le jeu n'a pas repondu a temps ; compter : le delai repart de zero */\n"),
 ("console.error(\"TBM960_Tablette, terrains : \" + e);\n					refuser(ILLISIBLE);", "console.error(\"TBM960_Tablette, airports: \" + e);\n					refuser(ILLISIBLE);"),
 ("""				minuterie = setTimeout(() => { if (tardif) { tardif(); } refuser(MUET); }, DELAI);
				return { rendre: rendre, refuser: refuser, echouer: echouer };
""", """				const compter = () => { if (clos) { return; } clearTimeout(minuterie); minuterie = setTimeout(() => { if (tardif) { tardif(); } refuser(MUET); }, DELAI); };
				compter();
				return { rendre: rendre, refuser: refuser, echouer: echouer, compter: compter };
"""),
 ("						relie = false;\n						console.error(\"TBM960_Tablette, terrains : \" + e);", "						relie = false;\n						console.error(\"TBM960_Tablette, airports: \" + e);"),
 ("console.error(\"TBM960_Tablette, terrain \" + identDe(s) + \" : \" + e);", "console.error(\"TBM960_Tablette, airport \" + identDe(s) + \": \" + e);"),
 ("				(memoire[ident] ? Promise.resolve() : brancher()).then(() => lire(ident)).then(t => {", "				(memoire[ident] ? Promise.resolve() : brancher().then(r.compter)).then(() => lire(ident)).then(t => {"),
 ("r.refuser(\"Aircraft position not available\");", "r.refuser(\"Airplane position not available\");"),
 ("				brancher().then(() => essai(PRES)).then(x => x || essai(LOIN)).then(x => {", "				brancher().then(r.compter).then(() => essai(PRES)).then(x => { if (x) { return x; } r.compter(); return essai(LOIN); }).then(x => {"),
 ("				brancher().then(() => appeler(\"GET_METAR_BY_IDENT\", ident)).then(m => {", "				brancher().then(r.compter).then(() => appeler(\"GET_METAR_BY_IDENT\", ident)).then(m => {"),
 # C2 C14 C15 P4 P13 : ce qui interdit, et ce qui demande une reserve
 ("		 *        limites (ce qui empeche d'etre \"bon\"), notes (ce qui n'est pas compte, ou compte au plus prudent), pente }. null pour ce qui manque.\n		 * Tout vient de performances(), donc des tableaux 5.6.1, 5.9, 5.10.1 et 5.14 */\n",
  "		 *        limites (ce qui empeche d'etre \"bon\"), graves (les premieres de ces limites, qui font \"non\" : piste trop courte, trop froid pour decoller ; les autres sont des reserves),\n		 *        notes (ce qui n'est pas compte, ou compte au plus prudent), pente }. null pour ce qui manque.\n		 * vz : montee initiale au decollage, remise des gaz a l'atterrissage, a la vitesse iasRemise. Tout vient de performances(), donc des tableaux 5.6.1, 5.9, 5.10.1, 5.10.10 et 5.14 */\n"),
 ("couple: null, vz: null, vapp: null, vtoucher: null, vs: null,\n", "couple: null, vz: null, iasRemise: null, vapp: null, vtoucher: null, vs: null,\n"),
 ("marge: null, margePourcent: null, etat: \"non\", limites: [], notes: [], pente: pente\n			};\n			const travers = nombre(C.travers) ? Math.abs(C.travers) : 0, trop = travers > TRAVERS_DEMONTRE + 0.05;\n			if (trop) { r.limites.push(\"Crosswind \" + travers.toFixed(travers < TRAVERS_DEMONTRE + 1 ? 1 : 0) + \" kt, above the \" + TRAVERS_DEMONTRE + \" kt demonstrated\"); }\n",
  "marge: null, margePourcent: null, etat: \"non\", limites: [], graves: 0, notes: [], pente: pente\n			};\n			const travers = nombre(C.travers) ? Math.abs(C.travers) : 0, graves = [], reserves = [], juger = () => { r.limites = graves.concat(reserves); r.graves = graves.length; };\n			if (decolle && C.temp < FROID_DECOLLAGE) { graves.push(\"Below \" + FROID_DECOLLAGE + \" \\u00b0C: takeoff not allowed\"); }\n			if (travers > TRAVERS_DEMONTRE + 0.05) { reserves.push(\"Crosswind \" + travers.toFixed(travers < TRAVERS_DEMONTRE + 1 ? 1 : 0) + \" kt, above the \" + TRAVERS_DEMONTRE + \" kt demonstrated\"); }\n			if (C.axe < -VENT_ARRIERE_TRACE - 0.05) { reserves.push(\"Tailwind above \" + VENT_ARRIERE_TRACE + \" kt: beyond the manual chart\"); }\n			juger();\n"),
 ("""				if (!P.montee.refus) { r.vz = P.montee.vz; } else { r.notes.push(separateur ? "No climb rate in the manual with INERT SEP on" : "Climb rate: outside the manual table"); }
			} else {
""", """				if (!P.montee.refus) { r.vz = P.montee.vz; if (P.montee.garde.length) { r.notes.push("Climb: figures for " + P.montee.garde.join(", ")); } }
				else { r.notes.push(separateur ? "No climb rate in the manual with INERT SEP on" : "Climb rate: outside the manual table"); }
			} else {
				if (!P.remise.refus) { r.vz = P.remise.vz; r.iasRemise = P.remise.ias; if (P.remise.garde.length) { r.notes.push("Go-around: figures for " + P.remise.garde.join(", ")); } }
				else { r.notes.push(separateur ? "No go-around climb in the manual with INERT SEP on" : "Go-around climb: outside the manual table"); }
"""),
 ("""			if (longueur === null) { r.etat = trop ? "non" : ""; return r; }
""", """			if (longueur === null) { r.etat = graves.length ? "non" : ""; return r; }
"""),
 ("""			if (r.marge < 0) { r.limites.unshift("Runway too short by " + distance(-r.marge)); }
			else if (r.marge < MARGE_MINI * r.d50) { r.limites.push("Margin " + Math.floor(r.margePourcent) + "%, below " + Math.round(MARGE_MINI * 100) + "%"); }
			r.etat = trop || r.marge < 0 ? "non" : r.limites.length ? "juste" : "bon";
""", """			if (r.marge < 0) { graves.unshift("Runway too short by " + distance(-r.marge)); }
			else if (r.marge < MARGE_MINI * r.d50) { reserves.unshift("Margin " + Math.floor(r.margePourcent) + "%, below " + Math.round(MARGE_MINI * 100) + "%"); }
			juger();
			r.etat = graves.length ? "non" : reserves.length ? "juste" : "bon";
"""),
])

# ------------------------------------------------------------------ 2d_vol.js
rempl("2d_vol.js", [
 ("	const personne = w => w >= PERSONNE_MINI && w <= 300;\n", "	const personne = w => w >= PERSONNE_MINI && w <= 300;\n	const OCCUPE = 0.5;                               /* lb : au-dessus, un siege n'est pas vide, comme sur la page Weight ; un enfant de 60 lb compte */\n"),
 # P2 P6 P19 P20 : nouveau plan
 ("""		telecharger(id, garder, fini) {
			this.occupe = true;
			if (garder) { this.erreur = ""; }
			this.version++;
			this.annuler = SimBrief.telecharger(id > 0 ? Math.round(id) : "", r => {
				this.occupe = false;
				this.annuler = null;
				if (garder) {
					this.erreur = r.erreur;
					if (r.plan) { this.prendre(r.plan); Memoire.ecrire(reduirePlan(r.plan)); }
				}
				this.version++;
				fini(r);
			});
		}
		prendre(p) { this.plan = p; this.debut = 0; this.station = 0; this.version++; }
""", """		telecharger(id, garder, fini) {
			this.occupe = true;
			if (garder) { this.erreur = ""; }
			this.version++;
			const n = id > 0 ? Math.round(id) : "", rendre = r => {
				this.occupe = false;
				this.annuler = null;
				if (garder) {
					this.erreur = r.erreur;
					if (r.plan) { this.prendre(r.plan); Memoire.ecrire(reduirePlan(r.plan)); }
				}
				this.version++;
				fini(r);
			}, lancer = () => { this.annuler = SimBrief.telecharger(n, rendre); };
			/* cinq secondes separent deux demandes : la tablette les attend elle-meme, le pilote n'a pas a rappuyer */
			const reste = SimBrief.adresse(n) ? SimBrief.attente() : 0;
			if (!reste) { lancer(); return; }
			const m = setTimeout(lancer, reste + 50);
			this.annuler = () => { clearTimeout(m); this.annuler = null; setTimeout(() => rendre({ erreur: "Download canceled", plan: null }), 0); };
		}
		prendre(p) { this.plan = p; this.debut = 0; this.station = 0; this.troncon = 0; this.onglet = 0; this.verdict = null; this.version++; }
"""),
 ("this.debut = 0; this.station = 0; this.verdict = null; }\n		/* une seule demande", "this.debut = 0; this.station = 0; this.troncon = 0; this.verdict = null; }\n		/* une seule demande"),
 # C4 : personne ne disparait
 ("constructor() { this.source = \"avion\"; this.mode = TOUT; this.v = {}; this.roulage = null; this.fret = 0; this.plan = null; }\n		/* pilote : ce qui est deja sur le siege si c'est une personne ; SimBrief ne connait ni le pilote ni le copilote */\n",
  "constructor() { this.source = \"avion\"; this.mode = TOUT; this.v = {}; this.roulage = null; this.fret = 0; this.bagagesPlan = null; this.plan = null; this.moyenne = false; this.sansPilote = false; }\n		/* pilote : ce qui est deja sur le siege ; SimBrief ne connait ni le pilote ni le copilote. sansPilote : siege vide, une masse courante est proposee, et c'est dit */\n"),
 ("			this.source = \"plan\"; this.mode = mode; this.plan = p; this.roulage = q.roulage; this.fret = p.fret || 0;\n", "			this.source = \"plan\"; this.mode = mode; this.plan = p; this.roulage = q.roulage; this.fret = p.fret || 0; this.moyenne = false;\n"),
 ("				pilote: compte ? p.massePassager : personne(V.s1) ? V.s1 : PILOTE_DEFAUT, copilote: 0, passagers: compte ? p.passagers - 1 : p.passagers, massePassager: p.massePassager,\n",
  "				pilote: compte ? p.massePassager : V.s1 > OCCUPE ? V.s1 : PILOTE_DEFAUT, copilote: 0, passagers: compte ? p.passagers - 1 : p.passagers, massePassager: p.massePassager,\n"),
 ("(p.bagages || 0) + (p.fret || 0), gallons: g(q.bloc), etape: g(q.etape)\n			};\n", "(p.bagages || 0) + (p.fret || 0), gallons: g(q.bloc), etape: g(q.etape)\n			};\n			this.bagagesPlan = this.v.bagages; this.sansPilote = !compte && !(V.s1 > OCCUPE);\n"),
 ("""			const gens = [3, 4, 5, 6].map(i => V["s" + i]).filter(personne);
			this.source = "avion"; this.mode = mode; this.plan = null; this.roulage = null; this.fret = 0;
			this.v = {
				pilote: personne(V.s1) ? V.s1 : PILOTE_DEFAUT, copilote: personne(V.s2) ? V.s2 : 0, passagers: gens.length,
""", """			/* chaque siege occupe compte, meme par un enfant ; une seule masse par passager : leur moyenne, donc le meme total */
			const gens = [3, 4, 5, 6].map(i => V["s" + i]).filter(w => w > OCCUPE);
			this.source = "avion"; this.mode = mode; this.plan = null; this.roulage = null; this.fret = 0; this.bagagesPlan = null; this.compte = false;
			this.moyenne = gens.length > 1 && Math.max.apply(null, gens) - Math.min.apply(null, gens) > 1; this.sansPilote = !(V.s1 > OCCUPE);
			this.v = {
				pilote: V.s1 > OCCUPE ? V.s1 : PILOTE_DEFAUT, copilote: V.s2 > OCCUPE ? V.s2 : 0, passagers: gens.length,
"""),
 ("y = s > 0 && !x ? PILOTE_DEFAUT : y < PERSONNE_MINI ? 0 : y; }\n			this.v[cle] = borner(y, d.min, d.max);\n		}\n",
  """y = s > 0 && !x ? PILOTE_DEFAUT : s < 0 && y < PERSONNE_MINI ? 0 : y; }
			this.v[cle] = borner(y, d.min, d.max);
		}
		/* J7 : ce que le plan ne donne pas et que le pilote doit taper avant d'ecrire ; "" si tout y est. Une valeur absente n'est jamais ecrite comme un zero */
		manque() {
			const v = this.v, sans = quoi => "No " + quoi + " in this plan: enter it first.";
			if (this.mode !== CARBURANT) {
				if (v.passagers === null) { return sans("passenger count"); }
				if (v.passagers > 0 && v.massePassager === null) { return sans("passenger weight"); }
				if (v.bagages === null) { return sans("baggage weight"); }
			}
			return this.mode !== CHARGE && v.gallons === null ? "No fuel in this plan: enter a quantity first." : "";
		}
"""),
 # C1 : l'altitude de piste tapee sert
 ("cap: null, altitude: null, pente: null, etat: 0, etatMain: false },", "cap: null, altitude: null, altitudeMain: false, pente: null, etat: 0, etatMain: false },"),
 ("		attendre(b, dit) { b.attend = ++this.jeton; b.dit = dit; b.ton = \"cyan\"; this.version++; return b.attend; }\n", "		/* duPlan : la demande vient du plan ; si le plan change avant la reponse, elle est refaite */\n		attendre(b, dit, duPlan) { b.attend = ++this.jeton; b.duPlan = !!duPlan; b.dit = dit; b.ton = \"cyan\"; this.version++; return b.attend; }\n"),
 ("b.altitude = p.altitude !== null ? p.altitude : b.terrain.altitude; b.pente = p.pente;\n", "b.altitude = p.altitude !== null ? p.altitude : b.terrain.altitude; b.altitudeMain = false; b.pente = p.pente;\n"),
 ("j = this.attendre(b, \"Loading \" + T.icao + \"...\");\n", "j = this.attendre(b, \"Loading \" + T.icao + \"...\", true);\n"),
 ("b.cap = null; b.pente = null; b.altitude = T.altitude;\n", "b.cap = null; b.pente = null; b.altitude = T.altitude; b.altitudeMain = false;\n"),
 # P2 : un nouveau plan, ou plus de plan
 ("		/* tout ce que le plan sait de cette phase */\n",
  """		/* le plan a change, ou il n'y en a plus : ce qui venait de l'ancien est refait avec le nouveau, ou vide. Ce que le pilote a tape et ce qui vient de l'avion ne bougent pas */
		planChange(plan) {
			const sens = this.sens;
			["decollage", "atterrissage"].forEach(s => {
				const F = this.f[s], neuve = nouvelleFiche(s), L = ["air", "piste", "avion"].filter(b => F[b].source === "plan" || (F[b].attend && F[b].duPlan));
				if (!L.length) { return; }
				L.forEach(b => { Object.assign(F[b], neuve[b], { duPlan: false }); });
				this.sens = s;
				if (plan) { L.forEach(b => { if (b === "air") { this.airPlan(plan); } else if (b === "piste") { this.pistePlan(plan); } else { this.avionPlan(plan); } }); }
				this.version++;
			});
			this.sens = sens;
		}
		/* tout ce que le plan sait de cette phase */
"""),
 ("			if (cle === \"altP\") { this.ici.air.directe = this.ici.air.altMain = true; }\n", "			if (cle === \"altP\") { this.ici.air.directe = this.ici.air.altMain = true; }\n			/* altitude de piste tapee : c'est elle qui sert, avec le QNH, et plus l'altitude-pression de l'avion */\n			if (cle === \"altitude\") { this.ici.piste.altitudeMain = true; this.ici.air.altMain = false; }\n"),
 ("		altitude(F) { const a = F.air; return a.directe ? a.altP : altitudePression(F.piste.altitude, a.qnh); }\n", "		/* altitude-pression de l'avion ou tapee, sinon calculee avec l'altitude de la piste et le QNH ; la derniere saisie l'emporte */\n		directe(F) { const a = F.air; return a.directe && (a.altMain || !F.piste.altitudeMain); }\n		altitude(F) { return this.directe(F) ? F.air.altP : altitudePression(F.piste.altitude, F.air.qnh); }\n"),
 # C8 : au parking, 35 lb de carburant de roulage sont permis au-dessus de la masse maximale au decollage
 ("		/* { R : resultat de calculPiste ou null, manque : ce qu'il reste a donner, w, alt, masse, separateur } */\n", "		/* { R : resultat de calculPiste ou null, manque : ce qu'il reste a donner, w, alt, masse, separateur, calcul : masse comptee, rampe : livres a bruler avant de decoller }.\n		   rampe : l'avion en direct, au sol, entre 7615 et 7650 lb [O 2.5] ; le decollage est calcule a 7615 lb, et c'est dit */\n"),
 ("			const r = { R: null, manque: manque, w: w, alt: connu(alt) ? alt : null, masse: v.masse, separateur: v.separateur };\n			if (!manque.length) { r.R = calculPiste({ sens: F.sens, masse: v.masse,",
  "			const trop = v.masse - MASSES.decollage, rampe = F.sens === \"decollage\" && F.avion.masse === null && this.V.sol > 0.5 && trop > 0.5 && v.masse <= MASSES.roulage + 0.5 ? trop : 0;\n			const r = { R: null, manque: manque, w: w, alt: connu(alt) ? alt : null, masse: v.masse, separateur: v.separateur, calcul: rampe ? MASSES.decollage : v.masse, rampe: rampe };\n			if (!manque.length) { r.R = calculPiste({ sens: F.sens, masse: r.calcul,"),
])
