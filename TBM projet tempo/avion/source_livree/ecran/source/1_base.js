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
	const TABLE_VR = [[5136, 75], [5844, 80], [6140, 82], [6289, 83], [6588, 85], [7394, 90]];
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
		ng: { min: 0, max: 110, zones: [[0, 90, "gris"], [90, 104, "vert"], [104, 104.6, "ambre"], [104.6, 110, "rouge"]] },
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

	function arc(parent, cx, cy, r, a0, a1, classe, epaisseur) {
		const p = polaire(cx, cy, r, a0), q = polaire(cx, cy, r, a1);
		return forme(parent, "path", classe, {
			d: "M" + p[0].toFixed(2) + " " + p[1].toFixed(2) + "A" + r + " " + r + " 0 " + (a1 - a0 > 180 ? 1 : 0) + " 1 " + q[0].toFixed(2) + " " + q[1].toFixed(2),
			fill: "none", "stroke-width": epaisseur
		});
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
		l.ajouter("couple", "ENG TORQUE:1", "foot pounds", 3, 1 / 24.42);      // 2 442 livres-pied = 100 % ; TURB ENG MAX TORQUE PERCENT traine de 10 % par seconde (mesure dans le jeu)
		l.ajouter("altP", "PRESSURE ALTITUDE", "feet", 10);        // pour la temperature de turbine, calculee par TemperatureTurbine
		l.ajouter("ng", "TURB ENG N1:1", "percent", 4);
		l.ajouter("np", "PROP RPM:1", "rpm", 4);
		l.ajouter("debit", "ENG FUEL FLOW GPH:1", "gallons per hour", 10);
		l.ajouter("huileP", "GENERAL ENG OIL PRESSURE:1", "psi", 10);
		l.ajouter("huileT", "GENERAL ENG OIL TEMPERATURE:1", "celsius", 10);
		l.ajouter("combustion", "GENERAL ENG COMBUSTION:1", "bool", 10);
		l.ajouter("demarreur", "GENERAL ENG STARTER:1", "bool", 10);
		l.ajouter("allumage", "TURB ENG IS IGNITING:1", "bool", 10);
		l.ajouter("manette", "GENERAL ENG THROTTLE LEVER POSITION:1", "percent", 10);
		l.ajouter("gauche", "FUELSYSTEM TANK QUANTITY:1", "gallons", 10);
		l.ajouter("droite", "FUELSYSTEM TANK QUANTITY:2", "gallons", 10);
		l.ajouter("robinet", "FUELSYSTEM VALVE SWITCH:1", "bool", 10);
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
