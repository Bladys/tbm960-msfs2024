/*
 * TBM 960 : ecran de vol simple, pour piloter a la main en attendant le cockpit detaille.
 *
 * Adresse dans panel.cfg :
 *   Rays/TBM960/Ecran/TBM960_Ecran.html?Index=1&page=pfd   pilotage, bandeau moteur, etat, alarmes
 *   Rays/TBM960/Ecran/TBM960_Ecran.html?Index=2&page=mfd   moteur en grand, carburant, systemes, listes de controle
 * Option : &alim=non garde l'ecran allume sans courant (depannage) ; &alim=bus suit la tension du bus.
 *
 * Origine des valeurs : [O] manuel officiel du pilote, [M] mesure sur une figure du manuel, [E] estimation.
 * Dessin original, prevu pour 1280 x 800 et mis a l'echelle pour toute autre taille.
 * Ecrit en JavaScript ES2017 au plus (moteur Coherent GT) ; aucun accent brut dans le fichier livre.
 */
(function () {
	"use strict";

	/* ============================== 1. Reglages ============================== */

	const REGLAGES = {
		/* "avionique" : circuit de type CIRCUIT_AVIONICS de systems.cfg ; "bus" ; "non" (toujours allume) */
		alimentation: "avionique",
		/* sous cette tension, l'ecran s'eteint en mode "bus" (volts) [E] */
		tensionMini: 18,
		/* plages de decollage des compensateurs, en % de la course ; + = cabrer, + = droite [E] */
		trimTangage: [-5, 45],
		trimLacet: [-15, 45],
		trimRoulis: [-15, 15],
		/* hauteur sol affichee sous cette valeur (ft) */
		hauteurMax: 2500,
		/* pixels par degre de tangage, par noeud, par 100 ft */
		pixelsTangage: 9,
		pixelsNoeud: 4.2,
		pixelsCentaine: 46
	};

	/* vitesses indiquees en noeuds [O] */
	const VITESSES = {
		rougeBas: 65, blancEpais: 81, vfeLdg: 122, vfeTo: 178, vle: 178, trainRentree: 150, vmo: 266,
		vx: 100, vy: 124, plane: 120, voletsUp: 115
	};

	/* masse en lb, vitesse en KIAS : rotation relevee sur la figure du manuel a +/- 20 lb [M] */
	const TABLE_VR = [[5136, 75], [5512, 77], [5844, 80], [6140, 82], [6289, 83], [6588, 85], [7394, 90]];
	/* approche, volets LDG [O], ligne droite entre les masses publiees */
	const TABLE_APPROCHE = [[6250, 80], [7110, 85]];
	/* decrochage au ralenti, ailes a plat [O] : volets UP, TO, LDG */
	const TABLE_DECROCHAGE = [
		[[4850, 65], [5512, 70], [6579, 75], [7394, 81]],
		[[4850, 62], [5512, 66], [6579, 71], [7394, 77]],
		[[4850, 53], [5512, 57], [6579, 61], [7394, 65]]
	];

	/* plages des jauges [O] : debut, fin, couleur ("gris" : sans marque) */
	const JAUGES = {
		couple: { min: 0, max: 120, zones: [[0, 103, "vert"], [103, 118, "ambre"], [118, 120, "rouge"]] },
		itt: { min: 200, max: 1000, zones: [[200, 400, "gris"], [400, 850, "vert"], [850, 900, "ambre"], [900, 1000, "rouge"]] },
		ittDemarrage: { min: 200, max: 1200, zones: [[200, 400, "gris"], [400, 850, "vert"], [850, 1000, "ambre"], [1000, 1200, "rouge"]] },
		ng: { min: 0, max: 110, zones: [[0, 90, "gris"], [90, 104, "vert"], [104, 104.3, "ambre"], [104.3, 110, "rouge"]] },
		helice: { min: 0, max: 2200, zones: [[0, 1905, "gris"], [1905, 1955, "vert"], [1955, 2030, "gris"], [2030, 2100, "ambre"], [2100, 2200, "rouge"]] },
		debit: { min: 0, max: 100, zones: [[0, 100, "gris"]] },
		huileP: { min: 0, max: 180, zones: [[0, 40, "rouge"], [40, 100, "ambre"], [100, 135, "vert"], [135, 175, "ambre"], [175, 180, "rouge"]] },
		huileT: { min: -40, max: 160, zones: [[-40, 15, "ambre"], [15, 104, "vert"], [104, 110, "ambre"], [110, 160, "rouge"]] }
	};

	const NOMS_VOLETS = ["UP", "TO", "LDG"];
	/* contenance utilisable d'un reservoir, en gallons US [O] */
	const RESERVOIR = 146;
	const LITRES = 3.785412;

	/* ============================== 2. Outils ============================== */

	const SVG = "http://www.w3.org/2000/svg";

	function borner(x, a, b) { return x < a ? a : x > b ? b : x; }

	function reste(x, n) { return ((x % n) + n) % n; }

	/* ecart d'angle ramene entre -180 et 180 */
	function ecart(a) { return reste(a + 180, 360) - 180; }

	/* table de couples [x, y] croissante, prolongee a plat */
	function interpoler(table, x) {
		if (x <= table[0][0]) { return table[0][1]; }
		for (let i = 1; i < table.length; i++) {
			if (x <= table[i][0]) {
				const a = table[i - 1], b = table[i];
				return a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]);
			}
		}
		return table[table.length - 1][1];
	}

	function fixe(x, n) {
		const s = x.toFixed(n);
		return Number(s) === 0 ? (0).toFixed(n) : s;
	}

	/* 12340 donne "12 340" */
	function milliers(x) {
		const n = Math.abs(Math.round(x)), m = Math.floor(n / 1000), r = n - m * 1000;
		const s = m > 0 ? m + " " + (r < 10 ? "00" : r < 100 ? "0" : "") + r : String(r);
		return x < 0 && n > 0 ? "-" + s : s;
	}

	function troisChiffres(x) {
		const n = Math.round(x);
		return (n < 10 ? "00" : n < 100 ? "0" : "") + n;
	}

	/* cap de 1 a 360 */
	function capTexte(x) {
		const n = reste(Math.round(x), 360);
		return troisChiffres(n === 0 ? 360 : n);
	}

	/* ---- construction de la page : tout est cree une seule fois ---- */

	function boite(parent, classe, x, y, l, h) {
		const e = document.createElement("div");
		if (classe) { e.className = classe; }
		e.style.left = x + "px";
		e.style.top = y + "px";
		e.style.width = l + "px";
		e.style.height = h + "px";
		parent.appendChild(e);
		return e;
	}

	/* texte qui ne change pas */
	function etiquette(parent, classe, x, y, l, h, texte) {
		const e = boite(parent, "txt " + classe, x, y, l, h);
		e.style.lineHeight = h + "px";
		e.textContent = texte;
		return e;
	}

	function dessin(parent, l, h) {
		const s = document.createElementNS(SVG, "svg");
		s.setAttribute("width", l);
		s.setAttribute("height", h);
		s.setAttribute("viewBox", "0 0 " + l + " " + h);
		parent.appendChild(s);
		return s;
	}

	function forme(parent, balise, classe, attributs) {
		const e = document.createElementNS(SVG, balise);
		if (classe) { e.setAttribute("class", classe); }
		for (const nom in attributs) { e.setAttribute(nom, attributs[nom]); }
		parent.appendChild(e);
		return e;
	}

	function trait(parent, x1, y1, x2, y2, classe, epaisseur) {
		return forme(parent, "line", classe, { x1: x1, y1: y1, x2: x2, y2: y2, "stroke-width": epaisseur });
	}

	/* angle en degres : 0 en haut, sens des aiguilles d'une montre */
	function polaire(cx, cy, r, a) {
		const t = (a - 90) * Math.PI / 180;
		return [cx + r * Math.cos(t), cy + r * Math.sin(t)];
	}

	function cheminArc(cx, cy, r, a0, a1) {
		const p = polaire(cx, cy, r, a0), q = polaire(cx, cy, r, a1);
		return "M" + p[0].toFixed(2) + " " + p[1].toFixed(2) + "A" + r + " " + r + " 0 " + (a1 - a0 > 180 ? 1 : 0) + " 1 " + q[0].toFixed(2) + " " + q[1].toFixed(2);
	}

	function arc(parent, cx, cy, r, a0, a1, classe, epaisseur) {
		return forme(parent, "path", classe, { d: cheminArc(cx, cy, r, a0, a1), fill: "none", "stroke-width": epaisseur });
	}

	/* texte variable : n'ecrit dans la page que si le texte ou la couleur change */
	class Texte {
		constructor(parent, classe, x, y, l, h) {
			this.e = boite(parent, "txt " + classe, x, y, l, h);
			this.e.style.lineHeight = h + "px";
			this.noeud = document.createTextNode("");
			this.e.appendChild(this.noeud);
			this.v = "";
			this.c = "";
		}
		mettre(v, couleur) {
			if (v !== this.v) { this.v = v; this.noeud.nodeValue = v; }
			if (couleur !== undefined && couleur !== this.c) { this.c = couleur; this.e.setAttribute("etat", couleur); }
		}
	}

	/* element deplace par transformation, sans nouvelle mise en page */
	class Mobile {
		constructor(e, couche) {
			this.e = e;
			this.t = "";
			this.x = NaN;
			this.y = NaN;
			this.a = NaN;
			this.vu = true;
			if (couche !== false) { e.style.willChange = "transform"; }
		}
		placer(x, y) {
			x = Math.round(x * 10) / 10;
			y = Math.round(y * 10) / 10;
			if (x !== this.x || y !== this.y) {
				this.x = x;
				this.y = y;
				this.e.style.transform = "translate3d(" + x + "px," + y + "px,0)";
			}
		}
		/* tourne autour de l'origine de l'element, apres un glissement vertical y dans le repere tourne */
		tourner(a, y) {
			a = Math.round(a * 20) / 20;
			y = y === undefined ? 0 : Math.round(y * 10) / 10;
			if (a !== this.a || y !== this.y) {
				this.a = a;
				this.y = y;
				this.e.style.transform = "rotate(" + a + "deg) translate3d(0," + y + "px,0)";
			}
		}
		/* barre d'un pixel etiree de h pixels vers le bas a partir de y */
		etirer(y, h) {
			y = Math.round(y * 10) / 10;
			h = Math.round(h * 10) / 10;
			if (y !== this.y || h !== this.a) {
				this.y = y;
				this.a = h;
				this.e.style.transform = "translate3d(0," + y + "px,0) scale(1," + h + ")";
			}
		}
		montrer(oui) {
			oui = !!oui;
			if (oui !== this.vu) { this.vu = oui; this.e.style.visibility = oui ? "inherit" : "hidden"; }
		}
	}

	/* change un attribut "etat" seulement s'il differe */
	class Etat {
		constructor(e) { this.e = e; this.v = null; }
		mettre(v) { if (v !== this.v) { this.v = v; this.e.setAttribute("etat", v); } }
	}

	/* duree pendant laquelle une condition reste vraie */
	class Duree {
		constructor() { this.t = 0; }
		maj(vrai, dt) { this.t = vrai ? this.t + dt : 0; return this.t; }
	}

	/* ============================== 3. Lecture du simulateur ============================== */

	/* Chaque variable a sa periode, en images : 1 pour ce qui bouge vite, 10 pour le reste.
	   Les lectures lentes sont etalees pour que le travail soit egal d'une image a l'autre. */
	class Lecteur {
		constructor() {
			this.liste = [];
			this.v = {};
			this.image = 0;
			this.rangs = {};
			this.defauts = {};
		}
		ajouter(cle, nom, unite, periode, facteur) {
			const rang = this.rangs[periode] || 0;
			this.rangs[periode] = rang + 1;
			this.liste.push({ cle: cle, nom: nom, unite: unite, periode: periode, phase: rang % periode, facteur: facteur === undefined ? 1 : facteur });
			this.v[cle] = 0;
		}
		lire(tout) {
			const image = this.image++;
			for (let i = 0; i < this.liste.length; i++) {
				const d = this.liste[i];
				if (tout || (image + d.phase) % d.periode === 0) { this.lireUne(d); }
			}
		}
		lireUne(d) {
			let x;
			try {
				x = SimVar.GetSimVarValue(d.nom, d.unite);
			} catch (e) {
				if (!this.defauts[d.cle]) { this.defauts[d.cle] = true; console.error("TBM960_Ecran, lecture de " + d.nom + " : " + e); }
				return;
			}
			if (x === null || x === undefined) { return; }
			x = Number(x);
			if (isFinite(x)) { this.v[d.cle] = x * d.facteur; }
		}
	}

	function ecrire(nom, unite, valeur) {
		try {
			const p = SimVar.SetSimVarValue(nom, unite, valeur);
			if (p && p.catch) { p.catch(function () { }); }
		} catch (e) {
			console.error("TBM960_Ecran, " + nom + " : " + e);
		}
	}

	/* evenement du simulateur, toujours avec la valeur 1 : c'est le numero de l'altimetre pour le calage, et le nombre
	   de crans si le modele attache plus tard un bouton a l'evenement (gabarit INSTRUMENT_Altimeter du kit) */
	function envoyer(evenement) { ecrire("K:" + evenement, "number", 1); }

	/* variables communes aux deux pages : moteur, carburant, commandes, courant */
	function variablesCommunes(l) {
		l.ajouter("ias", "AIRSPEED INDICATED", "knots", 1);
		/* valeurs et messages calcules par les systemes de l'avion (modele TBM960_HELICE.xml, morceaux SYS_) ; sysT reste a 0 s'ils ne tournent pas */
		l.ajouter("sysT", "L:1:TBM960_SYS_T1", "number", 1);
		l.ajouter("sItt", "L:1:TBM960_ITT_C", "number", 2);
		l.ajouter("sNg", "L:1:TBM960_NG_PCT", "number", 3);
		l.ajouter("sHuileP", "L:1:TBM960_HUILE_PSI", "number", 10);
		l.ajouter("sHuileT", "L:1:TBM960_HUILE_C", "number", 10);
		l.ajouter("dispo", "L:1:TBM960_TRQ_DISPO", "number", 10);
		l.ajouter("uDemar", "L:1:TBM960_U_DEMAR", "number", 10);
		l.ajouter("uBatt", "L:1:TBM960_U_BATT", "number", 10);
		l.ajouter("fadec", "L:1:TBM960_FADEC_ETAT", "number", 5);
		l.ajouter("casProt", "L:1:TBM960_CAS_ENGPROT", "number", 10);
		l.ajouter("casDrapeau", "L:1:TBM960_CAS_FEATHER_MISM", "number", 10);
		l.ajouter("casDrapeauOk", "L:1:TBM960_CAS_FEATHER_SEC", "number", 10);
		l.ajouter("casLimaille", "L:1:TBM960_CAS_CHIP", "number", 10);
		l.ajouter("casFiltre", "L:1:TBM960_CAS_FILTRE", "number", 10);
		l.ajouter("casDepasse", "L:1:TBM960_CAS_EXCEED", "number", 10);
		l.ajouter("couple", "ENG TORQUE:1", "foot pounds", 3, 1 / 24.42);      // 2 442 livres-pied = 100 % ; TURB ENG MAX TORQUE PERCENT traine de 10 % par seconde (mesure dans le jeu)
		l.ajouter("altP", "PRESSURE ALTITUDE", "feet", 10);        // pour la temperature de turbine, calculee par TemperatureTurbine
		l.ajouter("ng", "TURB ENG N1:1", "percent", 4);
		l.ajouter("np", "PROP RPM:1", "rpm", 4);
		l.ajouter("debit", "ENG FUEL FLOW GPH:1", "gallons per hour", 10);
		l.ajouter("huileP", "GENERAL ENG OIL PRESSURE:1", "psi", 10);
		l.ajouter("pCarb", "GENERAL ENG FUEL PRESSURE:1", "psi", 10);
		l.ajouter("huileT", "GENERAL ENG OIL TEMPERATURE:1", "celsius", 10);
		l.ajouter("combustion", "GENERAL ENG COMBUSTION:1", "bool", 10);
		l.ajouter("demarreur", "GENERAL ENG STARTER:1", "bool", 10);
		l.ajouter("allumage", "TURB ENG IS IGNITING:1", "bool", 10);
		l.ajouter("manette", "GENERAL ENG THROTTLE LEVER POSITION:1", "percent", 10);
		l.ajouter("gauche", "FUELSYSTEM TANK QUANTITY:1", "gallons", 10);
		l.ajouter("droite", "FUELSYSTEM TANK QUANTITY:2", "gallons", 10);
		l.ajouter("robinet", "FUELSYSTEM VALVE SWITCH:1", "bool", 10);
		l.ajouter("poignee", "L:1:TBM960_SELECTEUR", "number", 10);
		l.ajouter("pompe", "FUELSYSTEM PUMP ACTIVE:1", "bool", 10);
		l.ajouter("auSol", "SIM ON GROUND", "bool", 5);
		l.ajouter("hauteur", "PLANE ALT ABOVE GROUND MINUS CG", "feet", 2);
		l.ajouter("vs", "VERTICAL SPEED", "feet per minute", 2);
		l.ajouter("vsol", "GROUND VELOCITY", "knots", 5);
		l.ajouter("voletsIndex", "FLAPS HANDLE INDEX", "number", 5);
		l.ajouter("voletsAngle", "TRAILING EDGE FLAPS LEFT ANGLE", "degrees", 5);
		l.ajouter("trainAv", "GEAR CENTER POSITION", "percent over 100", 5);
		l.ajouter("trainG", "GEAR LEFT POSITION", "percent over 100", 5);
		l.ajouter("trainD", "GEAR RIGHT POSITION", "percent over 100", 5);
		l.ajouter("trainLevier", "GEAR HANDLE POSITION", "percent over 100", 5);
		l.ajouter("trimTangage", "ELEVATOR TRIM PCT EX2", "percent", 5);
		l.ajouter("trimRoulis", "AILERON TRIM PCT", "percent", 10);
		l.ajouter("trimLacet", "RUDDER TRIM PCT", "percent", 10);
		l.ajouter("freinParc", "BRAKE PARKING POSITION", "bool", 5);
		l.ajouter("freinG", "BRAKE LEFT POSITION EX1", "percent", 5);
		l.ajouter("freinD", "BRAKE RIGHT POSITION EX1", "percent", 5);
		l.ajouter("battV", "ELECTRICAL BATTERY VOLTAGE:1", "volts", 10);
		l.ajouter("battA", "ELECTRICAL BATTERY LOAD:1", "amperes", 10);
		l.ajouter("busV", "ELECTRICAL BUS VOLTAGE:1", "volts", 10);
		l.ajouter("geneV", "ELECTRICAL GENERATOR VOLTAGE:1", "volts", 10);
		l.ajouter("geneA", "ELECTRICAL GENERATOR AMPS:1", "amperes", 10);
		l.ajouter("geneOk", "ELECTRICAL GENERATOR ACTIVE:1", "bool", 10);        // reste a 1 quand l'interrupteur est coupe (mesure dans le jeu) : toujours lu avec geneInter
		l.ajouter("geneInter", "ELECTRICAL GENERATOR SWITCH:1", "bool", 10);
		l.ajouter("battOk", "ELECTRICAL MASTER BATTERY:1", "bool", 10);
		l.ajouter("parcOk", "EXTERNAL POWER ON:1", "bool", 10);
		l.ajouter("porteCabine", "INTERACTIVE POINT OPEN EX1:0", "percent over 100", 10);
		l.ajouter("portePilote", "INTERACTIVE POINT OPEN EX1:1", "percent over 100", 10);
		l.ajouter("coffre", "INTERACTIVE POINT OPEN EX1:2", "percent over 100", 10);
		l.ajouter("issue", "INTERACTIVE POINT OPEN EX1:3", "percent over 100", 10);
		l.ajouter("prise", "INTERACTIVE POINT OPEN EX1:4", "percent over 100", 10);
		l.ajouter("masse", "TOTAL WEIGHT", "pounds", 10);
		l.ajouter("calageMb", "KOHLSMAN SETTING MB:1", "millibars", 5);
		l.ajouter("calageHg", "KOHLSMAN SETTING HG:1", "inches of mercury", 5);
		l.ajouter("calageStd", "KOHLSMAN SETTING STD:1", "bool", 5);
	}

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
			this.r = {};
			const noms = ["couple", "itt850", "itt900", "ng", "np", "p60", "p100", "p135", "t104"];
			for (let i = 0; i < noms.length; i++) { this.d[noms[i]] = new Duree(); }
		}
		garde(cle, rouge, hors, normal) { this.r[cle] = rouge || (hors && !!this.r[cle]); return this.r[cle] ? "rouge" : hors ? "ambre" : normal; }
		maj(V, dt) {
			const d = this.d;
			this.tourne = V.combustion > 0.5 && V.ng > 50;
			/* limites de demarrage tant que le ralenti n'est pas atteint */
			this.demarrage = V.demarreur > 0.5 || V.ng < 50;

			const c = V.couple, tc = d.couple.maj(c > 103, dt);
			this.couple = this.garde("couple", c > 118 || tc >= 20, c > 103, "vert");

			const i = V.itt, t850 = d.itt850.maj(i > 850, dt), t900 = d.itt900.maj(i > 900, dt);
			this.itt = this.garde("itt", t850 >= 20 || (this.demarrage ? i > 1000 || t900 >= 5 : i > 900), i > 850, i >= 400 ? "vert" : "blanc");

			const n = V.ng, tn = d.ng.maj(n > 104, dt);
			this.ng = this.garde("ng", n > 104.3 || tn >= 20, n > 104, n >= 90 ? "vert" : "blanc");

			const h = V.np, th = d.np.maj(h >= 2030, dt);
			this.np = this.garde("np", h >= 2100 || th >= 20, h >= 2030, h >= 1905 && h <= 1955 ? "vert" : "blanc");

			const p = V.huileP, t = V.huileT;
			const t60 = d.p60.maj(this.tourne && p < 60, dt), t100 = d.p100.maj(this.tourne && p < 100 && n > 72, dt), t135 = d.p135.maj(p > 135, dt);
			const t104 = d.t104.maj(t > 104, dt);
			if (this.tourne) {
				this.huileP = this.garde("huileP", p < 40 || p > 175 || t60 >= 20 || t100 >= 20 || t135 >= 20, p < 100 || p > 135, "vert");
				this.huileT = this.garde("huileT", t > 110 || t < -40 || t104 >= 600, t > 104 || t < 15, "vert");
			} else {
				this.huileP = this.garde("huileP", p > 175 || t135 >= 20, p > 135, "blanc");
				this.huileT = this.garde("huileT", t > 110, t > 104, "blanc");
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
		{ n: 3, texte: "D\u00c9CROCHAGE", bandeau: "D\u00c9CROCHAGE", delai: 0, test: (V, S) => V.decrochage > 0.5 && !S.sol },
		{ n: 3, texte: "SURVITESSE", bandeau: "SURVITESSE", delai: 0.3, test: V => V.ias > VITESSES.vmo + 1 },
		{ n: 3, texte: "TRAIN NON SORTI", bandeau: "TRAIN NON SORTI", delai: 0.5, test: (V, S) => S.trainManquant && V.hauteur < 800 },
		{ n: 3, texte: "FREIN PARC SERR\u00c9", bandeau: "FREIN DE PARC SERR\u00c9", delai: 0.2, test: (V, S) => S.sol && V.freinParc > 0.5 && V.couple > 30 },
		{ n: 3, texte: "FREINS SERR\u00c9S", bandeau: "FREINS SERR\u00c9S", delai: 0.7, test: (V, S) => S.sol && V.couple > 50 && V.vsol > 25 && Math.max(V.freinG, V.freinD) > 15 },
		{ n: 3, texte: "MOTEUR ARR\u00caT\u00c9", bandeau: "MOTEUR ARR\u00caT\u00c9", delai: 1, test: (V, S, M) => !S.sol && !M.tourne },
		{ n: 3, texte: "COUPLE D\u00c9PASS\u00c9", bandeau: "COUPLE D\u00c9PASS\u00c9", delai: 0.2, test: (V, S, M) => M.couple === "rouge" },
		{ n: 3, texte: "ITT D\u00c9PASS\u00c9E", bandeau: "ITT D\u00c9PASS\u00c9E", delai: 0.2, test: (V, S, M) => M.itt === "rouge" },
		{ n: 3, texte: "NG D\u00c9PASS\u00c9", delai: 0.2, test: (V, S, M) => M.ng === "rouge" },
		{ n: 3, texte: "SURR\u00c9GIME H\u00c9LICE", delai: 0.2, test: (V, S, M) => M.np === "rouge" },
		{ n: 3, texte: "PRESSION HUILE", delai: 0.5, test: (V, S, M) => M.tourne && M.huileP === "rouge" },
		{ n: 3, texte: "TEMP. HUILE", delai: 0.5, test: (V, S, M) => M.huileT === "rouge" },
		{ n: 3, texte: "TRAIN BLOQU\u00c9", delai: 15, test: (V, S) => V.trainLevier > 0.5 ? !S.trainSorti : !S.trainRentre },
		{ n: 3, texte: "PORTE OUVERTE", delai: 0, test: V => V.porteCabine > 0.01 || V.portePilote > 0.01 || V.issue > 0.01 },
		{ n: 3, texte: "CARBURANT COUP\u00c9", delai: 0.5, test: V => Math.round(V.poignee) === 2 },
		{ n: 3, texte: "PRESSION CARBURANT", delai: 0.5, test: (V, S, M) => V.pCarb < 10 && (M.tourne || !S.sol) },
		{ n: 3, texte: "FILTRE CARBURANT", delai: 0.5, test: V => V.casFiltre > 2.5 },
		{ n: 3, texte: "FREIN DE PARC", delai: 0, test: V => V.freinParc > 0.5 && V.couple <= 30 },
		{ n: 2, texte: "TRAIN RENTR\u00c9", delai: 1, test: (V, S) => S.trainManquant && V.hauteur >= 800 },
		{ n: 2, texte: "VITESSE / VOLETS", delai: 0.5, test: V => (V.voletsAngle > 20 && V.ias > VITESSES.vfeLdg + 2) || (V.voletsAngle > 1 && V.ias > VITESSES.vfeTo + 2) },
		{ n: 2, texte: "VITESSE / TRAIN", delai: 0.5, test: (V, S) => !S.trainRentre && V.ias > VITESSES.vle + 2 },
		{ n: 2, texte: "VOLETS PAS EN TO", delai: 0.5, test: (V, S) => S.sol && V.couple > 50 && V.vsol < 110 && Math.abs(V.voletsAngle - 10) > 3 },
		{ n: 2, texte: "COMPENSATEURS", delai: 0.5, test: (V, S) => S.sol && V.couple > 50 && V.vsol < 110 && !S.trimsOk },
		{ n: 2, texte: "COUPLE \u00c9LEV\u00c9", delai: 0.3, test: (V, S, M) => M.couple === "ambre" },
		{ n: 2, texte: "ITT \u00c9LEV\u00c9E", delai: 0.3, test: (V, S, M) => M.itt === "ambre" },
		{ n: 2, texte: "NG \u00c9LEV\u00c9", delai: 0.3, test: (V, S, M) => M.ng === "ambre" },
		{ n: 2, texte: "H\u00c9LICE RAPIDE", delai: 0.3, test: (V, S, M) => M.np === "ambre" },
		{ n: 2, texte: "PRESSION HUILE", delai: 1, test: (V, S, M) => M.tourne && M.huileP === "ambre" },
		{ n: 2, texte: "TEMP. HUILE", delai: 1, test: (V, S, M) => M.tourne && M.huileT === "ambre" },
		{ n: 2, texte: "PROTECTION MOTEUR", delai: 0, test: V => V.casProt > 1.5 },
		{ n: 2, texte: "LIMAILLE HUILE", delai: 0.5, test: V => V.casLimaille > 1.5 },
		{ n: 2, texte: "MANETTE PAS AU RALENTI", delai: 0.5, test: V => Math.round(V.fadec) === 2 && Math.abs(V.manette) > 2 },
		{ n: 2, texte: "DRAPEAU ANORMAL", delai: 0, test: V => V.casDrapeau > 1.5 },
		{ n: 2, texte: "NIVEAU BAS GAUCHE", delai: 1, test: V => V.gauche <= 9 },
		{ n: 2, texte: "NIVEAU BAS DROIT", delai: 1, test: V => V.droite <= 9 },
		{ n: 2, texte: "D\u00c9S\u00c9Q. CARBURANT", delai: 30, test: (V, S) => S.ecartCarburant > 15 },
		{ n: 2, texte: "G\u00c9N\u00c9RATRICE", delai: 1, test: V => V.geneOk < 0.5 || V.geneInter < 0.5 || V.geneV < 20 },
		{ n: 2, texte: "TENSION BASSE", delai: 1, test: V => V.busV < 26 },
		{ n: 2, texte: "BATTERIE COUP\u00c9E", delai: 1, test: V => V.battOk < 0.5 },
		{ n: 2, texte: "D\u00c9MARREUR HORS D'USAGE", delai: 0, test: V => V.uDemar >= 100 && V.combustion < 0.5 },
		{ n: 2, texte: "BATTERIE HORS D'USAGE", delai: 0, test: V => V.uBatt >= 100 && V.combustion < 0.5 && V.parcOk < 0.5 },
		{ n: 2, texte: "FILTRE CARBURANT", delai: 0.5, test: V => V.casFiltre > 1.5 && V.casFiltre < 2.5 },
		{ n: 2, texte: "SOUTE OUVERTE", delai: 0, test: V => V.coffre > 0.01 },
		{ n: 2, texte: "PRISE DE PARC", delai: 0, test: V => V.prise > 0.01 && V.parcOk < 0.5 },
		{ n: 2, texte: "POMPE AUXILIAIRE", delai: 0.5, test: V => V.pompe > 0.5 },
		{ n: 2, texte: "D\u00c9PASSEMENT", delai: 0.5, test: V => V.casDepasse > 1.5 },
		{ n: 2, texte: "ALLUMAGE", delai: 0, test: V => V.allumage > 0.5 },
		{ n: 1, texte: "GROUPE DE PARC", delai: 0, test: V => V.parcOk > 0.5 },
		{ n: 1, texte: "D\u00c9PART INTERROMPU", delai: 0, test: V => Math.round(V.fadec) === 5 },
		{ n: 1, texte: "VENTILATION", delai: 0, test: V => Math.round(V.fadec) === 7 },
		{ n: 1, texte: "H\u00c9LICE EN DRAPEAU", delai: 0.5, test: V => V.casDrapeauOk > 0.5 },
		{ n: 1, texte: "D\u00c9MARREUR", delai: 0, test: V => V.demarreur > 0.5 && Math.round(V.fadec) !== 5 && Math.round(V.fadec) !== 7 }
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
		{ nom: "AVANT D\u00c9MARRAGE", points: [
			{ t: "Portes, soute, issue", v: "FERM\u00c9ES", ok: toutesFermees },
			{ t: "Frein de parc", v: "SERR\u00c9", ok: V => V.freinParc > 0.5 },
			{ t: "Levier de train", v: "SORTI", ok: (V, S) => V.trainLevier > 0.5 && S.trainSorti },
			{ t: "Volets", v: "UP", ok: V => V.voletsIndex < 0.5 },
			{ t: "Manette", v: "RALENTI", ok: V => V.manette < 3 },
			{ t: "Batterie", v: "24.5 V OU PLUS", ok: (V, S) => V.parcOk > 0.5 || S.battV >= 24.5 },
			{ t: "Quantit\u00e9 de carburant", v: (V, S) => Math.round(S.utilisable) + " US gal" },
			{ t: "S\u00e9lecteur carburant", v: "L OU R", ok: V => Math.round(V.poignee) !== 2 },
			{ t: "G\u00e9n\u00e9ratrice (inter.)", v: "MAIN", ok: V => V.geneInter > 0.5 },
			{ t: "Zone de l'h\u00e9lice", v: "D\u00c9GAG\u00c9E" }
		] },
		{ nom: "D\u00c9MARRAGE", points: [
			{ t: "Manette", v: "RALENTI", ok: V => V.manette < 3 },
			{ t: "Pompe auxiliaire", v: "MARCHE", ok: V => V.pompe > 0.5, retenu: true },
			{ t: "D\u00e9marreur", v: "MARCHE", ok: V => V.demarreur > 0.5, retenu: true },
			{ t: "Allumage, Ng > 8 %", v: "FAIT", ok: V => V.combustion > 0.5, retenu: true },
			{ t: "ITT", v: "SOUS 850 \u00b0C", ok: V => V.combustion > 0.5 && V.itt < 850 },
			{ t: "D\u00e9marreur, Ng > 45 %", v: "COUP\u00c9", ok: V => V.demarreur < 0.5 && V.ng > 45 },
			{ t: "Pression d'huile", v: "PLUS DE 60 psi", ok: V => V.huileP > 60 },
			{ t: "Ng au ralenti", v: "55 \u00c0 63 %", ok: V => V.ng >= 55 && V.ng <= 63, retenu: true },
			{ t: "G\u00e9n\u00e9ratrice", v: "28 V", ok: V => V.geneOk > 0.5 && V.geneInter > 0.5 && V.geneV > 27 },
			{ t: "Pompe auxiliaire", v: "ARR\u00caT", ok: V => V.pompe < 0.5 && V.combustion > 0.5 },
			{ t: "Ralenti", v: (V, S, P) => P.chauffe >= 120 ? "2 min FAITES" : "ENCORE " + minutesTexte(120 - P.chauffe), ok: (V, S, P) => P.chauffe >= 120 }
		] },
		{ nom: "ROULAGE", points: [
			{ t: "Phare de roulage", v: "ALLUM\u00c9", ok: V => V.phareRoulage > 0.5 },
			{ t: "S\u00e9parateur inertiel", v: "MARCHE", ok: V => V.separateur > 0.5, evt: "ANTI_ICE_TOGGLE_ENG1" },
			{ t: "Frein de parc", v: "DESSERR\u00c9", ok: V => V.freinParc < 0.5 },
			{ t: "Freins aux pieds", v: "ESSAY\u00c9S", ok: V => V.vsol > 2 && V.freinG > 10 && V.freinD > 10, retenu: true },
			{ t: "Roue avant", v: "ESSAY\u00c9E", ok: V => V.vsol > 1 && Math.abs(V.roueAv) > 0.15, retenu: true },
			{ t: "Charge g\u00e9n\u00e9ratrice", v: "SOUS 200 A", ok: V => V.geneOk > 0.5 && V.geneInter > 0.5 && V.geneA < 200 },
			{ t: "Horizon et cap", v: "V\u00c9RIFI\u00c9S" }
		] },
		{ nom: "D\u00c9COLLAGE", points: [
			{ t: "Volets", v: "TO", ok: V => Math.abs(V.voletsAngle - 10) < 2, retenu: true },
			{ t: "Compensateurs", v: "PLAGE VERTE", ok: (V, S) => S.trimsOk && S.sol, retenu: true },
			{ t: "Feux, \u00e9clats, phares", v: "ALLUM\u00c9S", ok: V => V.feuxNav > 0.5 && V.eclats > 0.5 && V.phares > 0.5, retenu: true },
			{ t: "R\u00e9chauffage pitot", v: "MARCHE", ok: V => V.pitot > 0.5, evt: "PITOT_HEAT_TOGGLE" },
			{ t: "Altim\u00e8tre", v: "CAL\u00c9", ok: altimetreCale },
			{ t: "\u00c9cart de carburant", v: "SOUS 15 US gal", ok: equilibre },
			{ t: "Courant de batterie", v: "SOUS 50 A", ok: V => Math.abs(V.battA) < 50 },
			{ t: "Couple, plein gaz", v: "100 % MAXI", ok: V => V.couple > 85 && V.couple <= 103, retenu: true },
			{ t: "Rotation", v: (V, S) => S.vr + " kt", ok: (V, S) => !S.sol, retenu: true },
			{ t: "Assiette", v: "10\u00b0 CABR\u00c9", ok: (V, S) => !S.sol && V.tangage > 7, retenu: true },
			{ t: "Train", v: "RENTR\u00c9 < 150 kt", ok: (V, S) => !S.sol && S.trainRentre },
			{ t: "Volets", v: "UP > 115 kt", ok: (V, S) => !S.sol && V.voletsAngle < 1 }
		] },
		{ nom: "MONT\u00c9E", points: [
			{ t: "Train et volets", v: "RENTR\u00c9S", ok: (V, S) => S.trainRentre && V.voletsAngle < 1 },
			{ t: "Couple", v: "100 % MAXI", ok: V => V.couple <= 101 },
			{ t: "Vitesse", v: "124 \u00c0 170 kt", ok: V => V.ias >= 119 && V.ias <= 175, retenu: true },
			{ t: "ITT", v: "SOUS 850 \u00b0C", ok: V => V.itt < 850 },
			{ t: "Huile", v: "PLAGES VERTES", ok: (V, S, P, M) => M.huileP === "vert" && M.huileT === "vert" },
			{ t: "G\u00e9n\u00e9ratrice", v: "28 V", ok: V => V.geneOk > 0.5 && V.geneInter > 0.5 && V.geneV > 27 },
			{ t: "\u00c9cart de carburant", v: "SOUS 15 US gal", ok: equilibre },
			{ t: "Altim\u00e8tre", v: "CAL\u00c9", ok: altimetreCale },
			{ t: "Phares", v: "SELON BESOIN" },
			{ t: "S\u00e9parateur inertiel", v: V => V.separateur > 0.5 ? "MARCHE" : "ARR\u00caT", ok: () => true, evt: "ANTI_ICE_TOGGLE_ENG1", bascule: true }
		] },
		{ nom: "APPROCHE", points: [
			{ t: "Altim\u00e8tre, QNH", v: "CAL\u00c9", ok: altimetreCale },
			{ t: "\u00c9cart de carburant", v: "SOUS 15 US gal", ok: equilibre },
			{ t: "S\u00e9parateur inertiel", v: "MARCHE", ok: V => V.separateur > 0.5, evt: "ANTI_ICE_TOGGLE_ENG1" },
			{ t: "Phares d'atterrissage", v: "ALLUM\u00c9S", ok: V => V.phares > 0.5 },
			{ t: "Vitesse", v: "SOUS 178 kt", ok: V => V.ias < 178 },
			{ t: "Train", v: "SORTI, 3 VERTS", ok: (V, S) => S.trainSorti },
			{ t: "Volets", v: "TO", ok: V => V.voletsAngle > 8 }
		] },
		{ nom: "ATTERRISSAGE", points: [
			{ t: "Train", v: "3 VERTS", ok: (V, S) => S.trainSorti },
			{ t: "Vitesse", v: "SOUS 122 kt", ok: V => V.ias < 122 },
			{ t: "Volets", v: "LDG", ok: V => V.voletsAngle > 32 },
			{ t: "Vitesse d'approche", v: (V, S) => S.approche + " kt", ok: (V, S) => Math.abs(V.ias - S.approche) <= 5, retenu: true },
			{ t: "Arrondi", v: "3\u00b0 CABR\u00c9 ENVIRON", ok: (V, S) => S.sol, retenu: true },
			{ t: "Au sol, manette", v: "RALENTI", ok: (V, S) => S.sol && V.manette < 3, retenu: true },
			{ t: "Inverseur", v: "PLUS DE 40 kt" },
			{ t: "Freins", v: "SANS BLOQUER" }
		], note: "REMISE DE GAZ : plein gaz, 10\u00b0 cabr\u00e9, volets TO. En mont\u00e9e : train rentr\u00e9 \u00e0 partir de 90 kt, volets UP \u00e0 partir de 115 kt." },
		{ nom: "ARR\u00caT", points: [
			{ t: "\u00c9clats", v: "\u00c9TEINTS", ok: V => V.eclats < 0.5 },
			{ t: "Compensateurs", v: "PLAGE VERTE", ok: (V, S) => S.trimsOk },
			{ t: "Volets", v: "UP", ok: V => V.voletsAngle < 1 },
			{ t: "Frein de parc", v: "SERR\u00c9", ok: V => V.freinParc > 0.5 },
			{ t: "Ralenti", v: (V, S, P) => P.repos >= 120 ? "2 min FAITES" : "ENCORE " + minutesTexte(120 - P.repos), ok: (V, S, P) => P.repos >= 120 },
			{ t: "Moteur", v: "COUP\u00c9", ok: V => V.combustion < 0.5 },
			{ t: "S\u00e9lecteur carburant", v: "OFF", ok: V => Math.round(V.poignee) === 2 },
			{ t: "S\u00e9parateur inertiel", v: "ARR\u00caT", ok: V => V.separateur < 0.5, evt: "ANTI_ICE_TOGGLE_ENG1" },
			{ t: "R\u00e9chauffage pitot", v: "ARR\u00caT", ok: V => V.pitot < 0.5, evt: "PITOT_HEAT_TOGGLE" },
			{ t: "Pompe auxiliaire", v: "ARR\u00caT", ok: V => V.pompe < 0.5 },
			{ t: "G\u00e9n\u00e9ratrice (inter.)", v: "ARR\u00caT", ok: V => V.geneInter < 0.5 },
			{ t: "Feux et phares", v: "\u00c9TEINTS", ok: V => V.feuxNav < 0.5 && V.phares < 0.5 && V.phareRoulage < 0.5 },
			{ t: "Batterie", v: "ARR\u00caT" }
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

	/* ============================== 7. Elements dessines ============================== */

	/* jauge ronde : arc ouvert vers le bas, valeur au centre */
	class JaugeArc {
		constructor(parent, x, y, l, h, o) {
			const b = boite(parent, "jauge", x, y, l, h), cx = l / 2, cy = o.cy, r = o.r;
			this.ouverture = 114;
			this.echelles = o.autre ? [o.jauge, o.autre] : [o.jauge];
			this.fonds = this.echelles.map((j, i) => {
				const f = boite(b, "", 0, 0, l, h), s = dessin(f, l, h);
				for (let k = 0; k < j.zones.length; k++) {
					const z = j.zones[k];
					if (o.limite && k === 0) { arc(s, cx, cy, r, this.angle(j, z[0]), this.angle(j, z[1]), "s-gris", o.epaisseur); }
					const e = arc(s, cx, cy, r, this.angle(j, z[0]), this.angle(j, z[1]), "s-" + z[2], o.epaisseur);
					if (o.limite && k === 0) { this.vert = { e: e, cx: cx, cy: cy, r: r, j: j, a: z[0], b: z[1], fin: z[1] }; }
				}
				const reperes = o.reperes && o.reperes[i] ? o.reperes[i] : [];
				for (let k = 0; k < reperes.length; k++) {
					const a = this.angle(j, reperes[k]), p = polaire(cx, cy, r - o.epaisseur / 2, a), q = polaire(cx, cy, r + o.epaisseur / 2 + 4, a), t = polaire(cx, cy, r + o.epaisseur / 2 + 19, a);
					trait(s, p[0], p[1], q[0], q[1], "s-blanc", 2);
					etiquette(f, "t18 leg c", t[0] - 30, t[1] - 11, 60, 22, String(reperes[k]));
				}
				f.style.visibility = i === 0 ? "inherit" : "hidden";
				return f;
			});
			this.choix = 0;
			const pivot = boite(b, "", cx, cy, 0, 0), s = dessin(pivot, 24, 40), t = r - o.epaisseur / 2 - 2;
			s.style.left = "-12px";
			s.style.top = -t + "px";
			forme(s, "path", "index", { d: "M12 0L22 " + o.index + "L2 " + o.index + "Z" });
			this.index = new Mobile(pivot);
			const libre = Math.round(t - o.index) - 2;
			this.valeur = new Texte(b, o.police + " gras c", cx - libre, cy - 26, 2 * libre, 50);
			etiquette(b, "t18 leg c", cx - r, cy + o.bas, 2 * r, 24, o.titre);
			this.decimales = o.decimales || 0;
		}
		angle(j, v) { return -this.ouverture + 2 * this.ouverture * (borner(v, j.min, j.max) - j.min) / (j.max - j.min); }
		/* fin de l'arc vert, en unites de la jauge ; tout l'arc des 99,5 */
		limiter(v) {
			const g = this.vert;
			if (!g) { return; }
			const fin = v >= 99.5 || v <= 0 ? g.b : Math.round(v);
			if (fin === g.fin) { return; }
			g.fin = fin;
			g.e.setAttribute("d", cheminArc(g.cx, g.cy, g.r, this.angle(g.j, g.a), this.angle(g.j, fin)));
		}
		maj(v, couleur, choix) {
			if (choix !== undefined && choix !== this.choix) {
				this.fonds[this.choix].style.visibility = "hidden";
				this.fonds[choix].style.visibility = "inherit";
				this.choix = choix;
			}
			this.index.tourner(this.angle(this.echelles[this.choix], v));
			this.valeur.mettre(fixe(v, this.decimales), couleur);
		}
	}

	/* jauge en ligne : nom, valeur, bande de couleur et curseur */
	class JaugeBarre {
		constructor(parent, x, y, l, h, o) {
			const b = boite(parent, "jauge trait", x, y, l, h), g = 12, lb = l - 2 * g, yb = Math.round(h * 0.76), j = o.jauge;
			etiquette(b, "t20 leg g", g, 6, l * 0.56, 30, o.titre);
			this.valeur = new Texte(b, "t30 gras d", l - g - 88, 3, 88, 36);
			for (let k = 0; k < j.zones.length; k++) {
				const z = j.zones[k], x0 = lb * (z[0] - j.min) / (j.max - j.min), x1 = lb * (z[1] - j.min) / (j.max - j.min);
				boite(b, "f-" + z[2], g + x0, yb, Math.max(x1 - x0, 1), 8);
			}
			this.index = new Mobile(boite(b, "curseur", g - 9, yb - 12, 18, 12));
			this.j = j;
			this.lb = lb;
			this.decimales = o.decimales || 0;
		}
		maj(v, couleur) {
			const j = this.j;
			this.index.placer(this.lb * (borner(v, j.min, j.max) - j.min) / (j.max - j.min), 0);
			this.valeur.mettre(this.decimales ? fixe(v, this.decimales) : milliers(v), couleur);
		}
	}

	/* ------------------------------ horizon ------------------------------ */
	class Horizon {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "horizon", x, y, l, h), ppd = REGLAGES.pixelsTangage;
			const cx = l / 2, cy = Math.round(h / 2 + 4);
			this.butee = cy - 58;
			/* le plan ciel et sol couvre toujours l'ecran, meme incline et en butee */
			const r = Math.ceil(Math.sqrt(cx * cx + (cy + 4) * (cy + 4))) + 12, demi = r + this.butee;
			const monde = boite(b, "", cx - r, cy - demi, 2 * r, 2 * demi);
			boite(monde, "ciel", 0, 0, 2 * r, demi);
			boite(monde, "sol", 0, demi, 2 * r, demi);
			boite(monde, "ligne", 0, demi - 1.5, 2 * r, 3);
			this.monde = new Mobile(monde);

			/* echelle de tangage, dans une fenetre fixe */
			const fy = 104, fh = h - 104 - 92, fl = Math.min(l - 40, 300);
			const fenetre = boite(b, "fenetre", cx - fl / 2, fy, fl, fh);
			const he = 2 * 92 * ppd, le = 300;
			const echelle = boite(fenetre, "", fl / 2 - le / 2, cy - fy - he / 2, le, he), s = dessin(echelle, le, he);
			for (let a = -90; a <= 90; a += 2.5) {
				if (a === 0 || (Math.abs(a) > 30 && a % 10 !== 0)) { continue; }
				const yl = he / 2 - a * ppd, d = a % 10 === 0 ? 52 : a % 5 === 0 ? 32 : 16;
				trait(s, le / 2 - d, yl, le / 2 + d, yl, "s-noir", 5);
				trait(s, le / 2 - d, yl, le / 2 + d, yl, "s-blanc", 3);
				if (a % 10 === 0) {
					/* petits retours vers l'horizon : on voit de quel cote il est */
					const v = a > 0 ? 9 : -9;
					trait(s, le / 2 - d, yl, le / 2 - d, yl + v, "s-blanc", 3);
					trait(s, le / 2 + d, yl, le / 2 + d, yl + v, "s-blanc", 3);
					etiquette(echelle, "t22 gras d ombre", le / 2 - d - 48, yl - 14, 40, 28, String(Math.abs(a)));
					etiquette(echelle, "t22 gras g ombre", le / 2 + d + 8, yl - 14, 40, 28, String(Math.abs(a)));
				}
			}
			/* fleches rouges vers l'horizon aux grandes assiettes */
			for (let a = 35; a <= 75; a += 20) {
				for (let c = -1; c <= 1; c += 2) {
					const yf = he / 2 - c * a * ppd, sens = c * 42;
					forme(s, "path", "fleche", { d: "M" + (le / 2 - 46) + " " + (yf - sens) + "L" + le / 2 + " " + yf + "L" + (le / 2 + 46) + " " + (yf - sens) });
				}
			}
			this.echelle = new Mobile(echelle);

			/* echelle d'inclinaison fixe et index mobile */
			const R = Math.min(cx - 14, cy - 68), fixeDessin = dessin(b, l, h);
			const marques = [10, 20, 30, 45, 60];
			for (let i = 0; i < marques.length; i++) {
				for (let c = -1; c <= 1; c += 2) {
					const a = c * marques[i], q = marques[i] % 30 === 0 ? 20 : 12, p0 = polaire(cx, cy, R, a), p1 = polaire(cx, cy, R + q, a);
					trait(fixeDessin, p0[0], p0[1], p1[0], p1[1], "s-noir", 6);
					trait(fixeDessin, p0[0], p0[1], p1[0], p1[1], "s-blanc", 3);
				}
			}
			forme(fixeDessin, "path", "repere", { d: "M" + cx + " " + (cy - R) + "l-11 -18h22Z" });
			const pivot = boite(b, "", cx, cy, 0, 0), si = dessin(pivot, 30, 24);
			si.style.left = "-15px";
			si.style.top = -R + 2 + "px";
			this.triangle = forme(si, "path", "sonde", { d: "M15 1L27 21H3Z" });
			this.etatTriangle = new Etat(this.triangle);
			this.pointeur = new Mobile(pivot);

			/* maquette de l'avion : fixe */
			const aile = "M" + (cx - 172) + " " + cy + "h72v18M" + (cx + 172) + " " + cy + "h-72v18";
			forme(fixeDessin, "path", "maquette-fond", { d: aile });
			forme(fixeDessin, "path", "maquette", { d: aile });
			forme(fixeDessin, "circle", "maquette-centre", { cx: cx, cy: cy, r: 5 });

			/* bille dans son tube */
			const yb = h - 34, lt = 196;
			boite(b, "tube", cx - lt / 2, yb, lt, 28);
			this.demiBille = lt / 2 - 14;
			this.bille = new Mobile(boite(b, "bille", cx - 11, yb + 3, 22, 22));
			boite(b, "f-noir", cx - 17, yb, 3, 28);
			boite(b, "f-noir", cx + 14, yb, 3, 28);
			this.diviseur = 1;

			/* hauteur au-dessus du sol */
			const hs = boite(b, "cartouche", cx - 88, h - 82, 176, 42);
			etiquette(hs, "t18 leg g", 10, 0, 50, 40, "SOL");
			this.hauteur = new Texte(hs, "t32 gras d", 46, 0, 92, 40);
			etiquette(hs, "t18 leg g", 144, 0, 30, 42, "ft");
			this.cadreHauteur = new Mobile(hs, false);

			/* facteur de charge, discret */
			this.g = new Texte(b, "t22 g ombre", 10, h - 34, 72, 28);

			const lb = Math.min(l - 12, 440);
			this.bandeau = new Texte(b, "t32 gras c bandeau", cx - lb / 2, 5, lb, 46);
			this.cadreBandeau = new Mobile(this.bandeau.e, false);
			this.cadreBandeau.montrer(false);
		}
		rapide(V) {
			const p = V.tangage * REGLAGES.pixelsTangage;
			this.monde.tourner(-V.roulis, borner(p, -this.butee, this.butee));
			this.echelle.tourner(-V.roulis, p);
			this.pointeur.tourner(-V.roulis);
		}
		lent(V, volets) {
			/* la documentation annonce -127 a 127, le code publie par Microsoft lit -1 a 1 : on accepte les deux */
			if (this.diviseur === 1 && Math.abs(V.bille) > 1.5) { this.diviseur = 127; }
			this.bille.placer(borner(V.bille / this.diviseur, -1, 1) * this.demiBille, 0);
			const i = Math.abs(V.roulis);
			this.etatTriangle.mettre(i > 60 ? "rouge" : i > 45 ? "ambre" : "blanc");
			const haut = V.hauteur;
			this.cadreHauteur.montrer(haut < REGLAGES.hauteurMax);
			if (haut < REGLAGES.hauteurMax) {
				const pas = haut < 200 ? 1 : haut < 1000 ? 10 : 50;
				this.hauteur.mettre(milliers(Math.max(0, Math.round(haut / pas) * pas)));
			}
			/* limites : -1.5 a 3.8 g volets rentres (3.5 au-dessus de 6 579 lb), 0 a 2 g volets sortis [O] */
			const maxi = volets ? 2 : V.masse > 6579 ? 3.5 : 3.8, mini = volets ? 0 : -1.5, g = V.g;
			this.g.mettre(fixe(g, 1) + " g", g > maxi || g < mini ? "rouge" : g > maxi - 0.4 || g < mini + 0.4 ? "ambre" : "blanc");
		}
		alarme(a) {
			this.cadreBandeau.montrer(!!a);
			if (a) { this.bandeau.mettre(a); }
		}
	}

	/* ------------------------------ vitesse ------------------------------ */
	class RubanVitesse {
		constructor(parent, x, y, l, h) {
			const k = this.k = REGLAGES.pixelsNoeud, vm = this.vm = 330, N = VITESSES;
			const b = boite(parent, "ruban", x, y, l, h), haut = vm * k + 40;
			const bande = boite(b, "", 0, 0, l, haut), s = dessin(bande, l, haut);
			this.yc = Math.round(h / 2);
			const yDe = v => (vm - v) * k;
			for (let v = 0; v <= vm; v += 5) {
				const long = v % 10 === 0;
				trait(s, long ? 56 : 64, yDe(v), 74, yDe(v), "s-blanc", 2);
				if (v % 20 === 0) { etiquette(bande, "t24 d", 0, yDe(v) - 15, 52, 30, String(v)); }
			}
			/* arcs du manuel : rouge, blanc epais, blanc et vert, vert, hachures */
			const segment = (v0, v1, classe, dx, la) => boite(bande, "f-" + classe, 75 + dx, yDe(v1), la, (v1 - v0) * k);
			segment(0, N.rougeBas, "rouge", 0, 13);
			segment(N.rougeBas, N.blancEpais, "blanc", 0, 13);
			segment(N.blancEpais, N.vfeLdg, "blanc", 0, 5);
			segment(N.blancEpais, N.vfeLdg, "vert", 6, 7);
			segment(N.vfeLdg, N.vmo, "vert", 0, 13);
			segment(N.vmo, vm, "blanc", 0, 13);
			for (let yy = 0; yy < yDe(N.vmo) - 6; yy += 16) {
				forme(s, "path", "hachure", { d: "M75 " + (yy + 8) + "l13 -8v8l-13 8Z" });
			}
			s.style.zIndex = 1;
			trait(s, 70, yDe(N.vfeTo), 94, yDe(N.vfeTo), "s-blanc", 4);
			this.bande = new Mobile(bande);

			/* reperes : rotation, montee, approche */
			this.reperes = {};
			const poser = (cle, lettre) => {
				const e = boite(bande, "drapeau", 90, 0, l - 90, 24);
				boite(e, "pointe", 0, 4, 8, 16);
				etiquette(e, "t18 gras c", 2, 0, l - 96, 24, lettre);
				this.reperes[cle] = { e: e, v: -1, vu: true };
			};
			poser("r", "R");
			poser("y", "Y");
			poser("a", "A");

			this.tendance = new Mobile(boite(b, "f-cyan pose", 89, 0, 6, 1));
			this.tendance.montrer(false);

			const c = boite(b, "lecture", 0, this.yc - 29, 72, 58);
			boite(b, "bec-droit", 72, this.yc - 9, 10, 18);
			this.lecture = new Texte(c, "t36 gras c", 0, 0, 70, 54);
			etiquette(b, "t18 leg c entete", 0, 0, l, 26, "kt");

			this.precedente = null;
			this.acceleration = 0;
		}
		placerRepere(cle, v, montrer) {
			const r = this.reperes[cle];
			if (v !== r.v) { r.v = v; r.e.style.top = (this.vm - v) * this.k - 12 + "px"; }
			if (montrer !== r.vu) { r.vu = montrer; r.e.style.visibility = montrer ? "inherit" : "hidden"; }
		}
		rapide(V, dt) {
			const v = borner(V.ias, 0, this.vm);
			this.bande.placer(0, this.yc - (this.vm - v) * this.k);
			/* tendance : vitesse atteinte dans six secondes si l'acceleration dure */
			if (this.precedente !== null && dt > 0) {
				const brute = (V.ias - this.precedente) / dt;
				this.acceleration += (borner(brute, -15, 15) - this.acceleration) * (1 - Math.exp(-dt / 1.2));
			}
			this.precedente = V.ias;
			const h = borner(this.acceleration * 6 * this.k, -this.yc + 30, this.yc - 6), a = Math.abs(h);
			const vu = a > 4 && V.ias > 30;
			this.tendance.montrer(vu);
			if (vu) { this.tendance.etirer(h > 0 ? this.yc - h : this.yc, a); }
		}
		lent(V, S, g) {
			/* sous 20 noeuds, l'anemometre n'est pas fiable */
			const marge = S.vs * Math.sqrt(borner(g, 0.3, 4));
			let c = "blanc";
			if (V.ias > VITESSES.vmo || (!S.sol && V.ias < marge)) { c = "rouge"; } else if (!S.sol && V.ias < marge * 1.1) { c = "ambre"; }
			this.lecture.mettre(V.ias < 20 ? "- -" : String(Math.round(V.ias)), c);
		}
	}

	/* ------------------------------ altitude ------------------------------ */
	class RubanAltitude {
		constructor(parent, x, y, l, h) {
			const k = this.k = REGLAGES.pixelsCentaine / 100;
			const b = boite(parent, "ruban", x, y, l, h);
			this.yc = Math.round(h / 2);
			/* sol : le bord superieur atteint le milieu quand les roues touchent */
			this.sol = new Mobile(boite(b, "relief", 0, 0, l, h));
			const bande = boite(b, "", 0, 0, l, 1);
			this.bande = new Mobile(bande);
			this.n = Math.ceil(h / REGLAGES.pixelsCentaine) + 3;
			this.lignes = [];
			for (let i = 0; i < this.n; i++) {
				const e = boite(bande, "", 0, 0, l, 30);
				boite(e, "f-blanc", 0, 14, 12, 2);
				this.lignes.push({ e: e, t: new Texte(e, "t24 d", 14, 0, l - 22, 30), a: null });
			}
			this.reference = 0;
			this.centaine = null;
			const c = boite(b, "lecture", 14, this.yc - 29, l - 14, 58);
			boite(b, "bec-gauche", 4, this.yc - 9, 10, 18);
			this.lecture = new Texte(c, "t30 gras d", 0, 0, l - 24, 54);
			etiquette(b, "t18 leg c entete", 0, 0, l, 26, "ALT ft");
		}
		rapide(V) {
			const a = V.altitude, centaine = Math.floor(a / 100);
			let refaire = false;
			if (Math.abs(a - this.reference) > 1000) { this.reference = Math.round(a / 1000) * 1000; refaire = true; }
			if (refaire || centaine !== this.centaine) {
				this.centaine = centaine;
				const bas = centaine - (this.n >> 1) + 1;
				for (let i = 0; i < this.n; i++) {
					const valeur = (bas + i) * 100, ligne = this.lignes[reste(bas + i, this.n)];
					if (refaire || ligne.a !== valeur) {
						ligne.a = valeur;
						ligne.e.style.top = Math.round(-(valeur - this.reference) * this.k * 10) / 10 - 15 + "px";
						ligne.t.mettre(milliers(valeur));
					}
				}
			}
			this.bande.placer(0, this.yc + (a - this.reference) * this.k);
			this.sol.placer(0, borner(this.yc + V.hauteur * this.k, 0, 2000));
			this.lecture.mettre(milliers(Math.round(a / 10) * 10));
		}
	}

	/* ------------------------------ variometre ------------------------------ */
	class Variometre {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "ruban", x, y, l, h), s = dessin(b, l, h);
			this.yc = Math.round(h / 2);
			this.demi = this.yc - 44;
			const marques = [500, 1000, 2000, 4000];
			for (let i = 0; i < marques.length; i++) {
				for (let c = -1; c <= 1; c += 2) {
					const yy = this.yc - c * this.hauteur(marques[i]), long = marques[i] !== 500;
					trait(s, 4, yy, long ? 20 : 14, yy, "s-blanc", 2);
					if (long) { etiquette(b, "t20 leg g", 26, yy - 13, 30, 26, String(marques[i] / 1000)); }
				}
			}
			trait(s, 4, this.yc, 24, this.yc, "s-blanc", 3);
			this.barre = new Mobile(boite(b, "f-cyan pose", 5, 0, 8, 1));
			const e = boite(b, "bulle", 0, -15, l, 30);
			this.bulle = new Mobile(e);
			this.texte = new Texte(e, "t20 gras c", 0, 0, l - 2, 28);
			etiquette(b, "t18 leg c entete", 0, 0, l, 26, "ft/min");
		}
		hauteur(v) { return this.demi * interpoler([[0, 0], [500, 0.27], [1000, 0.48], [2000, 0.73], [4000, 1]], v); }
		maj(V) {
			const v = V.vs, y = (v < 0 ? -1 : 1) * this.hauteur(Math.abs(v)), a = Math.abs(y);
			this.barre.etirer(y > 0 ? this.yc - y : this.yc, a);
			this.bulle.placer(0, this.yc - y);
			this.texte.mettre(String(Math.round(v / 50) * 50 || 0));
		}
	}

	/* ------------------------------ rose de cap ------------------------------ */
	class Rose {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h), cx = Math.round(l / 2), R = Math.min(Math.floor((h - 56) / 2), Math.floor(l / 2) - 8), cy = h - R - 6;
			const disque = boite(b, "", cx - R, cy - R, 2 * R, 2 * R), s = dessin(disque, 2 * R, 2 * R);
			forme(s, "circle", "cadran", { cx: R, cy: R, r: R - 1 });
			const lettres = { 0: "N", 90: "E", 180: "S", 270: "W" };
			for (let a = 0; a < 360; a += 5) {
				const q = a % 10 === 0 ? 14 : 8, p0 = polaire(R, R, R - 3, a), p1 = polaire(R, R, R - 3 - q, a);
				trait(s, p0[0], p0[1], p1[0], p1[1], "s-blanc", a % 30 === 0 ? 3 : 2);
				if (a % 30 === 0) {
					const t = polaire(R, R, R - 33, a), e = etiquette(disque, (a % 90 === 0 ? "t24 gras c" : "t22 c"), t[0] - 22, t[1] - 15, 44, 30, lettres[a] || String(a / 10));
					e.style.transform = "rotate(" + a + "deg)";
				}
			}
			this.disque = new Mobile(disque);
			/* route : losange sur le bord */
			const pivot = boite(b, "", cx, cy, 0, 0), sr = dessin(pivot, 24, 24);
			sr.style.left = "-12px";
			sr.style.top = -R - 4 + "px";
			forme(sr, "path", "losange", { d: "M12 1L21 12L12 23L3 12Z" });
			this.route = new Mobile(pivot);
			const f = dessin(b, l, h);
			forme(f, "path", "repere", { d: "M" + cx + " " + (cy - R + 2) + "l-10 -14h20Z" });
			/* silhouette vue de dessus */
			forme(f, "path", "silhouette", { d: "M" + cx + " " + (cy - 34) + "c4 6 5 12 5 22l34 6v7l-34 1l-2 20l12 5v5l-15 -1l-15 1v-5l12 -5l-2 -20l-34 -1v-7l34 -6c0 -10 1 -16 5 -22Z" });
			const c = boite(b, "lecture", cx - 58, 4, 116, 40);
			etiquette(c, "t18 leg g", 8, 0, 40, 36, "CAP");
			this.lecture = new Texte(c, "t30 gras d", 40, 0, 66, 36);
		}
		rapide(V) { this.disque.tourner(-V.cap); }
		lent(V) {
			this.lecture.mettre(capTexte(V.cap));
			const vu = V.vsol > 8;
			this.route.montrer(vu);
			if (vu) { this.route.tourner(ecart(V.route - V.cap)); }
		}
	}

	/* ------------------------------ vitesses et vent ------------------------------ */
	class BlocNavigation {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h);
			const ligne = (yy, nom, unite) => {
				etiquette(b, "t18 leg g", 12, yy, 100, 36, nom);
				const t = new Texte(b, "t30 gras d", l - 128, yy, 84, 36);
				etiquette(b, "t18 leg g", l - 38, yy + 2, 30, 36, unite);
				return t;
			};
			this.sol = ligne(6, "VIT. SOL", "kt");
			this.vraie = ligne(42, "VRAIE", "kt");
			this.route = ligne(78, "ROUTE", "\u00b0");
			boite(b, "filet", 10, 120, l - 20, 1);
			etiquette(b, "t18 leg g", 12, 126, 60, 30, "VENT");
			this.vent = new Texte(b, "t24 gras g", 12, 154, 130, 32);
			const rond = boite(b, "", l - 68, 128, 56, 56), s = dessin(rond, 56, 56);
			forme(s, "path", "vent", { d: "M28 4V46M28 54L17 38H39Z" });
			this.fleche = new Mobile(rond);
			boite(b, "filet", 10, 192, l - 20, 1);
			etiquette(b, "t18 leg g", 12, 196, l - 24, 26, "REP\u00c8RES (kt)");
			const cl = (l - 16) / 3, cases = [["VR", "r"], ["VY", "y"], ["APPR.", "a"]];
			this.reperes = {};
			for (let i = 0; i < 3; i++) {
				etiquette(b, "t18 cyan c", 8 + i * cl, 226, cl, 26, cases[i][0]);
				this.reperes[cases[i][1]] = new Texte(b, "t28 gras c", 8 + i * cl, 252, cl, 36);
			}
			this.reperes.y.mettre(String(VITESSES.vy));
		}
		maj(V, S) {
			this.sol.mettre(String(Math.round(V.vsol)));
			this.vraie.mettre(V.tas < 20 ? "- -" : String(Math.round(V.tas)));
			this.route.mettre(V.vsol > 8 ? capTexte(V.route) : "- - -");
			const d = reste(V.ventDe - V.declinaison, 360), f = V.vent;
			this.fleche.montrer(f >= 1);
			if (f >= 1) {
				/* dessinee vers le bas : vent de face ; elle montre ou va le vent, vu de l'avion */
				this.fleche.tourner(ecart(d - V.cap));
				this.vent.mettre(capTexte(Math.round(d / 5) * 5) + "\u00b0 / " + Math.round(f));
			} else { this.vent.mettre("CALME"); }
			this.reperes.r.mettre(String(S.vr));
			this.reperes.a.mettre(String(S.approche));
		}
	}

	/* ------------------------------ calage altimetrique ------------------------------ */
	class BlocCalage {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h);
			etiquette(b, "t18 leg g", 12, 6, l - 24, 26, "CALAGE ALTIM\u00c8TRE");
			this.mb = new Texte(b, "t36 gras cyan d", 12, 32, 116, 46);
			this.unite = new Texte(b, "t20 leg g", 136, 36, 90, 42);
			this.hg = new Texte(b, "t28 cyan d", 12, 76, 116, 36);
			etiquette(b, "t20 leg g", 136, 77, 60, 36, "inHg");
			const lb = Math.floor((l - 36) / 3);
			this.boutons = [];
			this.bouton(b, 12, 118, lb, "-", () => this.regler("KOHLSMAN_DEC"));
			this.bouton(b, 18 + lb, 118, lb, "STD", () => this.standard());
			this.bouton(b, 24 + 2 * lb, 118, lb, "+", () => this.regler("KOHLSMAN_INC"));
			boite(b, "filet", 10, 184, l - 20, 1);
			etiquette(b, "t18 leg g", 12, 192, 110, 36, "MASSE");
			this.masse = new Texte(b, "t26 gras d", 70, 192, l - 116, 36);
			etiquette(b, "t18 leg g", l - 38, 194, 30, 36, "lb");
			this.kg = new Texte(b, "t26 gras d", 70, 226, l - 116, 36);
			etiquette(b, "t18 leg g", l - 38, 228, 30, 36, "kg");
			etiquette(b, "t18 leg g", 12, 262, 120, 36, "AIR EXT.");
			this.air = new Texte(b, "t26 gras d", 100, 262, l - 146, 36);
			etiquette(b, "t18 leg g", l - 38, 264, 30, 36, "\u00b0C");
			this.std = false;
			this.drapeau = false;
		}
		bouton(b, x, y, l, texte, action) {
			const e = etiquette(b, "t24 gras c bouton", x, y, l, 56, texte);
			e.style.lineHeight = "52px";
			e.addEventListener("click", action);
			this.boutons.push(e);
		}
		/* un cran de calage ; un altimetre tenu sur le standard en sort d'abord, sinon rien ne bougerait */
		regler(evenement) {
			this.lacher();
			envoyer(evenement);
		}
		/* STD, puis retour a la pression du moment */
		standard() {
			if (this.std) {
				this.lacher();
				envoyer("BAROMETRIC");
			} else {
				envoyer("BAROMETRIC_STD_PRESSURE");
			}
		}
		lacher() {
			if (this.drapeau) { ecrire("KOHLSMAN SETTING STD:1", "bool", 0); }
		}
		/* standard : drapeau du simulateur, ou calage a 1013,25 hPa (la documentation ne dit pas si l'evenement leve le drapeau) */
		maj(V) {
			this.drapeau = V.calageStd > 0.5;
			this.std = this.drapeau || Math.abs(V.calageMb - 1013.25) < 0.06;
			this.mb.mettre(this.std ? "STD" : String(Math.round(V.calageMb)));
			this.unite.mettre(this.std ? "1013 hPa" : "hPa");
			this.hg.mettre(this.std ? "29.92" : fixe(V.calageHg, 2));
			this.masse.mettre(milliers(Math.round(V.masse / 10) * 10));
			this.kg.mettre(milliers(Math.round(V.masse * 0.45359237 / 10) * 10));
			this.air.mettre(String(Math.round(V.air) || 0));
		}
	}

	/* ============================== 8. Page pfd : bandeaux ============================== */

	/* barre horizontale de remplissage, 0 a 1 */
	class Remplissage {
		constructor(parent, classe, x, y, l, h) {
			this.fond = boite(parent, "rail", x, y, l, h);
			this.e = boite(this.fond, classe, 0, 0, l, h);
			this.e.style.transformOrigin = "0 0";
			this.c = new Etat(this.e);
			this.k = -1;
		}
		maj(k, couleur) {
			k = Math.round(borner(k, 0, 1) * 500) / 500;
			if (k !== this.k) { this.k = k; this.e.style.transform = "scale(" + k + ",1)"; }
			this.c.mettre(couleur);
		}
	}

	class BandeauMoteur {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h), ha = 180, hc = 168, hb = (h - ha - hc) / 6;
			this.couple = new JaugeArc(b, 0, 0, l, ha, { jauge: JAUGES.couple, r: 92, cy: 106, epaisseur: 13, index: 26, police: "t44", bas: 34, titre: "COUPLE %", limite: true });
			const barre = (i, jauge, titre, decimales) => new JaugeBarre(b, 0, ha + i * hb, l, hb, { jauge: jauge, titre: titre, decimales: decimales });
			this.itt = barre(0, JAUGES.itt, "ITT \u00b0C");
			this.ng = barre(1, JAUGES.ng, "Ng %", 1);
			this.np = barre(2, JAUGES.helice, "H\u00e9lice tr/min");
			this.debit = barre(3, JAUGES.debit, "D\u00e9bit gal/h");
			this.huileP = barre(4, JAUGES.huileP, "Huile psi");
			this.huileT = barre(5, JAUGES.huileT, "Huile \u00b0C");
			const c = boite(b, "jauge trait", 0, h - hc, l, hc);
			etiquette(c, "t20 leg g", 12, 6, 130, 36, "Carburant");
			this.total = new Texte(c, "t30 gras d", 110, 4, l - 164, 38);
			etiquette(c, "t18 leg g", l - 48, 8, 46, 36, "gal");
			this.niveaux = ["G", "D"].map((lettre, i) => {
				const yy = 48 + i * 34;
				etiquette(c, "t20 leg g", 12, yy, 20, 30, lettre);
				return { r: new Remplissage(c, "plein", 36, yy + 9, l - 100, 12), t: new Texte(c, "t24 gras d", l - 62, yy, 50, 30) };
			});
			etiquette(c, "t20 leg g", 12, 122, 110, 36, "Autonomie");
			this.reste = new Texte(c, "t26 gras d", 110, 121, l - 122, 38);
		}
		rapide(V, M) { this.couple.maj(V.couple, M.couple); }
		maj(V, M) {
			this.itt.maj(V.itt, M.itt);
			this.ng.maj(V.ng, M.ng);
			this.np.maj(Math.round(V.np / 5) * 5, M.np);
		}
		lent(V, S, M) {
			this.couple.limiter(V.dispo);
			this.debit.maj(V.debit, "blanc");
			this.huileP.maj(V.huileP, M.huileP);
			this.huileT.maj(V.huileT, M.huileT);
			this.total.mettre(String(Math.round(S.utilisable)));
			const q = [V.gauche, V.droite];
			for (let i = 0; i < 2; i++) {
				const c = q[i] <= 9 ? "ambre" : "blanc";
				this.niveaux[i].r.maj(q[i] / RESERVOIR, c);
				this.niveaux[i].t.mettre(String(Math.round(q[i])), c);
			}
			this.reste.mettre(dureeTexte(autonomie(V, S)));
		}
	}

	class VueVolets {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h), g = 28, lb = l - 2 * g;
			etiquette(b, "t18 leg g", 10, 4, 90, 28, "VOLETS");
			this.etat = new Texte(b, "t24 gras d", 78, 2, l - 88, 32);
			this.crans = [0, 10, 34];
			this.x = a => lb * borner(a, 0, 34) / 34;
			boite(b, "f-gris", g, 50, lb, 4);
			this.noms = NOMS_VOLETS.map((nom, i) => {
				const xm = g + this.x(this.crans[i]);
				boite(b, "f-blanc", xm - 1, 46, 3, 12);
				return new Etat(etiquette(b, "t18 gras c", xm - 27, 58, 54, 24, nom));
			});
			this.index = new Mobile(boite(b, "curseur", g - 9, 36, 18, 12));
		}
		maj(V) {
			const i = borner(Math.round(V.voletsIndex), 0, 2), a = V.voletsAngle, pret = Math.abs(a - this.crans[i]) < 0.6;
			this.index.placer(this.x(a), 0);
			this.etat.mettre((pret ? NOMS_VOLETS[i] : "VERS " + NOMS_VOLETS[i]) + (pret ? "  " : " ") + Math.round(a) + "\u00b0", pret ? "blanc" : "cyan");
			for (let k = 0; k < 3; k++) { this.noms[k].mettre(k === i ? (pret ? "blanc" : "cyan") : "gris"); }
		}
	}

	class VueTrain {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h);
			etiquette(b, "t18 leg g", 10, 4, 80, 28, "TRAIN");
			this.etat = new Texte(b, "t22 gras g", 10, 32, 112, 30);
			this.levier = new Texte(b, "t18 leg g", 10, 62, 112, 26);
			const jambe = (xx, yy, nom) => new Etat(etiquette(b, "t20 gras c jambe", xx, yy, 46, 38, nom));
			this.av = jambe(l - 104, 8, "AV");
			this.g = jambe(l - 156, 50, "G");
			this.d = jambe(l - 52, 50, "D");
		}
		maj(V, S) {
			const c = p => p > 0.99 ? "vert" : p < 0.01 ? "gris" : "bouge";
			this.av.mettre(c(V.trainAv));
			this.g.mettre(c(V.trainG));
			this.d.mettre(c(V.trainD));
			if (S.trainSorti) { this.etat.mettre("SORTI", "vert"); } else if (S.trainRentre) { this.etat.mettre("RENTR\u00c9", S.trainManquant ? "ambre" : "blanc"); } else { this.etat.mettre("TRANSIT", "ambre"); }
			this.levier.mettre(V.trainLevier > 0.5 ? "levier bas" : "levier haut");
		}
	}

	class VueTrims {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h), g = 100, lb = l - g - 60;
			etiquette(b, "t18 leg g", 10, 2, l - 20, 26, "COMPENSATEURS");
			this.lignes = [["Tangage", "trimTangage"], ["Lacet", "trimLacet"], ["Roulis", "trimRoulis"]].map((d, i) => {
				const yy = 28 + i * 28, plage = REGLAGES[d[1]], xDe = v => lb * (borner(v, -100, 100) + 100) / 200;
				etiquette(b, "t18 leg g", 10, yy, 88, 26, d[0]);
				boite(b, "f-gris", g, yy + 12, lb, 3);
				boite(b, "f-vert", g + xDe(plage[0]), yy + 9, xDe(plage[1]) - xDe(plage[0]), 9);
				boite(b, "f-blanc", g + lb / 2 - 1, yy + 4, 2, 19);
				return {
					cle: d[1], plage: plage, x: xDe,
					index: new Mobile(boite(b, "reglette", g - 4, yy + 2, 8, 23)),
					t: new Texte(b, "t18 gras d", l - 56, yy, 46, 26)
				};
			});
		}
		maj(V, S) {
			for (let i = 0; i < 3; i++) {
				const r = this.lignes[i], v = V[r.cle];
				r.index.placer(r.x(v), 0);
				r.t.mettre((v > 0.5 ? "+" : "") + (Math.round(v) || 0), S.sol && !dans(v, r.plage) ? "ambre" : "blanc");
			}
		}
	}

	class VueFreins {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h);
			etiquette(b, "t18 leg g", 10, 5, 140, 28, "FREIN DE PARC");
			this.parc = new Texte(b, "t20 gras c etiquette", l - 92, 4, 82, 30);
			etiquette(b, "t18 leg g", 10, 37, 84, 26, "P\u00c9DALES");
			const lb = Math.floor((l - 96 - 10 - 2 * 20 - 8) / 2);
			this.g = new Remplissage(b, "plein", 116, 44, lb, 12);
			etiquette(b, "t18 leg g", 98, 37, 18, 26, "G");
			this.d = new Remplissage(b, "plein", 116 + lb + 28, 44, lb, 12);
			etiquette(b, "t18 leg g", 116 + lb + 10, 37, 18, 26, "D");
			etiquette(b, "t18 leg g", 10, 64, 130, 26, "A\u00c9ROFREINS");
			etiquette(b, "t18 leg d", 140, 64, l - 150, 26, "aucun");
		}
		maj(V) {
			this.parc.mettre(V.freinParc > 0.5 ? "SERR\u00c9" : "LIBRE", V.freinParc > 0.5 ? "rouge" : "gris");
			this.g.maj(V.freinG / 100, "blanc");
			this.d.maj(V.freinD / 100, "blanc");
		}
	}

	class VueCourant {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h);
			const ligne = (yy, nom) => {
				etiquette(b, "t18 leg g", 10, yy, 74, 34, nom);
				etiquette(b, "t18 leg g", l - 112, yy, 20, 34, "V");
				etiquette(b, "t18 leg g", l - 24, yy, 20, 34, "A");
				return { v: new Texte(b, "t24 gras d", 76, yy, l - 192, 34), a: new Texte(b, "t24 gras d", l - 92, yy, 64, 34) };
			};
			this.batterie = ligne(5, "BATT.");
			this.gene = ligne(42, "G\u00c9N\u00c9.");
		}
		maj(V, S) {
			this.batterie.v.mettre(fixe(S.battV, 1), V.battOk < 0.5 || S.battV < 22 ? "ambre" : "blanc");
			this.batterie.a.mettre(String(Math.round(V.battA) || 0), Math.abs(V.battA) > 50 ? "ambre" : "blanc");
			const ok = V.geneOk > 0.5 && V.geneInter > 0.5 && V.geneV >= 27;
			this.gene.v.mettre(fixe(V.geneV, 1), ok ? "vert" : "ambre");
			this.gene.a.mettre(String(Math.round(V.geneA) || 0), V.geneA > 300 ? "rouge" : "blanc");
		}
	}

	/* nom de la premiere ouverture non fermee */
	function etatPortes(V) {
		const o = [];
		if (V.porteCabine > 0.01) { o.push("CABINE"); }
		if (V.portePilote > 0.01) { o.push("PILOTE"); }
		if (V.issue > 0.01) { o.push("ISSUE"); }
		const grave = o.length > 0;
		if (V.coffre > 0.01) { o.push("SOUTE"); }
		return { texte: o.length === 0 ? "FERM\u00c9ES" : o.length === 1 ? o[0] : o.length + " OUVERTES", couleur: grave ? "rouge" : o.length ? "ambre" : "blanc" };
	}

	class VueAlarmes {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h), pas = 32;
			this.n = Math.floor((h - 8) / pas);
			this.lignes = [];
			for (let i = 0; i < this.n; i++) { this.lignes.push(new Texte(b, "t20 gras g alarme", 5, 4 + i * pas, l - 12, pas - 2)); }
			this.vide = etiquette(b, "t20 leg c", 5, 4, l - 12, 30, "AUCUNE ALARME");
			this.cle = null;
		}
		maj(actives, horloge) {
			let cle = "", neuves = false;
			for (let i = 0; i < actives.length; i++) { cle += actives[i].a.texte + "|"; if (actives[i].a.n === 3 && actives[i].age < 4) { neuves = true; } }
			/* une alarme rouge clignote quatre secondes, puis reste fixe */
			const phase = neuves && Math.floor(horloge * 3) % 2 === 0;
			if (cle === this.cle && phase === this.phase) { return; }
			this.cle = cle;
			this.phase = phase;
			this.vide.style.visibility = actives.length ? "hidden" : "inherit";
			for (let i = 0; i < this.n; i++) {
				const s = actives[i], l = this.lignes[i];
				if (!s) { l.mettre("", "vide"); continue; }
				if (i === this.n - 1 && actives.length > this.n) { l.mettre("+ " + (actives.length - i) + " AUTRES", "blanc"); continue; }
				l.mettre(s.a.texte, s.a.n === 3 ? (phase && s.age < 4 ? "eclat" : "rouge") : s.a.n === 2 ? "ambre" : "blanc");
			}
		}
	}

	class PagePfd {
		constructor(racine, L, H) {
			const G = 232, D = 262, J = 6, xc = G + J, lc = L - G - D - 2 * J, bas = 306, hv = H - bas - J;
			this.bandeauMoteur = new BandeauMoteur(racine, 0, 0, G, H);

			const lV = 118, lA = 126, lZ = 68, j = 3, lH = lc - lV - lA - lZ - 3 * j;
			this.vitesse = new RubanVitesse(racine, xc, 0, lV, hv);
			this.horizon = new Horizon(racine, xc + lV + j, 0, lH, hv);
			this.altitude = new RubanAltitude(racine, xc + lV + lH + 2 * j, 0, lA, hv);
			this.vario = new Variometre(racine, xc + lc - lZ, 0, lZ, hv);

			const yb = hv + J, lg = 220, ld = 236;
			this.navigation = new BlocNavigation(racine, xc, yb, lg, bas);
			this.rose = new Rose(racine, xc + lg + J, yb, lc - lg - ld - 2 * J, bas);
			this.calage = new BlocCalage(racine, xc + lc - ld, yb, ld, bas);

			const xd = L - D, h = [84, 98, 114, 94, 82, 42], e = 4;
			const ha = H - h.reduce((a, b) => a + b, 0) - 6 * e;
			let y = ha + e;
			const suivant = i => { const v = y; y += h[i] + e; return v; };
			this.vueAlarmes = new VueAlarmes(racine, xd, 0, D, ha);
			this.volets = new VueVolets(racine, xd, suivant(0), D, h[0]);
			this.train = new VueTrain(racine, xd, suivant(1), D, h[1]);
			this.trims = new VueTrims(racine, xd, suivant(2), D, h[2]);
			this.freins = new VueFreins(racine, xd, suivant(3), D, h[3]);
			this.courant = new VueCourant(racine, xd, suivant(4), D, h[4]);
			const p = boite(racine, "bloc", xd, suivant(5), D, h[5]);
			etiquette(p, "t18 leg g", 10, 0, 90, 40, "PORTES");
			this.portes = new Texte(p, "t20 gras d", 96, 0, D - 108, 40);

			this.alarmes = new SuiviAlarmes();
			this.cumul = 0;
		}
		static variables(l) {
			l.ajouter("tangage", "PLANE PITCH DEGREES", "degrees", 1, -1);     /* le simulateur compte + vers le bas */
			l.ajouter("roulis", "PLANE BANK DEGREES", "degrees", 1, -1);       /* le simulateur compte + a gauche */
			l.ajouter("altitude", "INDICATED ALTITUDE:1", "feet", 1);
			l.ajouter("cap", "PLANE HEADING DEGREES MAGNETIC", "degrees", 1);
			variablesCommunes(l);
			l.ajouter("bille", "TURN COORDINATOR BALL", "number", 2);
			l.ajouter("g", "G FORCE", "gforce", 5);
			l.ajouter("tas", "AIRSPEED TRUE", "knots", 10);
			l.ajouter("route", "GPS GROUND MAGNETIC TRACK", "degrees", 5);
			l.ajouter("declinaison", "MAGVAR", "degrees", 10);
			l.ajouter("vent", "AMBIENT WIND VELOCITY", "knots", 10);
			l.ajouter("ventDe", "AMBIENT WIND DIRECTION", "degrees", 10);
			l.ajouter("air", "AMBIENT TEMPERATURE", "celsius", 10);
			l.ajouter("decrochage", "STALL WARNING", "bool", 5);
		}
		maj(I, dt) {
			const V = I.V, S = I.situation, M = I.moteur, n = I.image;
			/* a chaque image : ce que l'oeil suit */
			this.horizon.rapide(V);
			this.vitesse.rapide(V, dt);
			this.altitude.rapide(V);
			this.rose.rapide(V);
			this.cumul += I.dtSim;
			/* le reste est partage entre dix images */
			switch (n % 10) {
				case 0: case 5:
					S.maj(V);
					M.maj(V, this.cumul);
					this.alarmes.maj(V, S, M, this.cumul);
					this.cumul = 0;
					break;
				case 1: case 6: {
					const a = this.alarmes.actives;
					let grand = null;
					for (let i = 0; i < a.length && !grand; i++) { grand = a[i].a.bandeau || null; }
					this.horizon.alarme(grand);
					this.vueAlarmes.maj(a, I.horloge);
					break;
				}
				case 2: case 7:
					this.bandeauMoteur.maj(V, M);
					this.volets.maj(V);
					break;
				case 3:
					this.bandeauMoteur.lent(V, S, M);
					this.vitesse.placerRepere("r", S.vr, S.sol);
					this.vitesse.placerRepere("y", VITESSES.vy, true);
					this.vitesse.placerRepere("a", S.approche, !S.sol);
					break;
				case 4:
					this.navigation.maj(V, S);
					this.freins.maj(V);
					break;
				case 8: {
					this.trims.maj(V, S);
					this.courant.maj(V, S);
					const p = etatPortes(V);
					this.portes.mettre(p.texte, p.couleur);
					break;
				}
				default:
					this.calage.maj(V);
					this.freins.maj(V);
			}
			if (n % 2 === 0) {
				this.horizon.lent(V, V.voletsAngle > 1);
				this.vitesse.lent(V, S, V.g);
				this.rose.lent(V);
			} else {
				this.vario.maj(V);
				this.bandeauMoteur.rapide(V, M);
				if (n % 5 === 0) { this.train.maj(V, S); }
			}
		}
		evenement(nom) {
			if (nom === "BARO_PLUS") { this.calage.regler("KOHLSMAN_INC"); }
			else if (nom === "BARO_MOINS") { this.calage.regler("KOHLSMAN_DEC"); }
			else if (nom === "BARO_STD") { this.calage.standard(); }
		}
	}

	/* ============================== 9. Page mfd ============================== */

	class Reservoir {
		constructor(parent, x, y, l, h, nom) {
			etiquette(parent, "t18 leg c", x, y, l, 26, nom);
			const c = boite(parent, "cuve", x, y + 28, l, h);
			this.h = h - 4;
			this.niveau = boite(c, "plein", 0, 0, l - 4, this.h);
			this.niveau.style.transformOrigin = "0 100%";
			this.c = new Etat(this.niveau);
			for (let i = 1; i < 4; i++) { boite(c, "f-noir", 0, Math.round(this.h * i / 4), l - 4, 2); }
			this.t = new Texte(parent, "t30 gras c", x - 10, y + h + 32, l + 20, 38);
			this.k = -1;
		}
		maj(q) {
			const k = Math.round(borner(q / RESERVOIR, 0, 1) * 500) / 500, c = q <= 9 ? "ambre" : "blanc";
			if (k !== this.k) { this.k = k; this.niveau.style.transform = "scale(1," + k + ")"; }
			this.c.mettre(c);
			this.t.mettre(fixe(q, 1), c);
		}
	}

	class BlocListes {
		constructor(parent, x, y, l, h, page) {
			const b = boite(parent, "bloc", x, y, l, h);
			this.page = page;
			this.auto = true;
			this.n = 0;
			this.coches = LISTES.map(a => a.points.map(() => ({ vu: false, main: false })));
			const fleche = (xx, d, action) => {
				const e = boite(b, "bouton", xx, 7, 56, 50), s = dessin(e, 52, 46);
				forme(s, "path", "chevron", { d: d });
				e.addEventListener("click", action);
			};
			fleche(7, "M32 10L18 23L32 36", () => this.changer(-1));
			fleche(l - 65, "M20 10L34 23L20 36", () => this.changer(1));
			this.titre = new Texte(b, "t26 gras c", 66, 6, l - 134, 34);
			this.rang = new Texte(b, "t18 leg c", 66, 36, l - 134, 24);
			boite(b, "filet", 0, 63, l, 1);
			this.nb = 13;
			this.pas = Math.min(60, Math.floor((h - 66 - 66) / this.nb));
			this.lignes = [];
			for (let i = 0; i < this.nb; i++) {
				const e = boite(b, "point", 4, 66 + i * this.pas, l - 10, this.pas - 2), yc = Math.floor((this.pas - 2) / 2);
				const s = dessin(e, 34, 34);
				s.style.left = "6px";
				s.style.top = yc - 17 + "px";
				forme(s, "rect", "case", { x: 3, y: 3, width: 28, height: 28, rx: 3 });
				forme(s, "circle", "rond", { cx: 17, cy: 17, r: 13 });
				forme(s, "path", "coche", { d: "M8 17L15 25L28 8" });
				const o = {
					e: e, c: new Etat(e), y: 66 + i * this.pas, v: true,
					t: new Texte(e, "t22 g", 48, 0, l - 70, this.pas - 2),
					a: new Texte(e, "t20 gras d", 48, 0, l - 70, this.pas - 2)
				};
				e.addEventListener("click", () => this.cocher(i));
				this.lignes.push(o);
			}
			this.note = boite(b, "txt t20 note", 16, 0, l - 36, 130);
			boite(b, "filet", 0, h - 64, l, 1);
			const a = etiquette(b, "t22 gras c bouton", 8, h - 57, 104, 48, "AUTO");
			a.style.lineHeight = "44px";
			a.addEventListener("click", () => { this.auto = !this.auto; this.peindre(); });
			this.boutonAuto = new Etat(a);
			this.bilan = new Texte(b, "t24 gras d", 124, h - 57, l - 142, 48);
			this.courante = -1;
			this.peindre();
		}
		changer(d) { this.auto = false; this.n = reste(this.n + d, LISTES.length); this.peindre(); }
		cocher(i) {
			const p = LISTES[this.n].points[i];
			if (!p) { return; }
			if (p.evt) { if (p.bascule || !this.lignes[i].fait) { envoyer(p.evt); } return; }
			const c = this.coches[this.n][i];
			c.main = !c.main;
			this.peindre();
		}
		/* coche le premier point qui attend le pilote */
		cocherSuivant() {
			const l = LISTES[this.n].points;
			for (let i = 0; i < l.length; i++) { if (!l[i].ok && !this.coches[this.n][i].main) { this.cocher(i); return; } }
		}
		effacer() { this.coches.forEach(l => l.forEach(c => { c.vu = false; c.main = false; })); }
		phase(n) { if (this.auto && n !== this.n) { this.n = n; this.peindre(); } }
		/* change de liste : seuls les textes changent, aucun element n'est cree */
		peindre() {
			const l = LISTES[this.n];
			this.boutonAuto.mettre(this.auto ? "actif" : "repos");
			this.titre.mettre(l.nom);
			this.rang.mettre("LISTE " + (this.n + 1) + " / " + LISTES.length);
			for (let i = 0; i < this.nb; i++) {
				const p = l.points[i], o = this.lignes[i];
				if (!!p !== o.v) { o.v = !!p; o.e.style.visibility = p ? "inherit" : "hidden"; }
				if (p) { o.t.mettre(p.t); }
			}
			this.note.style.visibility = l.note ? "inherit" : "hidden";
			if (l.note) { this.note.textContent = l.note; this.note.style.top = 66 + l.points.length * this.pas + 12 + "px"; }
			this.maj();
		}
		maj() {
			const I = this.page.I, l = LISTES[this.n], c = this.coches[this.n];
			if (!I) { return; }
			/* le point mis en avant est le premier que l'avion attend encore ; ceux que seul le pilote
			   peut dire ne passent devant que lorsqu'il ne reste qu'eux */
			let faits = 0, suiteAuto = -1, suiteMain = -1;
			for (let i = 0; i < l.points.length; i++) {
				const p = l.points[i], o = this.lignes[i];
				o.a.mettre(typeof p.v === "function" ? p.v(I.V, I.situation, this.page.phase) : p.v);
				let fait = c[i].main;
				if (p.ok) {
					const oui = !!p.ok(I.V, I.situation, this.page.phase, I.moteur);
					if (oui && p.retenu) { c[i].vu = true; }
					fait = fait || oui || c[i].vu;
				}
				o.fait = fait;
				if (fait) { faits++; } else if (p.ok) { if (suiteAuto < 0) { suiteAuto = i; } } else if (suiteMain < 0) { suiteMain = i; }
			}
			const suite = suiteAuto >= 0 ? suiteAuto : suiteMain;
			for (let i = 0; i < l.points.length; i++) {
				const o = this.lignes[i];
				o.c.mettre((l.points[i].ok ? "auto" : "main") + (o.fait ? "-fait" : i === suite ? "-suite" : "-attente"));
			}
			this.bilan.mettre(faits === l.points.length ? "TERMIN\u00c9E" : faits + " / " + l.points.length, faits === l.points.length ? "vert" : "blanc");
		}
	}

	class PageMfd {
		constructor(racine, L, H) {
			const J = 6, lm = 476, ll = 430 + Math.round(Math.max(0, L - 1280) * 0.4), ls = L - lm - ll - 2 * J;
			this.phase = new SuiviPhase();
			this.I = null;

			/* ---- moteur ---- */
			const m = boite(racine, "bloc", 0, 0, lm, H), ha = 206, d = lm / 2;
			const rond = (x, y, jauge, titre, reperes, decimales, autre) => new JaugeArc(m, x, y, d, ha, {
				jauge: jauge, autre: autre, limite: jauge === JAUGES.couple, r: 82, cy: 120, epaisseur: 13, index: 18, police: decimales ? "t36" : "t40", bas: 40, titre: titre, reperes: reperes, decimales: decimales
			});
			this.couple = rond(0, 0, JAUGES.couple, "COUPLE %", [[0, 50, 100]]);
			this.itt = rond(d, 0, JAUGES.itt, "ITT \u00b0C", [[400, 600, 850], [400, 600, 850]], 0, JAUGES.ittDemarrage);
			this.ng = rond(0, ha, JAUGES.ng, "Ng %", [[0, 50, 90]], 1);
			this.np = rond(d, ha, JAUGES.helice, "H\u00c9LICE tr/min", [[0, 500, 1000, 1500]]);
			const hb = 84, yb = 2 * ha + 6;
			this.huileP = new JaugeBarre(m, 0, yb, d, hb, { jauge: JAUGES.huileP, titre: "Huile psi" });
			this.huileT = new JaugeBarre(m, d, yb, d, hb, { jauge: JAUGES.huileT, titre: "Huile \u00b0C" });
			this.debit = new JaugeBarre(m, 0, yb + hb, d, hb, { jauge: JAUGES.debit, titre: "D\u00e9bit gal/h", decimales: 1 });
			this.manette = new JaugeBarre(m, d, yb + hb, d, hb, { jauge: { min: 0, max: 100, zones: [[0, 100, "gris"]] }, titre: "Manette %" });
			const ye = yb + 2 * hb, he = H - ye;
			const etat = boite(m, "jauge trait", 0, ye, lm - 2, he - 2), pas = Math.floor((he - 60) / 4);
			this.marche = new Texte(etat, "t30 gras c", 10, 8, lm - 22, 44);
			const paire = (i, nom) => {
				const x = i % 2 === 0 ? 14 : d + 8, y = 56 + (i >> 1) * pas;
				etiquette(etat, "t20 leg g", x, y, 130, pas, nom);
				return new Texte(etat, "t20 gras d", x + 100, y, d - 124, pas);
			};
			this.demarreur = paire(0, "D\u00e9marreur");
			this.allumage = paire(1, "Allumage");
			this.pompe = paire(2, "Pompe aux.");
			this.robinet = paire(3, "Robinet");
			this.separateur = paire(4, "S\u00e9parateur");
			this.debitLb = paire(5, "D\u00e9bit");
			this.phaseTexte = paire(6, "Phase");
			this.masse = paire(7, "Masse");

			/* ---- carburant ---- */
			const x = lm + J, hc = 398, c = boite(racine, "bloc", x, 0, ls, hc);
			etiquette(c, "t18 leg g", 12, 6, 140, 28, "CARBURANT");
			this.selecteur = new Texte(c, "t18 gras d", 140, 6, ls - 154, 28);
			this.reservoirs = [new Reservoir(c, 22, 38, 92, 150, "GAUCHE"), new Reservoir(c, ls - 116, 38, 92, 150, "DROIT")];
			const xm = 118, lt = ls - 238;
			etiquette(c, "t18 leg c", xm, 62, lt, 26, "TOTAL");
			this.total = new Texte(c, "t44 gras c", xm - 4, 86, lt + 8, 54);
			etiquette(c, "t18 leg c", xm, 138, lt, 24, "US gal");
			this.litres = new Texte(c, "t20 c", xm - 4, 164, lt + 8, 28);
			boite(c, "filet", 10, 266, ls - 20, 1);
			const ligneC = (i, nom) => {
				etiquette(c, "t20 leg g", 14, 272 + i * 40, 150, 40, nom);
				return new Texte(c, "t28 gras d", 140, 272 + i * 40, ls - 156, 40);
			};
			this.ecartTexte = ligneC(0, "\u00c9cart G / D");
			this.autonomieTexte = ligneC(1, "Autonomie");
			this.distance = ligneC(2, "Distance");

			/* ---- systemes ---- */
			const s = boite(racine, "bloc", x, hc + J, ls, H - hc - J), hs = H - hc - J - 34, n = 10, ps = Math.floor(hs / n);
			etiquette(s, "t18 leg g", 12, 6, 160, 26, "SYST\u00c8MES");
			const ligneS = (i, nom, l1) => {
				etiquette(s, "t20 leg g", 14, 32 + i * ps, l1 || 180, ps, nom);
				return new Texte(s, "t22 gras d", 120, 32 + i * ps, ls - 136, ps);
			};
			this.batterie = ligneS(0, "Batterie");
			this.gene = ligneS(1, "G\u00e9n\u00e9ratrice");
			this.barre = ligneS(2, "Barre");
			this.parc = ligneS(3, "Groupe de parc");
			this.portes = ligneS(4, "Portes");
			this.volets = ligneS(5, "Volets");
			this.train = ligneS(6, "Train");
			this.pitot = ligneS(7, "Pitot chauff\u00e9");
			this.air = ligneS(8, "Air ext\u00e9rieur");
			const yf = 32 + 9 * ps;
			this.feux = [["NAV", "feuxNav"], ["\u00c9CLATS", "eclats"], ["ATT.", "phares"], ["ROUL.", "phareRoulage"]].map((f, i) => {
				const lf = (ls - 24) / 4;
				const e = etiquette(s, "t18 gras c feu", 10 + i * lf, yf + 2, lf - 5, ps - 6, f[0]);
				return { cle: f[1], e: new Etat(e) };
			});

			this.listes = new BlocListes(racine, L - ll, 0, ll, H, this);
			this.cumul = 0;
		}
		static variables(l) {
			variablesCommunes(l);
			l.ajouter("tangage", "PLANE PITCH DEGREES", "degrees", 10, -1);
			l.ajouter("qnh", "SEA LEVEL PRESSURE", "millibars", 10);
			l.ajouter("air", "AMBIENT TEMPERATURE", "celsius", 10);
			l.ajouter("selecteur", "FUELSYSTEM JUNCTION SETTING:1", "number", 10);
			l.ajouter("separateur", "ENG ANTI ICE:1", "bool", 10);
			l.ajouter("pitot", "PITOT HEAT", "bool", 10);
			l.ajouter("feuxNav", "LIGHT NAV", "bool", 10);
			l.ajouter("eclats", "LIGHT STROBE", "bool", 10);
			l.ajouter("phares", "LIGHT LANDING", "bool", 10);
			l.ajouter("phareRoulage", "LIGHT TAXI", "bool", 10);
			l.ajouter("roueAv", "GEAR CENTER STEER ANGLE PCT", "percent over 100", 5);
		}
		demarrer(I) { this.I = I; this.listes.effacer(); this.listes.peindre(); }
		maj(I, dt) {
			const V = I.V, S = I.situation, M = I.moteur, n = I.image, oui = (t, v, a, b, ca, cb) => t.mettre(v ? a : b, v ? ca : cb);
			this.cumul += I.dtSim;
			if (n % 2 === 0) {
				this.couple.limiter(V.dispo);
				this.couple.maj(V.couple, M.couple);
				this.ng.maj(V.ng, M.ng);
			} else {
				this.itt.maj(V.itt, M.itt, M.demarrage && V.ng > 1 ? 1 : 0);
				this.np.maj(Math.round(V.np / 5) * 5, M.np);
			}
			switch (n % 10) {
				case 0: case 5:
					S.maj(V);
					M.maj(V, this.cumul);
					this.phase.maj(V, S, M, this.cumul);
					this.cumul = 0;
					this.listes.phase(this.phase.n);
					break;
				case 1:
					this.huileP.maj(V.huileP, M.huileP);
					this.huileT.maj(V.huileT, M.huileT);
					this.debit.maj(V.debit, "blanc");
					this.manette.maj(V.manette, "blanc");
					break;
				case 2: case 7:
					this.listes.maj();
					break;
				case 3:
					const sec = V.demarreur > 0.5 && !M.tourne ? Math.round(V.fadec) : 0;
					this.marche.mettre(M.tourne ? "MOTEUR EN MARCHE" : sec === 5 ? "D\u00c9PART INTERROMPU" : sec === 7 ? "VENTILATION" : V.demarreur > 0.5 || (V.combustion > 0.5 && S.sol) ? "D\u00c9MARRAGE" : "MOTEUR ARR\u00caT\u00c9", M.tourne ? "vert" : sec === 5 || sec === 7 ? "ambre" : V.demarreur > 0.5 || (V.combustion > 0.5 && S.sol) ? "cyan" : S.sol ? "blanc" : "rouge");
					oui(this.demarreur, V.demarreur > 0.5, "MARCHE", "ARR\u00caT", "cyan", "blanc");
					oui(this.allumage, V.allumage > 0.5, "MARCHE", "ARR\u00caT", "ambre", "blanc");
					oui(this.pompe, V.pompe > 0.5, "MARCHE", "ARR\u00caT", "ambre", "blanc");
					oui(this.robinet, V.robinet > 0.5, "OUVERT", "FERM\u00c9", "vert", M.tourne ? "rouge" : "blanc");
					oui(this.separateur, V.separateur > 0.5, "MARCHE", "ARR\u00caT", "vert", "blanc");
					this.debitLb.mettre(milliers(V.debit * 6.7) + " lb/h", "blanc");
					this.phaseTexte.mettre(["PARKING", "D\u00c9MARR.", "ROULAGE", "D\u00c9COLL.", "EN VOL", "APPROCHE", "ATTERR.", "ARRIV\u00c9E"][this.phase.n], "blanc");
					this.masse.mettre(milliers(Math.round(V.masse / 10) * 10) + " lb", V.masse > 7615 ? "ambre" : "blanc");
					break;
				case 4: {
					this.reservoirs[0].maj(V.gauche);
					this.reservoirs[1].maj(V.droite);
					this.total.mettre(String(Math.round(S.utilisable)));
					this.litres.mettre(milliers(S.utilisable * LITRES) + " l");
					const q = Math.round(V.selecteur);
					this.selecteur.mettre(Math.round(V.poignee) === 2 ? "COUP\u00c9" : q === 2 ? "SUR GAUCHE" : q === 3 ? "SUR DROIT" : "SUR LES DEUX", Math.round(V.poignee) === 2 ? "rouge" : "blanc");
					this.ecartTexte.mettre(fixe(S.ecartCarburant, 1) + " gal", S.ecartCarburant > 15 ? "ambre" : "blanc");
					const a = autonomie(V, S);
					this.autonomieTexte.mettre(dureeTexte(a), a >= 0 && a < 0.75 ? "ambre" : "blanc");
					this.distance.mettre(a >= 0 && V.vsol > 50 ? milliers(Math.round(a * V.vsol / 5) * 5) + " NM" : "- -", "blanc");
					break;
				}
				case 6: {
					this.batterie.mettre(fixe(S.battV, 1) + " V   " + (Math.round(V.battA) || 0) + " A", V.battOk < 0.5 ? "ambre" : "blanc");
					const ok = V.geneOk > 0.5 && V.geneInter > 0.5 && V.geneV >= 27;
					this.gene.mettre(fixe(V.geneV, 1) + " V   " + (Math.round(V.geneA) || 0) + " A", ok ? "vert" : "ambre");
					this.barre.mettre(fixe(V.busV, 1) + " V", V.busV < 26 ? "ambre" : "blanc");
					this.parc.mettre(V.parcOk > 0.5 ? "BRANCH\u00c9" : "NON", V.parcOk > 0.5 ? "cyan" : "blanc");
					const p = etatPortes(V);
					this.portes.mettre(p.texte, p.couleur);
					break;
				}
				case 8: {
					const i = borner(Math.round(V.voletsIndex), 0, 2);
					this.volets.mettre(NOMS_VOLETS[i] + "   " + Math.round(V.voletsAngle) + "\u00b0", "blanc");
					if (S.trainSorti) { this.train.mettre("SORTI", "vert"); } else { this.train.mettre(S.trainRentre ? "RENTR\u00c9" : "TRANSIT", S.trainRentre ? "blanc" : "ambre"); }
					oui(this.pitot, V.pitot > 0.5, "MARCHE", "ARR\u00caT", "vert", "blanc");
					this.air.mettre((Math.round(V.air) || 0) + " \u00b0C", "blanc");
					for (let k = 0; k < this.feux.length; k++) { this.feux[k].e.mettre(V[this.feux[k].cle] > 0.5 ? "vert" : "gris"); }
					break;
				}
			}
		}
		evenement(nom) {
			if (nom === "LISTE_SUIVANTE") { this.listes.changer(1); }
			else if (nom === "LISTE_PRECEDENTE") { this.listes.changer(-1); }
			else if (nom === "LISTE_COCHER") { this.listes.cocherSuivant(); }
			else if (nom === "LISTE_AUTO") { this.listes.auto = true; this.listes.phase(this.phase.n); this.listes.peindre(); }
		}
	}

	/* ============================== 10. Instrument ============================== */

	class Tbm960Ecran extends BaseInstrument {
		constructor() {
			super();
			this.page = null;
			this.image = 0;
			this.horloge = 0;
			this.allume = null;
			this.taille = "";
			this.defauts = {};
		}
		get templateID() { return "TBM960_ECRAN"; }
		get isInteractive() { return true; }

		connectedCallback() {
			super.connectedCallback();
			this.taille = ""; this.allume = null; this.dernier = undefined; this.tout = 0;
			const adresse = String(this.getAttribute("url") || this.getAttribute("Url") || window.location.search || "");
			const lire = nom => { const r = new RegExp("[?&]" + nom + "=([^&]*)", "i").exec(adresse); return r ? r[1].toLowerCase() : ""; };
			let page = lire("page");
			if (page !== "pfd" && page !== "mfd") {
				/* sans parametre page : le rang de l'ecran decide */
				page = lire("index") === "2" ? "mfd" : "pfd";
			}
			this.nomPage = page;
			this.alimentation = lire("alim") || REGLAGES.alimentation;
			this.racine = this.querySelector("#Ecran");
			this.courant = this.querySelector("#Electricity");
			this.racine.style.display = "none";     /* noir jusqu'a la premiere reponse du circuit */
			this.lecteur = new Lecteur();
			this.V = this.lecteur.v;
			(page === "mfd" ? PageMfd : PagePfd).variables(this.lecteur);
			this.situation = new Situation();
			this.moteur = new SuiviMoteur();
			this.temperature = new TemperatureTurbine();
			this.V.itt = 0;
			this.construire();
		}

		/* dessine la page a la taille de l'ecran : jamais moins de 1280 x 800 unites, le reste est donne au centre */
		construire() {
			const cadre = this.getBoundingClientRect();
			let l = cadre.width, h = cadre.height;
			if (l < 50 || h < 50) { l = window.innerWidth || 1280; h = window.innerHeight || 800; }
			const taille = Math.round(l) + "x" + Math.round(h);
			if (taille === this.taille) { return; }
			this.taille = taille;
			const k = Math.min(l / 1280, h / 800), L = Math.round(l / k), H = Math.round(h / k), r = this.racine;
			while (r.firstChild) { r.removeChild(r.firstChild); }
			r.style.width = L + "px";
			r.style.height = H + "px";
			r.style.transform = Math.abs(k - 1) < 0.001 ? "none" : "scale(" + k + ")";
			this.page = this.nomPage === "mfd" ? new PageMfd(r, L, H) : new PagePfd(r, L, H);
			if (this.page.demarrer) { this.page.demarrer(this); }
		}

		Init() { super.Init(); }

		/* Regle de courant : alim=non, toujours allume ; sinon la balise Electric de panel.xml s'il y en a une, que le
		   socle du jeu traduit dans l'attribut state ; sinon le circuit d'avionique de systems.cfg. Sans panel.xml on
		   n'ecoute pas l'attribut state : la regle par defaut du socle n'est pas documentee et pourrait laisser l'ecran noir. */
		sousTension() {
			if (this.alimentation === "non") { return true; }
			const x = this.instrumentXmlConfig;
			if (this.courant && (this.electricalLogic || x && x.getElementsByTagName("Electric").length > 0)) { return this.courant.getAttribute("state") !== "off"; }
			if (this.alimentation === "bus") { return Number(SimVar.GetSimVarValue("ELECTRICAL BUS VOLTAGE:1", "volts")) >= REGLAGES.tensionMini; }
			return Number(SimVar.GetSimVarValue("CIRCUIT AVIONICS ON:1", "bool")) > 0.5;
		}

		Update() {
			super.Update();
			try {
				this.actualiser();
			} catch (e) {
				/* une panne ne doit ni figer les autres ecrans ni remplir le journal */
				const m = String(e);
				if (!this.defauts[m]) { this.defauts[m] = true; console.error("TBM960_Ecran : " + m + "\n" + (e.stack || "")); }
			}
		}

		actualiser() {
			if (!this.page) { return; }
			const t = window.performance && performance.now ? performance.now() : Date.now();
			const dt = this.dernier === undefined ? 0 : borner((t - this.dernier) / 1000, 0, 0.5);
			this.dernier = t;
			this.horloge += dt;
			const n = this.image++;
			if (n % 10 === 0 || this.allume === null) {
				const oui = this.sousTension();
				if (oui !== this.allume) {
					this.allume = oui;
					this.racine.style.display = oui ? "block" : "none";
					if (oui) { this.construire(); this.lecteur.lire(true); this.temperature.raz(); this.tSim = 0; this.tout = 10; if (this.page.demarrer) { this.page.demarrer(this); } }
				}
			}
			/* ecran eteint : une seule lecture toutes les dix images */
			if (!this.allume) { return; }
			if (n % 60 === 0) { this.construire(); }
			this.lecteur.lire(false);
			const V = this.V, secours = this.temperature.maj(V, dt);
			if (V.sysT > 0) { V.itt = V.sItt; V.ng = V.sNg; V.huileP = V.sHuileP; V.huileT = V.sHuileT; } else { V.itt = secours; V.dispo = 100; }
			this.dtSim = V.sysT > 0 && this.tSim > 0 ? borner(V.sysT - this.tSim, 0, 10) : dt;
			this.tSim = V.sysT;
			this.page.maj(this, dt);
			this.dtSim = 0;
			/* a l'allumage, dix passes d'un coup : aucun chiffre vide */
			while (this.tout > 0) { this.tout--; this.image++; this.page.maj(this, 0); }
		}

		/* evenements H: envoyes par des boutons du poste, par exemple (>H:TBM960_ECRAN_BARO_PLUS) */
		onInteractionEvent(args) {
			const nom = String(args && args[0] || "");
			if (nom.indexOf("TBM960_ECRAN_") === 0 && this.page) { this.page.evenement(nom.substring(13)); }
		}
	}

	/* acces aux calculs pour la page d'essai */
	Tbm960Ecran.outils = {
		REGLAGES: REGLAGES, VITESSES: VITESSES, TABLE_VR: TABLE_VR, TABLE_APPROCHE: TABLE_APPROCHE, TABLE_DECROCHAGE: TABLE_DECROCHAGE,
		ALARMES: ALARMES, LISTES: LISTES, TemperatureTurbine: TemperatureTurbine, interpoler: interpoler, milliers: milliers, capTexte: capTexte, ecart: ecart, dureeTexte: dureeTexte
	};

	registerInstrument("tbm960-ecran", Tbm960Ecran);
})();
