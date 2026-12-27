	/* ============================== 10 bis. Moteur anime : onglet Live de la page Engine ============================== */
	/* Architecture du PT6E-66XT [O PIM 7.6.1 et 7.6.2, fiche de type UK CAA] : air pris a l'arriere, quatre etages axiaux et un centrifuge, chambre annulaire a flux inverse,
	 * une turbine de generateur de gaz, deux turbines de puissance libres qui tournent en sens inverse, deux echappements vers l'avant, reducteur, helice a cinq pales. Dessin original ; proportions de schema.
	 * Rien n'est calcule ni alloue pendant le mouvement : chaque piece mobile est un seul trace, choisi parmi PHASES traces prepares a l'ouverture. */

	/* variables propres a cet onglet, lues seulement quand il est affiche ; .strict : illisible donne NaN, donc un tiret, jamais un faux zero */
	const VIF_LECTURES = {
		calage: [PRE + "BETA", "number", 2], calageSim: ["PROP BETA:1", "degrees", 2],
		allumage: ["TURB ENG IS IGNITING:1", "bool", 1], lanceur: ["GENERAL ENG STARTER ACTIVE:1", "bool", 1],
		genInter: ["ELECTRICAL GENERATOR SWITCH:1", "bool", 5], genActive: ["ELECTRICAL GENERATOR ACTIVE:1", "bool", 5], genAmps: ["ELECTRICAL GENERATOR AMPS:1", "amperes", 5],
		/* battery.1, BatteriePrincipale : la seule batterie de la 0.7.0 ; battery.2 du cockpit d'essai n'est que la meme, vue par la barre BATT BUS */
		batCharge: ["ELECTRICAL BATTERY ESTIMATED CAPACITY PCT:1", "percent over 100", 5], batNiveau: ["ELECTRICAL BATTERY LEVEL:1", "percent", 5],
		batVolts: ["ELECTRICAL BATTERY VOLTAGE:1", "volts", 5], batAmps: ["ELECTRICAL BATTERY LOAD:1", "amperes", 5], batInter: ["ELECTRICAL MASTER BATTERY:1", "bool", 5], barreVolts: ["ELECTRICAL BUS VOLTAGE:1", "volts", 5]
	};
	for (const cle in VIF_LECTURES) { LECTURES[cle] = VIF_LECTURES[cle]; if (/^(bat|barre)/.test(cle)) { LECTURES[cle].strict = true; } }

	/* signe du courant : positif quand la batterie fournit, negatif quand elle recoit [documentation des SimVars ; pas encore verifie dans le jeu] */
	const SENS_DECHARGE = 1;
	const COURANT_NUL = 0.5;                                         /* A : en dessous, aucun courant [E] */
	const CHARGE_BASSE = 50, CHARGE_FAIBLE = 25;                     /* %, seuils de couleur [E] */

	/* pieces de l'indicateur : rang dans PIECES */
	const PIECE_DE = {};
	PIECES.forEach(p => { PIECE_DE[p.n] = p; });
	const PIECES_MOTEUR = [1, 5, 6, 7, 9, 10].map(n => PIECE_DE[n]);
	/* Etat du moteur, notre indicateur [E], pas une donnee du constructeur : 100 - 0,7 x usure de la piece la plus usee - 0,3 x moyenne des six.
	 * Une moyenne seule cacherait une piece finie, qui suffit a clouer l'avion ; la piece la plus usee seule cacherait un moteur use partout.
	 * La couleur est celle de la piece la plus usee, avec les seuils de la page Service (60 et 85 %) : les deux pages ne se contredisent jamais.
	 * Le resultat est rendu dans un objet garde, sans rien allouer. */
	const ETAT_MOTEUR = { valeur: 100, piece: PIECES_MOTEUR[0], usure: 0, couleur: "vert" };
	function etatMoteur(V) {
		let pire = -1, somme = 0;
		for (let i = 0; i < PIECES_MOTEUR.length; i++) { const u = borner(usureDe(PIECES_MOTEUR[i], V), 0, 100); somme += u; if (u > pire) { pire = u; ETAT_MOTEUR.piece = PIECES_MOTEUR[i]; } }
		ETAT_MOTEUR.usure = pire;
		ETAT_MOTEUR.valeur = borner(100 - 0.7 * pire - 0.3 * somme / PIECES_MOTEUR.length, 0, 100);
		ETAT_MOTEUR.couleur = couleurUsure(pire);
		return ETAT_MOTEUR;
	}

	/* calage montre par notre modele 3D (TBM960_HELICE.xml) : celui du simulateur, ou celui de l'automatisme de drapeau s'il est plus grand */
	const calagePales = V => V.calage > 11 ? Math.max(V.calageSim, V.calage) : V.calageSim;
	const motCalage = a => a > 80 ? "FEATHER" : a < 0 ? "REVERSE" : a < 19.5 ? "BETA" : "FLIGHT";      /* 19,5 : petit pas en vol [O 1.3.1] */

	/* tension : meme regle que l'instrument de secours du cockpit, la barre quand la batterie y est reliee, sinon la batterie seule */
	const tensionBatterie = V => V.batInter > 0.5 && V.barreVolts > 1 ? V.barreVolts : V.batVolts > 1 ? V.batVolts : NaN;
	/* charge en %, NaN si le jeu ne la donne pas */
	let chargeVue = false;
	function chargeBatterie(V) {
		if (V.batCharge > 0 || V.batNiveau > 0) { chargeVue = true; }
		if (V.batCharge > 0) { return borner(V.batCharge > 1.001 ? V.batCharge : 100 * V.batCharge, 0, 100); }
		if (V.batNiveau > 0) { return borner(V.batNiveau, 0, 100); }
		return chargeVue && (V.batCharge === 0 || V.batNiveau === 0) ? 0 : NaN;
	}

	/* ---- traces prepares ---- */
	const PHASES = 24, AXE = 250;
	const nb1 = x => (Math.round(x * 10) / 10).toString();
	/* chevrons regulierement espaces le long de lignes brisees ; le trace n avance de n / PHASES d'intervalle */
	function chevrons(lignes, pas, t) {
		const r = [];
		for (let k = 0; k < PHASES; k++) {
			let s = "";
			lignes.forEach(L => {
				let avant = 0;
				for (let i = 1; i < L.length; i++) {
					const a = L[i - 1], b = L[i], l = Math.sqrt((b[0] - a[0]) * (b[0] - a[0]) + (b[1] - a[1]) * (b[1] - a[1])), ux = (b[0] - a[0]) / l, uy = (b[1] - a[1]) / l;
					for (let m = Math.ceil(avant / pas - k / PHASES); (m + k / PHASES) * pas < avant + l; m++) {
						const d = (m + k / PHASES) * pas - avant, x = a[0] + ux * d, y = a[1] + uy * d;
						if (d < 0) { continue; }
						s += "M" + nb1(x - t * ux - t * uy) + " " + nb1(y - t * uy + t * ux) + "L" + nb1(x) + " " + nb1(y) + "L" + nb1(x - t * ux + t * uy) + " " + nb1(y - t * uy - t * ux);
					}
					avant += l;
				}
			});
			r.push(s || "M0 0");
		}
		return r;
	}
	const miroir = L => L.map(p => [p[0], 2 * AXE - p[1]]);
	/* aubes d'un rotor vu de cote : reperes qui defilent comme sur un tambour. R : [x1, rayon1, x2, rayon2, moyeu, nombre d'aubes sur le demi-tour] ; sens = 1 ou -1 */
	function aubes(rotors, sens) {
		const r = [];
		for (let k = 0; k < PHASES; k++) {
			let s = "";
			rotors.forEach(q => {
				for (let i = 0; i < q[5]; i++) {
					const c = Math.cos(Math.PI * (i + (sens > 0 ? k : PHASES - k) / PHASES) / q[5]);
					if (Math.abs(c) * Math.max(q[1], q[3]) <= q[4]) { continue; }
					s += "M" + q[0] + " " + nb1(AXE + q[1] * c) + "L" + q[2] + " " + nb1(AXE + q[3] * c + (q[4] ? 5 * sens : 0));
				}
			});
			r.push(s || "M0 0");
		}
		return r;
	}
	/* cinq pales vues de cote, en largeur 10 : la largeur vraie, donnee par le calage, est l'echelle du groupe */
	const PALE = 184;
	function pales() {
		const r = [];
		for (let k = 0; k < PHASES; k++) {
			let s = "";
			for (let i = 0; i < 5; i++) {
				const c = Math.cos(2 * Math.PI * (i + k / PHASES) / 5), y = f => nb1(PALE * c * f);
				if (Math.abs(c) < 0.16) { continue; }
				s += "M-5 " + y(0.12) + "L-10 " + y(0.45) + "L-9 " + y(0.85) + "L-4 " + y(1) + "L4 " + y(1) + "L9 " + y(0.85) + "L10 " + y(0.45) + "L5 " + y(0.12) + "Z";
			}
			r.push(s);
		}
		return r;
	}
	/* couleur des gaz de 15 a 1 000 degres : gris froid, rouge sombre, orange, jaune pale. Image de la chaleur, pas une alerte : l'alerte est la couleur du chiffre ITT */
	const CHALEUR = (function () {
		const P = [[0, 70, 82, 96], [250, 96, 84, 92], [450, 168, 52, 40], [650, 226, 84, 30], [850, 250, 146, 50], [1000, 255, 224, 150]], r = [];
		for (let i = 0; i <= 40; i++) { r.push([1, 2, 3].map(c => Math.round(interpoler(P.map(p => [p[0], p[c]]), i * 25))).join(",")); }
		return r;
	})();
	/* deux tables pretes : fleches pleines, conduits transparents */
	const CHALEUR_TRAIT = CHALEUR.map(x => "rgb(" + x + ")"), CHALEUR_FOND = CHALEUR.map(x => "rgba(" + x + ",0.38)");
	/* moitie basse : memes traces, ordonnees retournees autour de l'axe (commandes majuscules M L C H V Z seulement) */
	const renverse = d => d.replace(/([MLCHV])([^A-Z]*)/g, (tout, k, n) => {
		const v = n.trim().split(/[ ,]+/).map(Number);
		return k + (k === "H" ? v : v.map((x, i) => k === "V" || i % 2 ? 2 * AXE - x : x)).join(" ");
	});
	const chaleur = itt => borner(Math.round(itt / 25), 0, 40);

	const VIF_TEXTES = {
		1: "Low oil runs hotter, then loses pressure.", 4: "A worn battery sags on start: ITT peaks higher.", 5: "Every start wears it.", 6: "At 100% the engine does not light up.",
		7: "At 100% fuel bypasses the filter.", 9: "Dirt raises ITT and lowers available torque.", 10: "Wear raises ITT and lowers available torque.", 11: "Worn leading edges add vibration."
	};

	class PageMoteurVif {
		constructor(r, T) {
			this.T = T;
			this.choix = 0;             /* piece touchee ; 0 : la plus usee du moteur */
			this.t = 0; this.echeance = 0;
			this.images = 0;            /* images dessinees, pour la page d'essai */

			/* etat du moteur */
			const e = carte(r, 0, 0, 640, 128, "Engine condition");
			e.setAttribute("nom", "vif-etat");
			this.etat = new Texte(e, "t72 gras d", 380, 2, 236, 84, "-");
			this.etatMot = new Texte(e, "t24 g", 20, 48, 400, 36);
			this.etatBarre = new Barre(e, 20, 94, 596, 18);
			toucher(e, () => this.choisir(0));

			/* batterie : valeurs du simulateur */
			const b = carte(r, 656, 0, 564, 128, "Battery");
			b.setAttribute("nom", "vif-batterie");
			this.batCadre = new Etat(b);
			const pile = boite(b, "cuve", 20, 54, 124, 54);
			boite(b, "borne", 144, 70, 8, 22);
			this.pile = new Barre(pile, 4, 4, 112, 42);
			this.charge = new Texte(b, "t48 gras c", 156, 50, 150, 60, "-");
			this.batEtat = new Texte(b, "t26 gras d", 250, 8, 290, 36);
			this.volts = new Texte(b, "t28 gras d", 310, 46, 110, 36, "-");
			this.amps = new Texte(b, "t28 gras d", 426, 46, 114, 36, "-");
			this.sante = new Texte(b, "t24 d", 310, 84, 230, 32);
			toucher(b, () => this.choisir(4));
			this.releves = [NaN, NaN, NaN, NaN, NaN, NaN, NaN, NaN, NaN]; this.rang = 0; this.releveT = -1e9;

			/* schema */
			const c = carte(r, 0, 144, 1220, 590), s = dessin(c, 0, 0, 1216, 586), sym = (d1, classe) => { const haut = forme(s, "path", classe, { d: d1 }); return [haut, forme(s, "path", classe, { d: renverse(d1) })]; };
			/* carters et conduits, fixes */
			forme(s, "path", "v-air", { d: "M168 458H1030V372H955V446H920H168L150 440V514L168 508H1030V458" });
			forme(s, "path", "v-air", { d: "M150 440L168 458V508L150 514Z" });
			sym("M955 130H1030V222H955Z", "v-air");
			forme(s, "path", "v-carter", { d: "M165 206L205 158H385V342H205L165 294Z" });
			const echappement = sym("M385 142H402C404 112 420 94 452 94H528L518 122H474C462 124 458 132 458 142H575V176H385Z", "v-gaz");
			forme(s, "path", "v-carter", { d: "M575 128H806V160L955 172V328L806 340V372H575Z" });
			sym("M592 146L604 139H722L738 152V178H604L592 170Z", "v-chambre");
			const passage = sym("M738 178C738 200 724 208 712 208H575V184H700C712 184 716 180 716 178Z", "v-gaz");
			forme(s, "path", "v-carter", { d: "M1045 158H1106V342H1045Z" });
			forme(s, "path", "v-boite", { d: "M1112 158H1206V232H1112Z" });
			forme(s, "path", "v-boite", { d: "M1112 262H1206V342H1112Z" });
			/* disques et arbres */
			forme(s, "path", "v-arbre", { d: "M104 238H232V262H104ZM318 241H575V259H318ZM640 241H1045V259H640Z" });
			forme(s, "path", "v-rotor", { d: "M224 172H256V328H224ZM318 180H346V320H318ZM500 184H520V316H500ZM546 188H566V312H546ZM652 194H676V306H652ZM836 190H852V310H836ZM868 186H884V314H868ZM900 182H916V318H900ZM932 178H948V322H932ZM768 140C772 176 790 202 816 206V294C790 298 772 324 768 360Z" });
			forme(s, "path", "v-stator", { d: "M860 180V206M860 294V320M892 176V202M892 298V324M924 174V198M924 302V326M533 180V206M533 294V320M688 188V208M688 292V312" });
			/* carburant (bleu) et huile (violet) */
			forme(s, "path", "v-fuel", { d: "M1160 342V424H612V362" });
			forme(s, "path", "v-huile", { d: "M1076 342V436H200V334" });
			/* traces mobiles */
			const mobile = (classe, traces) => ({ e: new Attribut(forme(s, "path", classe, { d: traces[0] }), "d"), f: traces, p: 0, v: 0 });
			const air = [[158, 483], [992, 483], [992, 312], [822, 302]], haut = [[992, 136], [992, 188], [822, 198]], comprime = [[766, 134], [584, 134], [584, 158]], gaz = [[606, 158], [727, 158], [727, 190], [712, 196], [420, 196], [420, 160], [432, 108], [522, 108]];
			this.mv = {
				froid: mobile("v-flux froid", chevrons([air, haut], 34, 8)), comprime: mobile("v-flux comprime", chevrons([comprime, miroir(comprime)], 26, 5)), gaz: mobile("v-flux", chevrons([gaz, miroir(gaz)], 30, 7)),
				fuel: mobile("v-flux fuel", chevrons([[[1160, 346], [1160, 424], [612, 424], [612, 364]]], 40, 6)), huile: mobile("v-flux huile", chevrons([[[1076, 346], [1076, 436], [200, 436], [200, 340]]], 40, 6)),
				ng: mobile("v-aube", aubes([[934, 72, 946, 72, 26, 8], [902, 68, 914, 68, 26, 8], [870, 64, 882, 64, 26, 8], [838, 60, 850, 60, 26, 8], [772, 104, 812, 44, 0, 9], [654, 56, 674, 56, 20, 7], [700, 9, 764, 9, 0, 2], [960, 9, 1040, 9, 0, 2], [1050, 78, 1100, 78, 0, 8]], 1)),
				np: mobile("v-aube", aubes([[502, 66, 518, 66, 20, 7], [548, 62, 564, 62, 20, 7], [350, 9, 494, 9, 0, 2], [320, 70, 344, 70, 0, 7]], -1)),
				arbre: mobile("v-aube", aubes([[226, 78, 254, 78, 0, 7], [110, 12, 160, 12, 0, 2]], -1))
			};
			this.souffle = [this.mv.froid, this.mv.comprime, this.mv.gaz].map(x => new Etat(x.e.e)); this.liquides = [this.mv.fuel, this.mv.huile].map(x => new Etat(x.e.e));
			this.gazFlux = new Attribut(this.mv.gaz.e.e, "stroke");
			/* helice : largeur donnee par le calage */
			const g = forme(s, "g", "", {});
			this.largeur = new Attribut(g, "transform");
			const P = pales();
			this.pales = { e: new Attribut(forme(g, "path", "v-pale", { d: P[0] }), "d"), f: P, p: 0, v: 0 };
			forme(s, "path", "v-cone", { d: "M24 250C32 226 56 216 104 216V284C56 284 32 274 24 250Z" });
			/* flammes et etincelles */
			this.flammes = ["M606 158C628 142 646 152 672 147C660 156 676 158 690 160C668 164 650 162 634 170C626 164 616 164 606 158Z", "M606 158C624 146 650 146 684 152C668 156 664 160 676 166C652 162 640 168 626 168C620 162 614 162 606 158Z", "M606 158C632 144 640 150 660 146C654 154 682 154 694 156C672 160 662 168 642 166C630 168 618 164 606 158Z"];
			this.flammesBas = this.flammes.map(renverse);
			this.feux = [forme(s, "path", "v-flamme", { d: this.flammes[0] }), forme(s, "path", "v-flamme", { d: this.flammesBas[0] })].map(x => ({ d: new Attribut(x, "d"), vu: new Vu(x, false) }));
			sym("M618 114H632V136H629L625 146L621 136H618Z", "v-bougie");
			this.arcs = new Vu(forme(s, "path", "v-arc", { d: "M625 146L618 154L630 156L622 166M625 354L618 346L630 344L622 334" }), false);
			this.anim = 0;
			/* couleurs ecrites en attribut : une seule liste, seulement quand la chaleur change */
			this.chauds = passage.concat(echappement).map(x => new Attribut(x, "fill"));

			/* chiffres au-dessus, noms au-dessous */
			const chiffre = (x, l, nom) => { etiquette(c, "t24 leg c", x, 6, l, 30, nom); return new Texte(c, "t40 gras c", x, 34, l, 50, "-"); };
			this.couple = chiffre(140, 150, "Torque"); this.np = chiffre(290, 210, "Np"); this.itt = chiffre(566, 190, "ITT"); this.ng = chiffre(786, 180, "Ng"); this.gene = chiffre(1000, 210, "Starter generator");
			[["Gearbox", 215, 150], ["Power turbine", 446, 150], ["Hot section", 638, 140], ["Compressor", 776, 170], ["Air intake", 14, 134]].forEach((q, i) => etiquette(c, "t24 leg c", q[1], i === 1 ? 403 : i === 4 ? 466 : 376, q[2], 30, q[0]));
			const lampe = (x, y, l, t) => new Etat(etiquette(c, "puce lampe t24 gras c", x, y, l, 42, t));
			this.lampeS = lampe(1117, 174, 40, "S"); this.lampeG = lampe(1161, 174, 40, "G");
			etiquette(c, "t26 gras c", 1112, 282, 94, 40, "Filter");
			etiquette(c, "t24 leg g", 20, 528, 80, 42, "FADEC");
			this.voies = [lampe(100, 528, 46, "A"), lampe(152, 528, 46, "B")];
			this.lampeI = lampe(216, 528, 128, "IGNITION");
			/* profil de pale, tourne du calage : trait vertical = a plat, horizontal = drapeau */
			const p = dessin(c, 358, 518, 60, 60);
			trait(p, 30, 2, 30, 58, "s-fin", 1);
			this.profil = new Attribut(forme(p, "path", "v-profil", { d: "M-26 0C-22 -8 -6 -9 26 0C4 4 -20 5 -26 0Z", transform: "translate(30 30)" }), "transform");
			this.calage = new Texte(c, "t26 gras g", 428, 528, 200, 42);
			boite(c, "trait-fuel", 640, 546, 22, 6); etiquette(c, "t24 leg g", 670, 528, 50, 42, "Fuel"); this.debit = new Texte(c, "t28 gras d", 712, 528, 130, 42);
			boite(c, "trait-huile", 866, 546, 22, 6); etiquette(c, "t24 leg g", 896, 528, 40, 42, "Oil"); this.huileP = new Texte(c, "t28 gras d", 930, 528, 132, 42); this.huileT = new Texte(c, "t28 gras d", 1072, 528, 124, 42);

			/* zones a toucher : boites transparentes ; un point de couleur dit l'usure */
			this.zones = [[11, 14, 52, 130, 392], [10, 584, 122, 166, 250], [9, 758, 122, 196, 250], [5, 1106, 90, 104, 146], [7, 1106, 254, 104, 96], [6, 208, 516, 142, 66], [1, 856, 516, 350, 66], [1, 164, 148, 224, 204]].map(q => {
				const z = boite(c, "vif-zone", q[1], q[2], q[3], q[4]);
				z.setAttribute("nom", "vif-piece-" + q[0] + (q[1] === 164 ? "-bis" : ""));
				toucher(z, () => this.choisir(q[0]));
				return { n: q[0], piece: PIECE_DE[q[0]], e: new Etat(z), point: new Etat(boite(z, "vif-point", q[0] === 11 ? 6 : q[3] - 22, 4, 14, 14)) };
			});

			/* piece choisie */
			const d = carte(r, 0, 750, 1220, 114);
			this.nom = new Texte(d, "t32 gras g", 20, 12, 440, 44);
			this.mot = new Texte(d, "t24 leg g", 20, 62, 560, 34);
			this.usure = new Texte(d, "t40 gras d", 600, 28, 150, 56);
			this.barre = new Barre(d, 776, 48, 180, 16);
			new Bouton(d, 980, 23, 220, 64, "vif-entretien", "Service page", () => T.ouvrir(PAGE.entretien));
		}
		choisir(n) { this.choix = n; this.maj(this.T.V, 0); }

		/* sens reel du courant, lu sur la charge elle-meme en huit secondes : 1 monte, -1 descend, 0 inconnu */
		tendance(charge, t) {
			const R = this.releves, n = R.length;
			if (t - this.releveT > 3000) { for (let i = 0; i < n; i++) { R[i] = NaN; } this.sens = 0; }
			if (t - this.releveT < 990) { return this.sens; }
			this.releveT = t; R[this.rang] = charge; this.rang = (this.rang + 1) % n;
			const ecart = charge - R[this.rang];
			this.sens = ecart > 0.004 ? 1 : ecart < -0.004 ? -1 : 0;
			return this.sens;
		}
		majBatterie(V) {
			const sources = (V.batInter > 0.5) + 2 * (V.parc > 0.5) + 4 * (V.lanceur > 0.5) + 8 * !!this.gen;
			if (sources !== this.sources) { this.sources = sources; this.releves.fill(NaN); this.sens = 0; }
			const c = chargeBatterie(V), lu = connu(c), v = tensionBatterie(V), sens = lu ? this.tendance(c, this.T.horloge) : 0, a = V.batAmps * SENS_DECHARGE, courant = connu(a) && Math.abs(a) > COURANT_NUL;
			const decharge = sens ? sens < 0 : courant && a > 0, chargeOui = sens ? sens > 0 : courant && a < 0, source = V.parc > 0.5 || this.gen;
			this.charge.mettre(lu ? Math.round(c) + "%" : "-", !lu ? "gris" : c < CHARGE_FAIBLE ? "rouge" : c < CHARGE_BASSE ? "ambre" : "vert");
			this.pile.maj(lu ? c : 0, !lu ? "gris" : c < CHARGE_FAIBLE ? "rouge" : c < CHARGE_BASSE ? "ambre" : "vert");
			this.volts.mettre(connu(v) ? dec(v, 1) + " V" : "-", connu(v) ? "blanc" : "gris");
			/* batterie en charge : le systeme electrique recent peut ne pas donner son courant ; un tiret, pas un zero */
			this.amps.mettre(courant ? (decharge ? "-" : "+") + dec(Math.abs(a), 0) + " A" : !connu(a) || sens || source ? "-" : "0 A", courant ? "blanc" : "gris");
			this.batEtat.mettre(!lu ? "NO DATA" : chargeOui ? "CHARGING" : decharge ? "DISCHARGING" : c >= 99.5 ? "FULL" : V.batInter < 0.5 ? "SWITCHED OFF" : V.parc > 0.5 ? "GPU ON" : this.gen ? "GENERATOR ON" : "NO CURRENT", !lu ? "gris" : chargeOui ? "vert" : decharge ? "ambre" : "blanc");
			this.sante.mettre(V.usure > 0.5 ? "Health " + Math.round(100 - borner(V.uBatt, 0, 100)) + "%" : "Wear is off", V.usure > 0.5 ? (couleurUsure(V.uBatt) === "vert" ? "leg" : couleurUsure(V.uBatt)) : "gris");
		}
		majUsure(V) {
			const actif = V.usure > 0.5, relie = this.T.relie, E = etatMoteur(V), sans = !relie || !actif;
			this.etat.mettre(sans ? "-" : Math.round(E.valeur) + "%", sans ? "gris" : E.couleur);
			this.etatMot.mettre(!relie ? "No system data" : !actif ? "Wear simulation is off" : E.usure < 1 ? "All parts as new" : "Most worn: " + E.piece.nom, !relie || !actif ? "ambre" : "leg");
			this.etatBarre.maj(sans ? 0 : E.valeur, sans ? "gris" : E.couleur);
			const n = this.choix || E.piece.n, p = PIECE_DE[n], u = usureDe(p, V);
			for (let i = 0; i < this.zones.length; i++) { const z = this.zones[i]; z.e.mettre(z.n === this.choix ? "choisi" : ""); z.point.mettre(sans ? "gris" : couleurUsure(usureDe(z.piece, V))); }
			this.batCadre.mettre(this.choix === 4 ? "choisi" : "");
			this.nom.mettre(this.choix ? p.nom : sans ? "Engine wear" : p.nom + ", most worn");
			this.mot.mettre(sans ? (relie ? "Turn wear on in the Service page." : "Airplane systems not connected.") : VIF_TEXTES[n]);
			this.usure.mettre(sans ? "-" : p.d ? p.d(V) : Math.round(u) + "%", sans ? "gris" : couleurUsure(u));
			this.barre.maj(sans ? 0 : u, sans ? "gris" : couleurUsure(u));
		}
		/* dix fois par seconde : chiffres, couleurs, vitesses ; rien de tout cela ne depend du mouvement */
		maj(V, n) {
			const q = couleursMoteur(V), M = this.mv, ng = borner(V.ng, 0, 110), np = borner(V.regime, 0, 2200), feu = V.feu > 0.5, lance = V.lanceur > 0.5, F = PHASES / 1000;
			this.couple.mettre(dec(V.couple, 0) + "%", q.couple);
			this.itt.mettre(milliers(V.itt) + " \u00b0C", q.itt);
			this.ng.mettre(dec(V.ng, 1) + "%", q.ng);
			this.np.mettre(milliers(5 * Math.round(V.regime / 5)) + " RPM", q.regime);
			/* vitesses en images par milliseconde, tres ralenties : moins d'un demi-intervalle par image, donc jamais d'effet stroboscopique */
			const vg = ng < 0.5 ? 0 : F * 1.3 * ng / 100, vp = np < 5 ? 0 : F * 1.2 * np / 1925;
			M.ng.v = vg; M.froid.v = M.comprime.v = M.gaz.v = 1.2 * vg; M.np.v = vp; M.arbre.v = 0.6 * vp;
			this.pales.v = np < 5 ? 0 : F * 2.2 * np / 1925;
			M.fuel.v = V.debit > 0.5 ? F * (0.3 + borner(V.debit, 0, 90) / 90) : 0;
			M.huile.v = V.huileP > 5 ? F * 0.8 * borner(V.huileP / 120, 0.1, 1.2) : 0;
			const souffle = vg ? "" : "arret";
			for (let i = 0; i < 3; i++) { this.souffle[i].mettre(souffle); }
			this.liquides[0].mettre(M.fuel.v ? "" : "arret"); this.liquides[1].mettre(M.huile.v ? "" : "arret");
			const h = chaleur(V.itt);
			this.gazFlux.mettre(CHALEUR_TRAIT[h]);
			for (let i = 0; i < this.chauds.length; i++) { this.chauds[i].mettre(CHALEUR_FOND[h]); }
			this.feux[0].vu.mettre(feu); this.feux[1].vu.mettre(feu);
			this.allume = V.allumage > 0.5;
			if (!this.allume) { this.arcs.mettre(false); }
			this.lampeI.mettre(this.allume ? "travaille" : "");
			/* la generatrice donne au-dessus de Ng 40 %, demarreur coupe : l'etat du jeu reste a 1 interrupteur coupe, meme regle que l'instrument de secours */
			this.gen = !lance && V.genInter > 0.5 && V.genActive > 0.5 && V.ng > 40;
			this.lampeS.mettre(lance ? "travaille" : ""); this.lampeG.mettre(this.gen ? "bon" : "");
			this.gene.mettre(lance ? "START" : this.gen ? (Math.abs(V.genAmps) >= 0.5 ? dec(Math.abs(V.genAmps), 0) + " A" : "ON") : "OFF", lance ? "cyan" : this.gen ? "vert" : "gris");
			if (n % 2) { return; }
			const a = calagePales(V), sin = Math.abs(Math.sin(a * Math.PI / 180)), sous = etatFadec(V) > 0;
			this.largeur.mettre("translate(84 " + AXE + ") scale(" + (Math.round(4 + 24 * sin) / 10) + " 1)");
			this.profil.mettre("translate(30 30) rotate(" + (90 - Math.round(a)) + ")");
			this.calage.mettre(Math.round(a) + "\u00b0 " + motCalage(a), a < 0 ? "ambre" : "blanc");
			this.voies[0].mettre(sous && V.voie <= 1.5 ? "bon" : ""); this.voies[1].mettre(sous && V.voie > 1.5 ? "bon" : "");
			this.debit.mettre(milliers(nVolume(V.debit)) + (litres() ? " L/h" : " GPH"), "blanc");
			this.huileP.mettre(dec(V.huileP, 0) + " psi", q.huileP); this.huileT.mettre(dec(V.huileT, 0) + " \u00b0C", q.huileT);
			if (n % 5 === 0 || n % 10 === 4) { this.majBatterie(V); this.majUsure(V); }
		}
		avancer(m, ms) { if (m.v) { m.p = (m.p + m.v * ms) % PHASES; m.e.mettre(m.f[Math.floor(m.p)]); } }
		/* mouvement, 30 images par seconde au plus : choisit des traces deja prets, sans lecture du simulateur ni allocation */
		animer(t) {
			/* echeances fixes : une image un peu en retard ne fait pas sauter la suivante */
			if (t < this.echeance) { return; }
			const ms = Math.min(t - this.t, 100), M = this.mv;
			this.echeance = Math.max(this.echeance + 33.34, t);
			this.t = t; this.images++;
			this.avancer(M.froid, ms); this.avancer(M.comprime, ms); this.avancer(M.gaz, ms); this.avancer(M.fuel, ms); this.avancer(M.huile, ms);
			this.avancer(M.ng, ms); this.avancer(M.np, ms); this.avancer(M.arbre, ms); this.avancer(this.pales, ms);
			this.anim += ms;
			if (this.anim >= 90) {
				this.anim = 0; this.pas = ((this.pas || 0) + 1) % 6;
				if (this.feux[0].vu.v) { const f = this.pas % 3; this.feux[0].d.mettre(this.flammes[f]); this.feux[1].d.mettre(this.flammesBas[f]); }
				if (this.allume) { this.arcs.mettre(this.pas % 2 === 0); }
			}
		}
	}
	PageMoteurVif.cles = ["couple", "huileP", "huileT", "debit", "voie", "trq103", "itt850", "itt900", "ng104", "np2030", "usure"].concat(Object.keys(VIF_LECTURES));

	/* page Engine : deux onglets dans le bandeau, Live d'abord ; Gauges est la page d'avant, telle quelle. Le choix dure jusqu'au rechargement de la tablette */
	const ONGLETS_MOTEUR = ["Live", "Gauges"];
	let ongletMoteur = 0;
	class PageMoteurs {
		constructor(r, T) { this.r = r; this.T = T; this.sous = [null, null]; this.montrer(); }
		montrer() {
			const i = ongletMoteur;
			if (!this.sous[i]) { const z = boite(this.r, "page", 0, 0, 1220, 864); this.sous[i] = { p: new (i ? PageMoteur : PageMoteurVif)(z, this.T), vu: new Vu(z, true) }; }
			this.sous.forEach((s, j) => { if (s) { s.vu.mettre(j === i); } });
		}
		choisir(i) { if (i === ongletMoteur) { return; } ecranChange(); ongletMoteur = i; this.montrer(); this.T.lecteur.choisir(PageMoteurs.cles); this.maj(this.T.V, 0); }
		maj(V, n) { this.sous[ongletMoteur].p.maj(V, n); }
		animer(t) { if (ongletMoteur === 0) { this.sous[0].p.animer(t); } }
	}
	Object.defineProperty(PageMoteurs, "cles", { get: () => ongletMoteur ? PageMoteur.cles : PageMoteurVif.cles });
