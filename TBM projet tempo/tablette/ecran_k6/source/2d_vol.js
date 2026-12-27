	/* ============================== 9 quater. Plan importe, chargement, fiches de performances ============================== */

	/* Aucun dessin ici : ces trois objets vivent plus longtemps que les pages, refaites a chaque changement d'unites. Essais : essai/verifie_vol.js. */

	const INUTILISABLE = 4.5, DENSITE = 6.7;          /* gallons inutilisables par reservoir [O 2.3.2] ; livres par gallon : valeur du jeu, meme choix que chargement() */
	const PILOTE_DEFAUT = 170;                        /* lb [E] : masse d'une personne dans les simulateurs ; reglable avant de charger */
	const PASSAGER_DEFAUT = 175;                      /* lb [E] : valeur habituelle de SimBrief ; le plan ou l'avion l'emporte s'ils la donnent */
	const PLACES_PASSAGERS = 5;                       /* siege copilote et quatre sieges de cabine */
	const PERSONNE_MINI = 90;                         /* lb [E] : en dessous, le bouton - vide le siege copilote d'un coup, et une moyenne de plan n'est pas prise pour la masse du pilote. Ne sert jamais a oublier quelqu'un */
	const personne = w => w >= PERSONNE_MINI && w <= 300;
	const OCCUPE = 0.5;                               /* lb : au-dessus, un siege n'est pas vide, comme sur la page Weight ; un enfant de 60 lb compte */
	/* le jeu LIT le carburant utilisable (FUELSYSTEM TANK QUANTITY) mais l'ECRIT avec les 4,5 gal inutilisables de chaque reservoir [mesure : 84,05 ecrits, 79,55 relus] */
	const utilisable = V => Math.max(0, V.gauche) + Math.max(0, V.droite);

	/* ---------- plan garde d'une page a l'autre ---------- */

	/* memoire du jeu : GetStoredData et SetStoredData viennent de /JS/dataStorage.js. Sans elles, le plan vit jusqu'a la fin de la page. L'identifiant n'y est jamais ecrit */
	const Memoire = {
		cle: "TBM960_TABLETTE_PLAN",
		prete() { return typeof GetStoredData === "function" && typeof SetStoredData === "function"; },
		lire() { try { return GetStoredData(this.cle); } catch (e) { return null; } },
		ecrire(t) { try { SetStoredData(this.cle, t); } catch (e) { /* le plan reste a l'ecran */ } }
	};
	const POINTS_GARDES = 150;
	const CHAMPS_PLAN = { vol: "t", immat: "t", type: "t", date: "n", uniteRecue: "t", route: "t", niveau: "n", distance: "n", duree: "n", bloc: "n", ventMoyen: "n", ecartIsa: "n", passagers: "n", massePassager: "n", bagages: "n", fret: "n", charge: "n" };
	const CHAMPS_TERRAIN = { icao: "t", nom: "t", piste: "t", altitude: "n", lat: "n", lon: "n", metar: "t", taf: "t" };
	const CHAMPS_MASSES = { vide: "n", sans: "n", decollage: "n", atterrissage: "n", maxSans: "n", maxDecollage: "n", maxAtterrissage: "n" };
	const CHAMPS_CARBURANT = { bloc: "n", roulage: "n", etape: "n", degagement: "n", reserve: "n", imprevu: "n", extra: "n", mini: "n", atterrissage: "n" };
	const CHAMPS_POINT = { nom: "t", voie: "t", niveau: "n", distance: "n", temps: "n", carburant: "n", cap: "n", ventDe: "n", vent: "n" };

	/* ne garde que les champs connus, chacun dans sa sorte ; le reste vaut null */
	function trier(o, champs) {
		const r = {};
		for (const c in champs) { const x = o && typeof o === "object" ? o[c] : null; r[c] = champs[c] === "t" ? (typeof x === "string" ? x : null) : connu(x) ? Math.round(x * 100) / 100 : null; }
		return r;
	}
	const trierPlan = p => Object.assign(trier(p, CHAMPS_PLAN), {
		depart: trier(p.depart, CHAMPS_TERRAIN), arrivee: trier(p.arrivee, CHAMPS_TERRAIN), degagement: p.degagement ? trier(p.degagement, CHAMPS_TERRAIN) : null,
		masses: trier(p.masses, CHAMPS_MASSES), carburant: trier(p.carburant, CHAMPS_CARBURANT), points: (p.points || []).slice(0, POINTS_GARDES).map(q => trier(q, CHAMPS_POINT)),
		pointsAnnonces: p.pointsAnnonces || (p.points || []).length
	});
	const reduirePlan = p => JSON.stringify({ v: 1, plan: trierPlan(p) });
	/* null si le texte garde n'est pas un plan entier */
	function relirePlan(t) {
		if (typeof t !== "string" || !t) { return null; }
		try {
			const o = JSON.parse(t), p = o && o.v === 1 ? trierPlan(o.plan) : null;
			return p && p.depart.icao && p.arrivee.icao ? p : null;
		} catch (e) { return null; }
	}

	/* TBM9 : code OACI commun aux TBM 900 a 960. "" si le plan est bien pour cet avion */
	const autreAvion = type => !type ? "No airplane type in this plan" : /^TBM[ -]?9(60)?$/i.test(type) ? "" : "Made for a " + type.slice(0, 8) + ", not a TBM 960";
	/* age du plan : [texte, couleur] ; plus d'un jour : ambre [E] */
	function agePlan(date, maintenant) {
		if (!connu(date)) { return ["date unknown", "leg"]; }
		const m = Math.floor((maintenant - date) / 60);
		return [m < -5 ? "dated in the future" : m < 1 ? "made just now" : m < 60 ? "made " + m + " min ago" : m < 2880 ? "made " + Math.floor(m / 60) + " h ago" : "made " + Math.floor(m / 1440) + " days ago", m < -5 || m >= 1440 ? "ambre" : "leg"];
	}

	/* ce que le pilote peut faire apres une erreur de l'import ; les erreurs sont celles de DIT, dans 2b_simbrief.js */
	function aideImport(erreur) {
		return /Pilot ID/.test(erreur) ? "Check it in Settings, 3rd Party Programs." : /^No (connection|reply)/.test(erreur) ? "Check your internet connection, then try again."
			: /^Flight plan without|cannot be read/.test(erreur) ? "Generate the plan again on simbrief.com, then import it." : /canceled/.test(erreur) ? "Import it again when you are ready."
			: erreur && !/^No flight plan/.test(erreur) ? "Try again in a moment." : "Create your flight on simbrief.com, then import it here.";
	}
	/* texte coupe entre les mots, en morceaux de n signes au plus ; rien n'est perdu */
	function troncons(t, n) {
		const r = [];
		let l = "";
		t.split(" ").forEach(m => { if (l && l.length + 1 + m.length > n) { r.push(l); l = m; } else { l = l ? l + " " + m : m; } while (l.length > n) { r.push(l.slice(0, n)); l = l.slice(n); } });
		if (l || !r.length) { r.push(l); }
		return r;
	}

	class Vol {
		constructor() { this.plan = null; this.erreur = ""; this.occupe = false; this.annuler = null; this.version = 0; this.essais = 0; this.onglet = 0; this.debut = 0; this.station = 0; this.troncon = 0; this.verdict = null; }
		/* une seule demande par appui. fini(r) apres la reponse ; garder = faux : la page Settings verifie l'identifiant sans remplacer le plan */
		telecharger(id, garder, fini) {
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
		effacer() { this.plan = null; this.erreur = ""; this.debut = 0; this.version++; Memoire.ecrire(""); }
		/* le jeu ne rend ses donnees gardees qu'un moment apres l'ouverture de la page : essaye chaque seconde, pendant 30 s au plus */
		restaurer() {
			if (this.essais >= 30 || this.plan) { return; }
			this.essais++;
			if (!Memoire.prete()) { return; }
			const p = relirePlan(Memoire.lire());
			if (p) { this.prendre(p); this.essais = 30; }
		}
	}

	/* ---------- chargement : ce qui est montre avant d'etre ecrit ---------- */

	const CHARGE = 0, CARBURANT = 1, TOUT = 2;
	/* saisies du chargement, en livres, gallons utilisables ou personnes. k : unite interne vers unite affichee ; a : pas, dans l'unite affichee */
	const facteurMasse = () => kg() ? KILO : 1, facteurVolume = () => litres() ? LITRES : 1;
	const SAISIES = {
		pilote: { nom: "Pilot", unite: uniteMasse, k: facteurMasse, a: () => kg() ? 5 : 10, min: 0, max: 300 },
		copilote: { nom: "Copilot", unite: uniteMasse, k: facteurMasse, a: () => kg() ? 5 : 10, min: 0, max: 300 },
		passagers: { nom: "Passengers", unite: () => "", k: () => 1, a: () => 1, min: 0, max: 9 },
		massePassager: { nom: "Each passenger", unite: uniteMasse, k: facteurMasse, a: () => kg() ? 5 : 10, min: 0, max: 300 },
		bagages: { nom: "Baggage", unite: uniteMasse, k: facteurMasse, a: () => kg() ? 5 : 10, min: 0, max: 990 },
		gallons: { nom: "Usable fuel", unite: uniteVolume, k: facteurVolume, a: () => litres() ? 20 : 5, min: 0, max: 2 * RESERVOIR },
		etape: { nom: "Trip fuel", unite: uniteVolume, k: facteurVolume, a: () => litres() ? 20 : 5, min: 0, max: 2 * RESERVOIR }
	};

	class Charge {
		constructor() { this.source = "avion"; this.mode = TOUT; this.v = {}; this.roulage = null; this.fret = 0; this.bagagesPlan = null; this.plan = null; this.moyenne = 0; this.sansPilote = false; }
		/* pilote : ce qui est deja sur le siege ; SimBrief ne connait ni le pilote ni le copilote. sansPilote : siege vide, une masse courante est proposee, et c'est dit */
		depuisPlan(p, V, mode) {
			const q = p.carburant, g = x => x === null ? null : x / DENSITE;
			this.source = "plan"; this.mode = mode; this.plan = p; this.roulage = q.roulage; this.fret = p.fret || 0; this.moyenne = 0;
			/* six personnes ou plus : l'avion n'a que cinq places de passager, le plan compte donc le pilote */
			const compte = this.compte = p.passagers > PLACES_PASSAGERS && personne(p.massePassager);
			this.v = {
				pilote: compte ? p.massePassager : V.s1 > OCCUPE ? V.s1 : PILOTE_DEFAUT, copilote: 0, passagers: compte ? p.passagers - 1 : p.passagers, massePassager: p.massePassager,
				bagages: p.bagages === null && p.fret === null ? null : (p.bagages || 0) + (p.fret || 0), gallons: g(q.bloc), etape: g(q.etape)
			};
			this.bagagesPlan = this.v.bagages; this.sansPilote = !compte && !(V.s1 > OCCUPE);
		}
		depuisAvion(V, mode) {
			/* chaque siege occupe compte, meme par un enfant ; une seule masse par passager : leur moyenne, donc le meme total */
			const gens = [3, 4, 5, 6].map(i => V["s" + i]).filter(w => w > OCCUPE);
			this.source = "avion"; this.mode = mode; this.plan = null; this.roulage = null; this.fret = 0; this.bagagesPlan = null; this.compte = false;
			const moyenne = gens.length ? gens.reduce((a, b) => a + b, 0) / gens.length : PASSAGER_DEFAUT;
			this.moyenne = gens.length > 1 && Math.max.apply(null, gens) - Math.min.apply(null, gens) > 1 ? moyenne : 0; this.sansPilote = !(V.s1 > OCCUPE);
			this.v = {
				pilote: V.s1 > OCCUPE ? V.s1 : PILOTE_DEFAUT, copilote: V.s2 > OCCUPE ? V.s2 : 0, passagers: gens.length,
				massePassager: moyenne, bagages: V.s7 + V.s8, gallons: Math.round(utilisable(V)), etape: null
			};
		}
		/* cran suivant ; un siege vide passe directement a une masse credible, et inversement */
		pas(cle, s) {
			const d = SAISIES[cle], k = d.k(), x = this.v[cle] === null ? 0 : this.v[cle];
			let y = cran(x * k, d.a(), s) / k;
			if (cle === "copilote") { y = s > 0 && !x ? PILOTE_DEFAUT : s < 0 && y < PERSONNE_MINI ? 0 : y; }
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
		/* { R : resultat de SimBrief.repartir ou controler, postes et gallons : ce que l'avion aura, ecrits ou deja la } */
		proposer(V) {
			const v = this.v, ici = [1, 2, 3, 4, 5, 6, 7, 8].map(i => V["s" + i]), lb = g => g === null ? null : g * DENSITE, carburant = this.mode === CHARGE ? utilisable(V) : v.gallons;
			const o = { gallons: carburant, etapeLb: lb(v.etape), roulageLb: this.roulage };
			const R = this.mode === CARBURANT ? SimBrief.controler(Object.assign(o, { postes: ici })) : SimBrief.repartir(Object.assign(o, { pilote: v.pilote, copilote: v.copilote, passagers: v.passagers, massePassager: v.massePassager, bagages: v.bagages }));
			return { R: R, postes: R.postes, gallons: this.mode === CHARGE ? [V.gauche + INUTILISABLE, V.droite + INUTILISABLE] : R.gallons };
		}
	}

	/* ce que le jeu n'a pas pris, une seconde apres l'ecriture : [] si tout y est. 1 lb et 0,5 gal de tolerance : le moteur peut tourner */
	function ecartsCharge(V, postes, gallons) {
		const r = [];
		if (postes) { postes.forEach((w, i) => { const x = V["s" + (i + 1)]; if (Math.abs(x - w) > 1) { r.push(POSTES[i].nom + " " + masse(x) + ", not " + masse(w)); } }); }
		if (gallons) { gallons.forEach((g, i) => { const x = i ? V.droite : V.gauche, u = g - INUTILISABLE; if (Math.abs(x - u) > 0.5) { r.push((i ? "Right tank " : "Left tank ") + volume(x) + ", not " + volume(u)); } }); }
		return r;
	}

	/* ---------- fiches de performances : une au decollage, une a l'atterrissage ---------- */

	const pasLongueur = () => metres() ? 50 : 100, facteurLongueur = () => metres() ? METRE : 1;
	/* saisies : bloc, nom, unite interne vers unite affichee, pas, limites dans l'unite interne ; signe : les valeurs negatives existent */
	const CHAMPS = {
		longueur: { bloc: "piste", nom: "Runway length", unite: uniteLongueur, k: facteurLongueur, a: pasLongueur, min: 500, max: 20000 },
		cap: { bloc: "piste", nom: "Runway heading, true", unite: () => "\u00b0", k: () => 1, a: () => 1, min: 1, max: 360 },
		altitude: { bloc: "piste", nom: "Runway elevation", unite: () => "ft", k: () => 1, a: () => 10, min: -1500, max: 15000, signe: true },
		de: { bloc: "air", nom: "Wind from, true", unite: () => "\u00b0", k: () => 1, a: () => 10, min: 0, max: 360 },
		vent: { bloc: "air", nom: "Wind speed", unite: () => "kt", k: () => 1, a: () => 1, min: 0, max: 99 },
		axe: { bloc: "air", nom: "Headwind (- is tailwind)", unite: () => "kt", k: () => 1, a: () => 1, min: -50, max: 99, signe: true },
		travers: { bloc: "air", nom: "Crosswind", unite: () => "kt", k: () => 1, a: () => 1, min: 0, max: 99 },
		temp: { bloc: "air", nom: "Temperature", unite: () => "\u00b0C", k: () => 1, a: () => 1, min: -60, max: 60, signe: true },
		qnh: { bloc: "air", nom: "QNH", unite: () => "hPa", k: () => 1, a: () => 1, min: 850, max: 1085 },
		altP: { bloc: "air", nom: "Pressure altitude", unite: () => "ft", k: () => 1, a: () => 100, min: -2000, max: 15000, signe: true },
		masse: { bloc: "avion", nom: "Weight", unite: uniteMasse, k: facteurMasse, a: () => kg() ? 20 : 50, min: 4784, max: 7650 }
	};
	const MOUILLEE = 3, GLISSANTE = 5;                /* indices de PISTES qui ne viennent que du pilote */

	const nouvelleFiche = sens => ({
		sens: sens,
		piste: { source: "", dit: "", ton: "leg", attend: 0, terrain: null, conseil: "", icao: "", nom: "", surface: "", longueur: null, cap: null, altitude: null, altitudeMain: false, pente: null, etat: 0, etatMain: false },
		air: { source: "", dit: "", ton: "leg", attend: 0, icao: "", autour: false, de: null, vent: null, rafales: null, variable: false, axe: null, travers: null, composantes: false, temp: null, qnh: null, altP: null, directe: false, altMain: false },
		avion: { source: "sim", dit: "", ton: "leg", attend: 0, masse: null, separateur: null }
	});
	/* milles nautiques, la Terre prise plate : assez juste pour savoir si l'avion est sur ce terrain */
	const milles = (a, b, c, d) => { const y = (c - a) * 60, x = (((d - b + 540) % 360 + 360) % 360 - 180) * 60 * Math.cos((a + c) / 2 * Math.PI / 180); return Math.sqrt(x * x + y * y); };
	const heureZ = s => { const m = Math.floor(s / 60); return deux(Math.floor(m / 60) % 24) + ":" + deux(m % 60) + "Z"; };

	class Fiches {
		constructor(V) { this.V = V; this.sens = "decollage"; this.f = { decollage: nouvelleFiche("decollage"), atterrissage: nouvelleFiche("atterrissage") }; this.jeton = 0; this.version = 0; this.ouverte = false; }
		get ici() { return this.f[this.sens]; }

		/* un bloc attend une reponse du jeu ; si le pilote change d'avis entre-temps, la reponse est ignoree */
		/* duPlan : la demande vient du plan ; si le plan change avant la reponse, elle est refaite */
		attendre(b, dit, duPlan) { b.attend = ++this.jeton; b.duPlan = !!duPlan; b.dit = dit; b.ton = "cyan"; this.version++; return b.attend; }
		dire(b, dit, ton) { b.attend = 0; b.dit = dit; b.ton = ton || "leg"; this.version++; }
		recu(b, jeton, erreur, suite) {
			if (b.attend !== jeton) { return; }
			if (erreur) { this.dire(b, erreur, "ambre"); } else { suite(); }
		}

		/* ---- piste ---- */
		/* piste conseillee quand l'avion n'est devant aucune : le plus de vent de face, a 5 kt pres, puis la plus longue ; les surfaces sans chiffre au manuel en dernier */
		conseiller(terrain, F) {
			/* le vent d'un autre terrain ne conseille rien */
			const a = F.air, vent = connu(a.de) && a.vent >= 5 && !a.variable && !a.composantes && (a.source === "main" || !a.icao || a.icao === terrain.icao);
			let x = null;
			terrain.pistes.forEach(p => {
				const n = [p.piste === null ? 0 : 1, vent ? Math.round(ventPiste(a.de, a.vent, p.capVrai, false).axe / 5) : 0, this.longueurDe(p, F.sens)];
				if (!x || n[0] > x.n[0] || (n[0] === x.n[0] && (n[1] > x.n[1] || (n[1] === x.n[1] && n[2] > x.n[2])))) { x = { p: p, n: n }; }
			});
			return { p: x.p, pourquoi: vent ? "best for the wind" : "longest" };
		}
		longueurDe(p, sens) { return sens === "atterrissage" ? p.longueurAtterrissage : p.longueur; }
		poserPiste(F, p) {
			const b = F.piste, dure = p.piste === 0;
			b.nom = p.nom; b.surface = p.surface; b.longueur = this.longueurDe(p, F.sens); b.cap = p.capVrai; b.altitude = p.altitude !== null ? p.altitude : b.terrain.altitude; b.altitudeMain = false; b.pente = p.pente;
			/* mouille ou glissant ne se devine pas : ce que le pilote a choisi reste, tant que la piste est en dur */
			if (!(b.etatMain && dure && (b.etat === MOUILLEE || b.etat === GLISSANTE))) { b.etat = p.piste; b.etatMain = false; }
		}
		poserTerrain(F, terrain, p, source, dit) {
			const b = F.piste;
			b.terrain = terrain; b.icao = terrain.icao; b.source = source; b.conseil = p ? "" : dit;
			this.poserPiste(F, p || terrain.pistes[0]);
			this.dire(b, dit, "leg");
			this.airSuit(F);
			this.reconseiller(F);
		}
		/* le vent vient d'arriver : la piste conseillee suit, sauf si le pilote ou le plan l'a choisie */
		reconseiller(F) {
			const b = F.piste;
			if (!b.conseil || !b.terrain || b.attend) { return; }
			const c = this.conseiller(b.terrain, F);
			if (c.p.nom !== b.nom) { this.poserPiste(F, c.p); }
			this.dire(b, b.conseil + ", " + c.pourquoi, "leg");
		}
		/* l'avion est pose sur le terrain de la fiche, ou aucun terrain n'est encore choisi */
		surPlace(F) { const V = this.V, t = F.piste.terrain; return V.sol > 0.5 && (t ? milles(V.lat, V.lon, t.lat, t.lon) < 5 : !F.piste.icao); }
		/* l'air suit le terrain : la meteo du simulateur est redemandee pour le nouveau terrain, et l'altitude-pression de l'avion ne sert que la ou il est */
		airSuit(F) {
			const a = F.air, ici = this.surPlace(F);
			if (a.autour && ici) { a.icao = F.piste.icao; return; }
			if (a.source === "sim" && a.icao !== F.piste.icao) { this.airSim(F); }
			else if (a.source === "main" && a.autour) { a.autour = false; if (!a.altMain) { a.directe = false; a.altP = null; } }
		}
		pisteSim() {
			const F = this.ici, b = F.piste, V = this.V, lat = V.lat, lon = V.lon, cap = V.capVrai, vol = V.sol < 0.5, j = this.attendre(b, "Looking for the airport...");
			Terrains.proche(lat, lon, r => this.recu(b, j, r.erreur, () => this.poserTerrain(F, r.terrain, pisteDuMoment(r.terrain, lat, lon, cap, vol), "sim", "Nearest airport")));
		}
		/* terrain tape au clavier : ses pistes viennent aussi du simulateur */
		pisteCode(icao) {
			const F = this.ici, b = F.piste, j = this.attendre(b, "Loading " + icao + "...");
			Terrains.charger(icao, r => this.recu(b, j, r.erreur, () => this.poserTerrain(F, r.terrain, null, "sim", "Your choice")));
		}
		pistePlan(plan) {
			const F = this.ici, b = F.piste;
			if (!plan) { this.dire(b, "No SimBrief plan imported", "ambre"); return; }
			const T = F.sens === "decollage" ? plan.depart : plan.arrivee, voulue = String(T.piste || "").toUpperCase().replace(/^RWY? ?/, "").replace(/^(\d)(?!\d)/, "0$1"), j = this.attendre(b, "Loading " + T.icao + "...", true);
			Terrains.charger(T.icao, r => {
				if (b.attend !== j) { return; }
				if (r.erreur) {
					/* le plan ne donne ni la longueur ni le cap de la piste : on ne garde que ce qu'il dit */
					b.terrain = null; b.conseil = ""; b.icao = T.icao; b.nom = voulue; b.source = "plan"; b.surface = ""; b.longueur = null; b.cap = null; b.pente = null; b.altitude = T.altitude; b.altitudeMain = false;
					this.dire(b, r.erreur, "ambre");
					this.airSuit(F);
					return;
				}
				const p = r.terrain.pistes.filter(x => x.nom === voulue)[0] || null;
				this.poserTerrain(F, r.terrain, p, "plan", p ? "Planned runway" : voulue ? voulue + " not found" : "No planned runway");
				if (!p) { b.ton = "ambre"; }
			});
		}
		choisirPiste(p) { const b = this.ici.piste; b.conseil = ""; this.poserPiste(this.ici, p); this.dire(b, "Your choice", "leg"); }

		/* ---- vent et meteo ---- */
		/* au sol sur le terrain choisi : l'air autour de l'avion. Ailleurs : le METAR que donne le simulateur, qui est la meteo REELLE, et on le dit */
		airSim(fiche) {
			const F = fiche || this.ici, a = F.air, b = F.piste, V = this.V;
			if (this.surPlace(F)) {
				const calme = V.vent < 0.5;
				Object.assign(a, { source: "sim", icao: b.icao, autour: true, vent: Math.round(V.vent), de: calme ? null : Math.round(V.ventDe) % 360, rafales: null, variable: false, axe: null, travers: null, composantes: false, temp: Math.round(V.air), qnh: V.qnh > 850 ? Math.round(V.qnh) : null, altP: Math.round(V.altP), directe: true, altMain: false });
				this.dire(a, "Air around the airplane" + (V.zulu > 0 ? ", " + heureZ(V.zulu) : ""), "leg");
				this.reconseiller(F);
				return;
			}
			if (!b.icao) { this.dire(a, "Choose an airport first", "ambre"); return; }
			const icao = b.icao, j = this.attendre(a, "METAR " + icao + "...");
			/* la meteo d'un autre terrain ne reste pas en attendant celle-ci ; ce que le pilote a tape reste */
			if (a.source !== "main" && (a.icao !== icao || a.autour)) { Object.assign(a, { source: "sim", icao: icao, autour: false, de: null, vent: null, rafales: null, variable: false, axe: null, travers: null, composantes: false, temp: null, qnh: null, altP: null, directe: false, altMain: false }); }
			Terrains.metar(icao, r => this.recu(a, j, r.erreur, () => this.poserMetar(F, r.metar, "sim", icao)));
		}
		airPlan(plan) {
			const F = this.ici, a = F.air;
			if (!plan) { this.dire(a, "No SimBrief plan imported", "ambre"); return; }
			const T = F.sens === "decollage" ? plan.depart : plan.arrivee;
			if (!T.metar) { this.dire(a, "No METAR for " + T.icao + " in the plan", "ambre"); return; }
			this.poserMetar(F, lireMetar(T.metar), "plan", T.icao);
		}
		poserMetar(F, m, source, icao) {
			const a = F.air;
			Object.assign(a, { source: source, icao: icao, autour: false, vent: m.vent, de: m.de, rafales: m.rafales, variable: m.variable, axe: null, travers: null, composantes: false, temp: m.temperature, qnh: m.qnh, altP: null, directe: false, altMain: false });
			this.dire(a, "METAR " + icao + (m.heure ? " " + m.heure.slice(0, 2) + ":" + m.heure.slice(2) : "") + (source === "sim" ? ", real weather" : ", from the plan"), "leg");
			this.reconseiller(F);
		}

		/* ---- avion ---- */
		avionSim() { const v = this.ici.avion; v.source = "sim"; v.masse = null; v.separateur = null; this.dire(v, "", "leg"); }
		avionPlan(plan) {
			const F = this.ici, v = F.avion;
			if (!plan) { this.dire(v, "No SimBrief plan imported", "ambre"); return; }
			const w = F.sens === "decollage" ? plan.masses.decollage : plan.masses.atterrissage;
			if (w === null) { this.dire(v, "No such weight in the plan", "ambre"); return; }
			v.source = "plan"; v.masse = w; v.separateur = null;
			this.dire(v, F.sens === "decollage" ? "Planned takeoff weight" : "Planned landing weight", "leg");
		}
		/* fiche encore vide : le plan la remplit ; une saisie du pilote n'est jamais remplacee */
		completer(plan) {
			const F = this.ici;
			if (!plan || F.piste.source || F.piste.attend || F.air.source || F.air.attend || F.avion.source !== "sim") { return; }
			this.airPlan(plan); this.pistePlan(plan); this.avionPlan(plan);
		}
		/* le plan a change, ou il n'y en a plus : ce qui venait de l'ancien est refait avec le nouveau, ou vide. Ce que le pilote a tape et ce qui vient de l'avion ne bougent pas */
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
		depuisPlan(sens, plan) { this.sens = sens; this.ouverte = true; this.airPlan(plan); this.pistePlan(plan); this.avionPlan(plan); }

		/* ---- saisie a la main ---- */
		/* les valeurs du moment sont gardees, et ne bougent plus toutes seules */
		manuel(bloc) {
			const F = this.ici, b = F[bloc];
			if (bloc === "avion") { const v = this.avion(F); b.masse = v.masse; b.separateur = v.separateur; }
			if (bloc === "piste") { b.conseil = ""; }
			b.source = "main";
			this.dire(b, "Set by hand", "cyan");
		}
		lire(cle) { const d = CHAMPS[cle]; return cle === "masse" ? this.avion(this.ici).masse : cle === "altP" ? this.altitude(this.ici) : this.ici[d.bloc][cle]; }
		fixer(cle, x) {
			const d = CHAMPS[cle];
			this.manuel(d.bloc);
			this.ici[d.bloc][cle] = x;
			/* ce qui n'est pas saisi reste inconnu : ni vent calme ni travers nul suppose */
			if (cle === "de") { this.ici.air.variable = false; }
			if (cle === "altP") { this.ici.air.directe = this.ici.air.altMain = true; }
			/* altitude de piste tapee : c'est elle qui sert, avec le QNH, et plus l'altitude-pression de l'avion */
			if (cle === "altitude") { this.ici.piste.altitudeMain = true; this.ici.air.altMain = false; }
			if (cle === "qnh") { this.ici.air.directe = this.ici.air.altMain = false; }
			this.version++;
			if (cle === "de" || cle === "vent") { this.reconseiller(this.ici); }
		}
		pas(cle, s) {
			const d = CHAMPS[cle], k = d.k(), x = this.lire(cle);
			/* depart d'une valeur absente : [E] une valeur courante, que le pilote ajuste */
			const y = connu(x) ? cran(x * k, d.a(), s) / k : { longueur: 5000, cap: 360, altitude: 0, de: 360, vent: 0, axe: 0, travers: 0, temp: 15, qnh: 1013, altP: 0, masse: MASSES.decollage }[cle];
			this.fixer(cle, cle === "de" ? ((y - 10) % 360 + 360) % 360 + 10 : borner(y, d.min, d.max));
		}
		etatPiste(s) { const b = this.ici.piste, n = PISTES.length; b.etat = b.etat === null ? 0 : (b.etat + s + n) % n; b.etatMain = true; this.version++; }
		separateur() { const F = this.ici, oui = !this.avion(F).separateur; if (F.avion.source !== "main") { this.manuel("avion"); } F.avion.separateur = oui; this.version++; }
		composantes(oui) { const F = this.ici, a = F.air, w = this.vent(F); this.manuel("air"); a.composantes = oui; if (oui) { a.axe = w.axe === null ? null : Math.round(w.axe); a.travers = w.travers === null ? null : Math.round(w.travers); } else { a.variable = false; } this.version++; }

		/* ---- valeurs utilisees ---- */
		avion(F) { const v = F.avion, V = this.V; return { masse: v.masse === null ? V.masse : v.masse, separateur: v.separateur === null ? V.separateur > 0.5 : v.separateur }; }
		/* sans cap de piste, un vent qui n'est pas nul ne donne aucune composante */
		vent(F) { const a = F.air; return a.composantes ? { axe: a.axe, travers: a.travers, cote: "" } : a.vent === 0 ? { axe: 0, travers: 0, cote: "" } : ventPiste(a.de, a.vent, F.piste.cap, a.variable); }
		/* altitude-pression de l'avion ou tapee, sinon calculee avec l'altitude de la piste et le QNH ; la derniere saisie l'emporte */
		directe(F) { const a = F.air; return a.directe && (a.altMain || !F.piste.altitudeMain); }
		altitude(F) { return this.directe(F) ? F.air.altP : altitudePression(F.piste.altitude, F.air.qnh); }
		/* { R : resultat de calculPiste ou null, manque : ce qu'il reste a donner, w, alt, masse, separateur, calcul : masse comptee, rampe : livres a bruler avant de decoller }.
		   rampe : l'avion en direct, au sol, entre 7615 et 7650 lb [O 2.5] ; le decollage est calcule a 7615 lb, et c'est dit */
		resultat() {
			const F = this.ici, a = F.air, b = F.piste, v = this.avion(F), w = this.vent(F), alt = this.altitude(F), manque = [];
			if (w.axe === null) { manque.push(a.composantes ? "headwind" : connu(a.vent) ? "runway heading" : connu(a.de) ? "wind speed" : "wind"); }
			if (!connu(a.temp)) { manque.push("temperature"); }
			if (alt === null || alt === undefined) { manque.push(a.qnh === null ? "QNH" : "runway elevation"); }
			const trop = v.masse - MASSES.decollage, rampe = F.sens === "decollage" && F.avion.masse === null && this.V.sol > 0.5 && trop > 0.5 && v.masse <= MASSES.roulage + 0.5 ? trop : 0;
			const r = { R: null, manque: manque, w: w, alt: connu(alt) ? alt : null, masse: v.masse, separateur: v.separateur, calcul: rampe ? MASSES.decollage : v.masse, rampe: rampe };
			if (!manque.length) { r.R = calculPiste({ sens: F.sens, masse: r.calcul, alt: alt, temp: a.temp, axe: w.axe, travers: w.travers, piste: b.etat, separateur: v.separateur, longueur: b.longueur, pente: b.pente }); }
			return r;
		}
	}
