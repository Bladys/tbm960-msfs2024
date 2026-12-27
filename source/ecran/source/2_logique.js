
	/* ============================== 4. Moteur, vitesses, situation ============================== */

	/* Temperature de turbine. Celle du jeu monte de 5 degres par seconde au plus, quel que soit le reglage, et finit
	   au-dessus de la limite en longue montee (mesure dans le jeu). L'ecran la calcule donc lui-meme : couple, altitude,
	   generateur de gaz au demarrage, acceleration, refroidissement a l'arret, cales sur des films du vrai avion. */
	const ITT_COUPLE = [[0, 512], [8, 535], [16, 580], [25, 592], [40, 613], [55, 630], [68, 636], [80, 650], [90, 672], [100, 700], [110, 740], [120, 790]];
	const ITT_ALTITUDE = [[9000, 0], [25000, 70], [27000, 100], [31000, 130]];
	const ITT_DEPART = [[8, 60], [15, 230], [20.3, 367], [25, 548], [30.4, 639], [35.6, 625], [42.5, 617], [48.3, 612], [57, 600]];
	class TemperatureTurbine {
		constructor() { this.raz(); }
		raz() { this.itt = null; this.depart = false; this.reste = 0; this.ng = null; this.acceleration = 0; this.vif = 0; this.lent = 0; this.allume = false; }
		/* temperature posee, moteur en marche */
		posee(V) { return interpoler(ITT_COUPLE, V.couple) + interpoler(ITT_ALTITUDE, V.altP) * borner(V.couple, 0, 110) / 97; }
		maj(V, dt) {
			const feu = V.combustion > 0.5, ng = V.ng;
			if (this.itt === null) {        /* premiere lecture : la valeur posee, tout de suite */
				this.depart = feu && ng < 50;
				this.itt = !feu ? V.air : this.depart ? interpoler(ITT_DEPART, ng) : this.posee(V);
				this.allume = feu;
				this.ng = ng;
			}
			if (feu) {
				if (!this.allume) { this.depart = true; this.reste = 0; }
				if (this.depart && ng >= 57) { this.depart = false; this.reste = Math.max(0, this.itt - this.posee(V)); }
				/* une acceleration du generateur de gaz chauffe : 10 degres par point et par seconde, lisses sur 0,4 s */
				if (dt > 0) { this.acceleration += ((ng - this.ng) / dt - this.acceleration) * (1 - Math.exp(-dt / 0.4)); }
				this.reste *= Math.exp(-dt / 14);
				const but = this.depart ? interpoler(ITT_DEPART, ng) : Math.min(840, this.posee(V) + this.reste + borner(10 * this.acceleration, 0, 110));
				this.itt += (but - this.itt) * (1 - Math.exp(-dt / (but > this.itt ? 0.8 : 1.2)));
			} else {
				/* arret : une part rapide (3 s), une part lente (95 s) */
				if (this.allume) { this.lent = 0.366 * (this.itt - V.air); this.vif = this.itt - V.air - this.lent; }
				this.vif *= Math.exp(-dt / 3);
				this.lent *= Math.exp(-dt / 95);
				this.itt = V.air + this.vif + this.lent;
				this.acceleration = 0;
			}
			this.allume = feu;
			this.ng = ng;
			return this.itt;
		}
	}

	/* couleur de chaque valeur du moteur, avec les durees admises par le manuel [O] */
	class SuiviMoteur {
		constructor() {
			this.couple = this.itt = this.ng = this.np = this.huileP = this.huileT = "blanc";
			this.tourne = false;
			this.demarrage = true;
			this.d = {};
			const noms = ["couple", "itt850", "itt900", "ng", "np", "p60", "p100", "p135", "t104"];
			for (let i = 0; i < noms.length; i++) { this.d[noms[i]] = new Duree(); }
		}
		maj(V, dt) {
			const d = this.d;
			this.tourne = V.combustion > 0.5 && V.ng > 50;
			/* limites de demarrage tant que le ralenti n'est pas atteint */
			this.demarrage = V.demarreur > 0.5 || V.ng < 50;

			const c = V.couple, tc = d.couple.maj(c > 103, dt);
			this.couple = c > 118 || tc >= 20 ? "rouge" : c > 103 ? "ambre" : "vert";

			const i = V.itt, t850 = d.itt850.maj(i > 850, dt), t900 = d.itt900.maj(i > 900, dt);
			if (this.demarrage) { this.itt = i > 1000 || t900 >= 5 || t850 >= 20 ? "rouge" : i > 850 ? "ambre" : i >= 400 ? "vert" : "blanc"; }
			else { this.itt = i > 900 || t850 >= 20 ? "rouge" : i > 850 ? "ambre" : i >= 400 ? "vert" : "blanc"; }

			const n = V.ng, tn = d.ng.maj(n > 104, dt);
			this.ng = n > 104.3 || tn >= 20 ? "rouge" : n > 104 ? "ambre" : n >= 90 ? "vert" : "blanc";

			const h = V.np, th = d.np.maj(h >= 2030, dt);
			this.np = h >= 2100 || th >= 20 ? "rouge" : h >= 2030 ? "ambre" : h >= 1905 && h <= 1955 ? "vert" : "blanc";

			const p = V.huileP, t = V.huileT;
			const t60 = d.p60.maj(this.tourne && p < 60, dt), t100 = d.p100.maj(this.tourne && p < 100 && n > 72, dt), t135 = d.p135.maj(p > 135, dt);
			const t104 = d.t104.maj(t > 104, dt);
			if (this.tourne) {
				this.huileP = p < 40 || p > 175 || t60 >= 20 || t100 >= 20 || t135 >= 20 ? "rouge" : p < 100 || p > 135 ? "ambre" : "vert";
				this.huileT = t > 110 || t < -40 || t104 >= 600 ? "rouge" : t > 104 || t < 15 ? "ambre" : "vert";
			} else {
				this.huileP = p > 135 ? "ambre" : "blanc";
				this.huileT = t > 110 ? "rouge" : t > 104 ? "ambre" : "blanc";
			}
		}
	}

	/* ce que les alarmes et les listes ont besoin de savoir de l'avion */
	class Situation {
		constructor() {
			this.sol = true;
			this.trainSorti = true;
			this.trainRentre = false;
			this.trainManquant = false;
			this.trimsOk = true;
			this.vr = 85;
			this.approche = 83;
			this.vs = 81;
			this.utilisable = 0;
			this.ecartCarburant = 0;
			this.battV = 0;
		}
		maj(V) {
			this.sol = V.auSol > 0.5;
			this.trainSorti = V.trainAv > 0.99 && V.trainG > 0.99 && V.trainD > 0.99;
			this.trainRentre = V.trainAv < 0.01 && V.trainG < 0.01 && V.trainD < 0.01;
			const bas = V.hauteur < 800;
			/* regle du manuel : train non verrouille avec manette pres du ralenti ou volets pres de LDG [O] ;
			   ajout prudent pres du sol : volets sortis et avion qui descend [E] */
			const ralenti = V.manette < 15 || V.couple < 12;
			this.trainManquant = !this.sol && !this.trainSorti &&
				(V.voletsAngle > 20 || V.voletsIndex > 1.5 || (ralenti && V.vs < 200) || (bas && V.voletsIndex > 0.5 && V.vs < -200));
			this.trimsOk = dans(V.trimTangage, REGLAGES.trimTangage) && dans(V.trimLacet, REGLAGES.trimLacet) && dans(V.trimRoulis, REGLAGES.trimRoulis);
			const masse = V.masse > 2000 ? V.masse : 6500;
			this.vr = Math.round(interpoler(TABLE_VR, masse));
			this.approche = Math.round(interpoler(TABLE_APPROCHE, masse));
			this.vs = interpoler(TABLE_DECROCHAGE[V.voletsAngle > 20 ? 2 : V.voletsAngle > 5 ? 1 : 0], masse);
			this.utilisable = V.gauche + V.droite;
			this.ecartCarburant = Math.abs(V.gauche - V.droite);
			/* le simulateur donne 0 V des que la batterie n'alimente plus rien [D] : elle est alors a la tension de la barre */
			this.battV = V.battV > 1 ? V.battV : V.battOk > 0.5 ? V.busV : 0;
		}
	}

	function dans(x, plage) { return x >= plage[0] && x <= plage[1]; }

	/* autonomie en heures ; negatif si le debit est trop faible pour etre calculee */
	function autonomie(V, S) { return V.debit > 8 ? S.utilisable / V.debit : -1; }

	function dureeTexte(h) {
		if (h < 0) { return "- -"; }
		const m = Math.floor(Math.min(h, 99) * 60);
		return Math.floor(m / 60) + " h " + (m % 60 < 10 ? "0" : "") + (m % 60);
	}

	function minutesTexte(s) {
		s = Math.max(0, Math.ceil(s));
		const m = Math.floor(s / 60), r = s % 60;
		return m > 0 ? m + " min " + (r < 10 ? "0" : "") + r : r + " s";
	}

	/* ============================== 5. Alarmes ============================== */

	/* niveau 3 rouge, 2 ambre, 1 blanc ; delai en secondes ; bandeau : texte en grand sur l'horizon.
	   Les conditions viennent du manuel quand il les donne ; la liste est rangee par urgence. */
	const ALARMES = [
		{ n: 3, texte: "DÉCROCHAGE", bandeau: "DÉCROCHAGE", delai: 0, test: (V, S) => V.decrochage > 0.5 && !S.sol },
		{ n: 3, texte: "SURVITESSE", bandeau: "SURVITESSE", delai: 0.3, test: V => V.ias > VITESSES.vmo + 1 },
		{ n: 3, texte: "TRAIN NON SORTI", bandeau: "TRAIN NON SORTI", delai: 0.5, test: (V, S) => S.trainManquant && V.hauteur < 800 },
		{ n: 3, texte: "FREIN PARC SERRÉ", bandeau: "FREIN DE PARC SERRÉ", delai: 0.2, test: (V, S) => S.sol && V.freinParc > 0.5 && V.couple > 30 },
		{ n: 3, texte: "FREINS SERRÉS", bandeau: "FREINS SERRÉS", delai: 0.7, test: (V, S) => S.sol && V.couple > 50 && V.vsol > 25 && Math.max(V.freinG, V.freinD) > 15 },
		{ n: 3, texte: "MOTEUR ARRÊTÉ", bandeau: "MOTEUR ARRÊTÉ", delai: 1, test: (V, S, M) => !S.sol && !M.tourne },
		{ n: 3, texte: "COUPLE DÉPASSÉ", bandeau: "COUPLE DÉPASSÉ", delai: 0.2, test: (V, S, M) => M.couple === "rouge" },
		{ n: 3, texte: "ITT DÉPASSÉE", bandeau: "ITT DÉPASSÉE", delai: 0.2, test: (V, S, M) => M.itt === "rouge" },
		{ n: 3, texte: "NG DÉPASSÉ", delai: 0.2, test: (V, S, M) => M.ng === "rouge" },
		{ n: 3, texte: "SURRÉGIME HÉLICE", delai: 0.2, test: (V, S, M) => M.np === "rouge" },
		{ n: 3, texte: "PRESSION HUILE", delai: 0.5, test: (V, S, M) => M.tourne && M.huileP === "rouge" },
		{ n: 3, texte: "TEMP. HUILE", delai: 0.5, test: (V, S, M) => M.huileT === "rouge" },
		{ n: 3, texte: "TRAIN BLOQUÉ", delai: 15, test: (V, S) => V.trainLevier > 0.5 ? !S.trainSorti : !S.trainRentre },
		{ n: 3, texte: "PORTE OUVERTE", delai: 0, test: V => V.porteCabine > 0.01 || V.portePilote > 0.01 || V.issue > 0.01 },
		{ n: 3, texte: "CARBURANT COUPÉ", delai: 0.5, test: V => V.robinet < 0.5 },
		{ n: 3, texte: "FREIN DE PARC", delai: 0, test: V => V.freinParc > 0.5 && V.couple <= 30 },
		{ n: 2, texte: "TRAIN RENTRÉ", delai: 1, test: (V, S) => S.trainManquant && V.hauteur >= 800 },
		{ n: 2, texte: "VITESSE / VOLETS", delai: 0.5, test: V => (V.voletsAngle > 20 && V.ias > VITESSES.vfeLdg + 2) || (V.voletsAngle > 1 && V.ias > VITESSES.vfeTo + 2) },
		{ n: 2, texte: "VITESSE / TRAIN", delai: 0.5, test: (V, S) => !S.trainRentre && V.ias > VITESSES.vle + 2 },
		{ n: 2, texte: "VOLETS PAS EN TO", delai: 0.5, test: (V, S) => S.sol && V.couple > 50 && V.vsol < 110 && Math.abs(V.voletsAngle - 10) > 3 },
		{ n: 2, texte: "COMPENSATEURS", delai: 0.5, test: (V, S) => S.sol && V.couple > 50 && V.vsol < 110 && !S.trimsOk },
		{ n: 2, texte: "COUPLE ÉLEVÉ", delai: 0.3, test: (V, S, M) => M.couple === "ambre" },
		{ n: 2, texte: "ITT ÉLEVÉE", delai: 0.3, test: (V, S, M) => M.itt === "ambre" },
		{ n: 2, texte: "NG ÉLEVÉ", delai: 0.3, test: (V, S, M) => M.ng === "ambre" },
		{ n: 2, texte: "HÉLICE RAPIDE", delai: 0.3, test: (V, S, M) => M.np === "ambre" },
		{ n: 2, texte: "PRESSION HUILE", delai: 1, test: (V, S, M) => M.tourne && M.huileP === "ambre" },
		{ n: 2, texte: "TEMP. HUILE", delai: 1, test: (V, S, M) => M.tourne && M.huileT === "ambre" },
		{ n: 2, texte: "NIVEAU BAS GAUCHE", delai: 1, test: V => V.gauche <= 9 },
		{ n: 2, texte: "NIVEAU BAS DROIT", delai: 1, test: V => V.droite <= 9 },
		{ n: 2, texte: "DÉSÉQ. CARBURANT", delai: 30, test: (V, S) => S.ecartCarburant > 15 },
		{ n: 2, texte: "GÉNÉRATRICE", delai: 1, test: V => V.geneOk < 0.5 || V.geneInter < 0.5 || V.geneV < 20 },
		{ n: 2, texte: "TENSION BASSE", delai: 1, test: V => V.busV < 26 },
		{ n: 2, texte: "BATTERIE COUPÉE", delai: 1, test: V => V.battOk < 0.5 },
		{ n: 2, texte: "SOUTE OUVERTE", delai: 0, test: V => V.coffre > 0.01 },
		{ n: 2, texte: "PRISE DE PARC", delai: 0, test: V => V.prise > 0.01 && V.parcOk < 0.5 },
		{ n: 2, texte: "POMPE AUXILIAIRE", delai: 0.5, test: V => V.pompe > 0.5 },
		{ n: 2, texte: "ALLUMAGE", delai: 0, test: V => V.allumage > 0.5 },
		{ n: 1, texte: "GROUPE DE PARC", delai: 0, test: V => V.parcOk > 0.5 },
		{ n: 1, texte: "DÉMARREUR", delai: 0, test: V => V.demarreur > 0.5 }
	];

	class SuiviAlarmes {
		constructor() {
			this.suivi = ALARMES.map(a => ({ a: a, vrai: 0, faux: 1, age: 0, actif: false }));
			this.actives = [];
		}
		maj(V, S, M, dt) {
			const actives = this.actives;
			actives.length = 0;
			for (let i = 0; i < this.suivi.length; i++) {
				const s = this.suivi[i];
				if (s.a.test(V, S, M)) {
					s.vrai += dt;
					s.faux = 0;
					if (!s.actif && s.vrai >= s.a.delai) { s.actif = true; s.age = 0; }
				} else {
					s.vrai = 0;
					s.faux += dt;
					/* une demi-seconde de maintien : pas de clignotement a la limite */
					if (s.actif && s.faux > 0.5) { s.actif = false; }
				}
				if (s.actif) { s.age += dt; actives.push(s); }
			}
			return actives;
		}
	}

	/* ============================== 6. Listes de controle (page mfd) ============================== */

	const toutesFermees = V => V.porteCabine < 0.01 && V.portePilote < 0.01 && V.coffre < 0.01 && V.issue < 0.01;
	const altimetreCale = V => V.calageStd > 0.5 || Math.abs(V.calageMb - V.qnh) <= 1.5;
	const equilibre = (V, S) => S.ecartCarburant <= 15;

	/* t : quoi ; v : ce qu'on attend (texte, ou fonction pour une valeur calculee) ;
	   ok : controle automatique, absent si seul le pilote peut le dire ; retenu : reste coche une fois vu.
	   Resume pour un vol d'essai, d'apres le manuel (chapitre 4) et nos fichiers de configuration. */
	const LISTES = [
		{ nom: "AVANT DÉMARRAGE", points: [
			{ t: "Portes, soute, issue", v: "FERMÉES", ok: toutesFermees },
			{ t: "Frein de parc", v: "SERRÉ", ok: V => V.freinParc > 0.5 },
			{ t: "Levier de train", v: "SORTI", ok: (V, S) => V.trainLevier > 0.5 && S.trainSorti },
			{ t: "Volets", v: "UP", ok: V => V.voletsIndex < 0.5 },
			{ t: "Manette", v: "RALENTI", ok: V => V.manette < 3 },
			{ t: "Batterie", v: "24.5 V OU PLUS", ok: (V, S) => V.parcOk > 0.5 || S.battV >= 24.5 },
			{ t: "Quantité de carburant", v: (V, S) => Math.round(S.utilisable) + " US gal" },
			{ t: "Robinet carburant", v: "OUVERT", ok: V => V.robinet > 0.5 },
			{ t: "Génératrice (inter.)", v: "MAIN", ok: V => V.geneInter > 0.5 },
			{ t: "Zone de l'hélice", v: "DÉGAGÉE" }
		] },
		{ nom: "DÉMARRAGE", points: [
			{ t: "Manette", v: "RALENTI", ok: V => V.manette < 3 },
			{ t: "Pompe auxiliaire", v: "MARCHE", ok: V => V.pompe > 0.5, retenu: true },
			{ t: "Démarreur", v: "MARCHE", ok: V => V.demarreur > 0.5, retenu: true },
			{ t: "Allumage, Ng > 8 %", v: "FAIT", ok: V => V.combustion > 0.5, retenu: true },
			{ t: "ITT", v: "SOUS 850 °C", ok: V => V.combustion > 0.5 && V.itt < 850 },
			{ t: "Démarreur, Ng > 45 %", v: "COUPÉ", ok: V => V.demarreur < 0.5 && V.ng > 45 },
			{ t: "Pression d'huile", v: "PLUS DE 60 psi", ok: V => V.huileP > 60 },
			{ t: "Ng au ralenti", v: "55 À 63 %", ok: V => V.ng >= 55 && V.ng <= 63, retenu: true },
			{ t: "Génératrice", v: "28 V", ok: V => V.geneOk > 0.5 && V.geneInter > 0.5 && V.geneV > 27 },
			{ t: "Pompe auxiliaire", v: "ARRÊT", ok: V => V.pompe < 0.5 && V.combustion > 0.5 },
			{ t: "Ralenti", v: (V, S, P) => P.chauffe >= 120 ? "2 min FAITES" : "ENCORE " + minutesTexte(120 - P.chauffe), ok: (V, S, P) => P.chauffe >= 120 }
		] },
		{ nom: "ROULAGE", points: [
			{ t: "Phare de roulage", v: "ALLUMÉ", ok: V => V.phareRoulage > 0.5 },
			{ t: "Séparateur inertiel", v: "MARCHE", ok: V => V.separateur > 0.5 },
			{ t: "Frein de parc", v: "DESSERRÉ", ok: V => V.freinParc < 0.5 },
			{ t: "Freins aux pieds", v: "ESSAYÉS", ok: V => V.vsol > 2 && V.freinG > 10 && V.freinD > 10, retenu: true },
			{ t: "Roue avant", v: "ESSAYÉE", ok: V => V.vsol > 1 && Math.abs(V.roueAv) > 0.15, retenu: true },
			{ t: "Charge génératrice", v: "SOUS 200 A", ok: V => V.geneOk > 0.5 && V.geneInter > 0.5 && V.geneA < 200 },
			{ t: "Horizon et cap", v: "VÉRIFIÉS" }
		] },
		{ nom: "DÉCOLLAGE", points: [
			{ t: "Volets", v: "TO", ok: V => Math.abs(V.voletsAngle - 10) < 2, retenu: true },
			{ t: "Compensateurs", v: "PLAGE VERTE", ok: (V, S) => S.trimsOk && S.sol, retenu: true },
			{ t: "Feux, éclats, phares", v: "ALLUMÉS", ok: V => V.feuxNav > 0.5 && V.eclats > 0.5 && V.phares > 0.5, retenu: true },
			{ t: "Réchauffage pitot", v: "MARCHE", ok: V => V.pitot > 0.5 },
			{ t: "Altimètre", v: "CALÉ", ok: altimetreCale },
			{ t: "Écart de carburant", v: "SOUS 15 US gal", ok: equilibre },
			{ t: "Courant de batterie", v: "SOUS 50 A", ok: V => Math.abs(V.battA) < 50 },
			{ t: "Couple, plein gaz", v: "100 % MAXI", ok: V => V.couple > 85 && V.couple <= 103, retenu: true },
			{ t: "Rotation", v: (V, S) => S.vr + " kt", ok: (V, S) => !S.sol, retenu: true },
			{ t: "Assiette", v: "10° CABRÉ", ok: (V, S) => !S.sol && V.tangage > 7, retenu: true },
			{ t: "Train", v: "RENTRÉ < 150 kt", ok: (V, S) => !S.sol && S.trainRentre },
			{ t: "Volets", v: "UP > 115 kt", ok: (V, S) => !S.sol && V.voletsAngle < 1 }
		] },
		{ nom: "MONTÉE", points: [
			{ t: "Train et volets", v: "RENTRÉS", ok: (V, S) => S.trainRentre && V.voletsAngle < 1 },
			{ t: "Couple", v: "100 % MAXI", ok: V => V.couple <= 101 },
			{ t: "Vitesse", v: "124 À 170 kt", ok: V => V.ias >= 119 && V.ias <= 175, retenu: true },
			{ t: "ITT", v: "SOUS 850 °C", ok: V => V.itt < 850 },
			{ t: "Huile", v: "PLAGES VERTES", ok: (V, S, P, M) => M.huileP === "vert" && M.huileT === "vert" },
			{ t: "Génératrice", v: "28 V", ok: V => V.geneOk > 0.5 && V.geneInter > 0.5 && V.geneV > 27 },
			{ t: "Écart de carburant", v: "SOUS 15 US gal", ok: equilibre },
			{ t: "Altimètre", v: "CALÉ", ok: altimetreCale },
			{ t: "Phares, séparateur", v: "SELON BESOIN" }
		] },
		{ nom: "APPROCHE", points: [
			{ t: "Altimètre, QNH", v: "CALÉ", ok: altimetreCale },
			{ t: "Écart de carburant", v: "SOUS 15 US gal", ok: equilibre },
			{ t: "Séparateur inertiel", v: "MARCHE", ok: V => V.separateur > 0.5 },
			{ t: "Phares d'atterrissage", v: "ALLUMÉS", ok: V => V.phares > 0.5 },
			{ t: "Vitesse", v: "SOUS 178 kt", ok: V => V.ias < 178 },
			{ t: "Train", v: "SORTI, 3 VERTS", ok: (V, S) => S.trainSorti },
			{ t: "Volets", v: "TO", ok: V => V.voletsAngle > 8 }
		] },
		{ nom: "ATTERRISSAGE", points: [
			{ t: "Train", v: "3 VERTS", ok: (V, S) => S.trainSorti },
			{ t: "Vitesse", v: "SOUS 122 kt", ok: V => V.ias < 122 },
			{ t: "Volets", v: "LDG", ok: V => V.voletsAngle > 32 },
			{ t: "Vitesse d'approche", v: (V, S) => S.approche + " kt", ok: (V, S) => Math.abs(V.ias - S.approche) <= 5, retenu: true },
			{ t: "Arrondi", v: "3° CABRÉ ENVIRON", ok: (V, S) => S.sol, retenu: true },
			{ t: "Au sol, manette", v: "RALENTI", ok: (V, S) => S.sol && V.manette < 3, retenu: true },
			{ t: "Inverseur", v: "PLUS DE 40 kt" },
			{ t: "Freins", v: "SANS BLOQUER" }
		], note: "REMISE DE GAZ : plein gaz, 10° cabré, volets TO. En montée : train rentré à partir de 90 kt, volets UP à partir de 115 kt." },
		{ nom: "ARRÊT", points: [
			{ t: "Éclats", v: "ÉTEINTS", ok: V => V.eclats < 0.5 },
			{ t: "Compensateurs", v: "PLAGE VERTE", ok: (V, S) => S.trimsOk },
			{ t: "Volets", v: "UP", ok: V => V.voletsAngle < 1 },
			{ t: "Frein de parc", v: "SERRÉ", ok: V => V.freinParc > 0.5 },
			{ t: "Ralenti", v: (V, S, P) => P.repos >= 120 ? "2 min FAITES" : "ENCORE " + minutesTexte(120 - P.repos), ok: (V, S, P) => P.repos >= 120 },
			{ t: "Moteur", v: "COUPÉ", ok: V => V.combustion < 0.5 },
			{ t: "Robinet carburant", v: "FERMÉ", ok: V => V.robinet < 0.5 },
			{ t: "Séparateur inertiel", v: "ARRÊT", ok: V => V.separateur < 0.5 },
			{ t: "Pompe auxiliaire", v: "ARRÊT", ok: V => V.pompe < 0.5 },
			{ t: "Génératrice (inter.)", v: "ARRÊT", ok: V => V.geneInter < 0.5 },
			{ t: "Feux et phares", v: "ÉTEINTS", ok: V => V.feuxNav < 0.5 && V.phares < 0.5 && V.phareRoulage < 0.5 },
			{ t: "Batterie", v: "ARRÊT" }
		] }
	];
	const AVANT = 0, DEMARRAGE = 1, ROULAGE = 2, DECOLLAGE = 3, MONTEE = 4, APPROCHE = 5, ATTERRISSAGE = 6, ARRET = 7;

	/* devine la phase du vol, pour ouvrir la bonne liste sans rien toucher */
	class SuiviPhase {
		constructor() {
			this.n = AVANT;
			this.vol = 0;          /* secondes depuis le decollage */
			this.aVole = false;
			this.aRoule = false;
			this.monte = false;    /* train et volets rentres apres le decollage */
			this.descente = 0;
			this.chauffe = 0;      /* ralenti apres demarrage */
			this.repos = 0;        /* ralenti avant l'arret : Ng 70 % au plus [O] */
			this.voletsRentres = false;
			this.tournait = false;
		}
		maj(V, S, M, dt) {
			this.chauffe = M.tourne ? Math.min(this.chauffe + dt, 600) : 0;
			/* le repos au ralenti reste acquis une fois le moteur coupe */
			if (!S.sol || M.tourne && (!this.tournait || V.ng > 70)) { this.repos = 0; } else if (M.tourne) { this.repos = Math.min(this.repos + dt, 600); }
			this.tournait = M.tourne;
			if (S.sol) {
				this.vol = 0;
				this.monte = false;
				this.descente = 0;
				if (this.aVole) {
					if (V.voletsAngle < 1) { this.voletsRentres = true; }
					if (V.vsol > 40) { this.n = ATTERRISSAGE; } else { this.n = ARRET; }
					/* nouveau depart : volets remis en TO apres avoir ete rentres, ou plein gaz */
					if ((this.voletsRentres && V.voletsIndex > 0.5 && V.vsol < 40) || (V.couple > 60 && V.vs > -50)) { this.aVole = false; }
				} else if (!M.tourne) {
					this.aRoule = false;
					this.n = V.demarreur > 0.5 || V.ng > 5 ? DEMARRAGE : AVANT;
				} else {
					if (V.vsol > 2) { this.aRoule = true; }
					this.n = V.voletsIndex > 0.5 || V.couple > 40 ? DECOLLAGE : this.aRoule || V.freinParc < 0.5 ? ROULAGE : DEMARRAGE;
				}
				return;
			}
			this.vol += dt;
			if (this.vol > 4) { this.aVole = true; this.voletsRentres = false; }
			if (!this.monte && S.trainRentre && V.voletsAngle < 1) { this.monte = true; }
			this.descente = V.vs < -300 ? Math.min(this.descente + dt, 30) : V.vs > 100 ? 0 : this.descente;
			if (!this.monte && this.vol < 90 && V.vs > -200) { this.n = DECOLLAGE; return; }
			if (S.trainSorti && V.hauteur < 1200 && V.vs < 200) { this.n = ATTERRISSAGE; return; }
			if (this.descente > 8 || V.trainLevier > 0.5 || V.voletsIndex > 0.5) { this.n = APPROCHE; return; }
			if (this.n !== APPROCHE || V.vs > 300) { this.n = MONTEE; }
		}
	}
