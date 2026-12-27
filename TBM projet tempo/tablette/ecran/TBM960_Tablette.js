/*
 * TBM 960 : ecran de la tablette Raystudio (1464 x 984 points), reliee aux systemes de l'avion.
 *
 * Adresse dans panel.cfg :
 *   Rays/TBM960/Tablette/TBM960_Tablette.html
 * Option : ?page=1 a 8 ouvre une page precise ; sans option, la tablette rouvre la derniere page (TAB_PAGE).
 *
 * Variables : systemes/CONTRAT.md. Origine des valeurs : [O] manuel officiel du pilote, [M] mesure, [E] estimation.
 * Ecrit en JavaScript ES2017 au plus (moteur Coherent GT) ; aucun accent brut dans le fichier livre.
 */
(function () {
	"use strict";

	/* ============================== 1. Reglages ============================== */

	/* prefixe des variables de l'avion, ecrit ici seulement ; lu et ecrit depuis une page dans le jeu le 24/12/2026 */
	const PRE = "L:1:TBM960_";
	/* meme portee, sans le nom de l'avion : sert a la seule variable du bouchon d'huile */
	const PORTEE = PRE.slice(0, PRE.length - 7);

	const LARGEUR = 1464, HAUTEUR = 984;

	const REGLAGES = {
		cadence: 100,             /* ms entre deux mises a jour : 10 images par seconde au plus */
		messageDuree: 6000,       /* ms d'affichage d'un message */
		reponseDuree: 5000,       /* ms d'attente de la reponse des systemes a un travail d'entretien */
		luminosite: 70            /* valeur prise si TAB_LUM n'a jamais ete ecrite */
	};

	/* plages des jauges [O] : debut, fin, couleur ("gris" : sans marque) */
	const JAUGES = {
		couple: { min: 0, max: 120, zones: [[0, 103, "vert"], [103, 118, "ambre"], [118, 120, "rouge"]] },
		itt: { min: 200, max: 1000, zones: [[200, 400, "gris"], [400, 850, "vert"], [850, 900, "ambre"], [900, 1000, "rouge"]] },
		ng: { min: 0, max: 110, zones: [[0, 90, "gris"], [90, 104, "vert"], [104, 104.3, "ambre"], [104.3, 110, "rouge"]] },
		helice: { min: 0, max: 2200, zones: [[0, 1905, "gris"], [1905, 1955, "vert"], [1955, 2030, "gris"], [2030, 2100, "ambre"], [2100, 2200, "rouge"]] },
		huileP: { min: 0, max: 180, zones: [[0, 40, "rouge"], [40, 100, "ambre"], [100, 135, "vert"], [135, 175, "ambre"], [175, 180, "rouge"]] },
		huileT: { min: -40, max: 160, zones: [[-40, 15, "ambre"], [15, 104, "vert"], [104, 110, "ambre"], [110, 160, "rouge"]] },
		debit: { min: 0, max: 100, zones: [[0, 100, "gris"]] }
	};

	const NOMS_VOLETS = ["UP", "TO", "LDG"];
	const RESERVOIR = 146;            /* contenance utilisable d'un reservoir, gallons US [O] */
	const ECART_MAX = 15;             /* ecart maximal entre les reservoirs, gallons [O] */
	const LITRES = 3.785412, KILO = 0.45359237, METRE = 0.3048;

	/* reperes du demarrage, en secondes : demarreur, allumage, sortie du drapeau, ralenti [M, bande du demarrage et mesures dans le jeu] */
	const REPERES_DEMARRAGE = [0, 7, 24, 41];

	/* seuils de couleur de l'usure, en % [E] */
	const USURE_PREVOIR = 60, USURE_FAIRE = 85;

	/* ============================== 2. Outils ============================== */

	const SVG = "http://www.w3.org/2000/svg";

	function borner(x, a, b) { return x < a ? a : x > b ? b : x; }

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

	/* 12340 donne "12 340" */
	function milliers(x) {
		const n = Math.abs(Math.round(x)), m = Math.floor(n / 1000), r = n - m * 1000;
		const s = m > 0 ? m + " " + (r < 10 ? "00" : r < 100 ? "0" : "") + r : String(r);
		return x < 0 && n > 0 ? "-" + s : s;
	}

	/* nombre a virgule, sans "-0,0" */
	function dec(x, n) {
		const s = x.toFixed(n);
		return (Number(s) === 0 ? (0).toFixed(n) : s).replace(".", ",");
	}

	function deux(n) { return (n < 10 ? "0" : "") + n; }

	/* secondes en "1:05" */
	function chrono(s) {
		const n = Math.max(0, Math.ceil(s));
		return Math.floor(n / 60) + ":" + deux(n % 60);
	}

	/* heures en "3 h 05" */
	function heures(h) {
		if (h < 0) { return "- -"; }
		const m = Math.floor(Math.min(h, 99) * 60);
		return Math.floor(m / 60) + " h " + deux(m % 60);
	}

	/* 1284.72 donne "1 284,7 h" */
	function compteur(h) { const d = Math.floor(h * 10 + 1e-6); return milliers(Math.floor(d / 10)) + "," + d % 10 + " h"; }

	/* ---- unites : somme de 1 (kg), 2 (litres), 4 (metres) ; 0 = unites du manuel et des autres ecrans ---- */
	const U = { code: 0 };
	const kg = () => (U.code & 1) > 0, litres = () => (U.code & 2) > 0, metres = () => (U.code & 4) > 0;
	const uniteMasse = () => kg() ? "kg" : "lb", uniteVolume = () => litres() ? "L" : "gal", uniteLongueur = () => metres() ? "m" : "ft";
	const nMasse = lb => kg() ? lb * KILO : lb, nVolume = g => litres() ? g * LITRES : g, nLongueur = p => metres() ? p * METRE : p;
	function masse(lb) { return milliers(nMasse(lb)) + " " + uniteMasse(); }
	function volume(g) { return milliers(nVolume(g)) + " " + uniteVolume(); }
	/* distance arrondie vers le haut : 10 pieds ou 5 metres */
	function distance(p) { const x = nLongueur(p), a = metres() ? 5 : 10; return milliers(Math.ceil(x / a - 1e-6) * a) + " " + uniteLongueur(); }

	/* huile manquante, en quarts americains ou en litres */
	function huile(q) { return litres() ? dec(q * 0.946353, 1) + " L" : dec(q, 1) + " qt"; }

	/* ---- construction de la page : tout est cree une seule fois ---- */

	/* un appui complet declenche l'action une seule fois, que le jeu envoie "click" ou seulement "mousedown" puis "mouseup" */
	function toucher(e, action) {
		let arme = false, fait = -1e9;
		const lache = () => { arme = false; e.removeAttribute("appui"); };
		const agir = () => { const t = Date.now(); lache(); if (Math.abs(t - fait) > 250) { fait = t; action(); } };
		e.addEventListener("mousedown", () => { arme = true; e.setAttribute("appui", "oui"); });
		e.addEventListener("mouseup", () => { if (arme) { agir(); } });
		e.addEventListener("mouseleave", lache);
		e.addEventListener("click", agir);
	}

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

	/* cadre avec son titre */
	function carte(parent, x, y, l, h, titre) {
		const e = boite(parent, "carte", x, y, l, h);
		if (titre) { etiquette(e, "t26 leg g", 20, 10, l - 40, 36, titre); }
		return e;
	}

	function dessin(parent, x, y, l, h) {
		const s = document.createElementNS(SVG, "svg");
		s.setAttribute("width", l);
		s.setAttribute("height", h);
		s.setAttribute("viewBox", "0 0 " + l + " " + h);
		s.style.left = x + "px";
		s.style.top = y + "px";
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

	/* contour en centimetres mis a l'echelle du dessin ; miroir = -1 retourne la gauche et la droite */
	function contour(d, k, dx, dy, miroir) {
		let pair = 0;
		return d.replace(/-?\d+(\.\d+)?/g, m => { pair++; return (pair % 2 === 1 ? dx + k * Number(m) * (miroir || 1) : dy + k * Number(m)).toFixed(1); });
	}

	/* attribut ecrit seulement s'il change */
	class Attribut {
		constructor(e, nom) { this.e = e; this.nom = nom; this.v = null; }
		mettre(v) { if (v !== this.v) { this.v = v; this.e.setAttribute(this.nom, v); } }
	}
	class Etat extends Attribut { constructor(e) { super(e, "etat"); } }

	/* montre ou cache un element, seulement si cela change */
	class Vu {
		constructor(e, vu) { this.e = e; this.v = null; this.mettre(vu !== false); }
		mettre(oui) { oui = !!oui; if (oui !== this.v) { this.v = oui; this.e.style.visibility = oui ? "inherit" : "hidden"; } }
	}

	/* texte variable : n'ecrit dans la page que si le texte ou la couleur change */
	class Texte {
		constructor(parent, classe, x, y, l, h, texte) {
			this.e = boite(parent, "txt " + classe, x, y, l, h);
			this.e.style.lineHeight = h + "px";
			this.noeud = document.createTextNode("");
			this.e.appendChild(this.noeud);
			this.v = "";
			this.c = "";
			if (texte) { this.mettre(texte); }
		}
		mettre(v, couleur) {
			if (v !== this.v) { this.v = v; this.noeud.nodeValue = v; }
			if (couleur !== undefined && couleur !== this.c) { this.c = couleur; this.e.setAttribute("etat", couleur); }
		}
	}

	/* bouton : toujours actif au doigt, meme gris, pour pouvoir expliquer un refus */
	class Bouton {
		constructor(parent, x, y, l, h, nom, texte, action, classe) {
			const e = this.e = boite(parent, "btn " + (classe || ""), x, y, l, h);
			e.setAttribute("nom", nom);
			this.etat = new Etat(e);
			if (texte === "+" || texte === "-") {      /* signes traces : plus lisibles que ceux de la police */
				boite(e, "signe", l / 2 - 17, h / 2 - 5, 30, 6);
				if (texte === "+") { boite(e, "signe", l / 2 - 5, h / 2 - 17, 6, 30); }
			} else { this.t = new Texte(e, "c gras " + (h >= 60 ? "t28" : "t26"), 0, 0, l - 4, h - 4, texte); }
			toucher(e, action);
		}
		mettre(texte, etat) { this.t.mettre(texte); if (etat !== undefined) { this.etat.mettre(etat); } }
	}

	/* barre horizontale avec ses plages de couleur et un curseur */
	class Reglette {
		constructor(parent, x, y, l, plages) {
			this.p = plages;
			this.l = l;
			const s = dessin(parent, x, y, l, 34), px = v => l * (v - plages.min) / (plages.max - plages.min);
			forme(s, "rect", "rail", { x: 0, y: 16, width: l, height: 12 });
			let fin = 0;      /* une plage tres courte garde 4 points de large ; la suivante commence apres elle */
			plages.zones.forEach(z => {
				const a = Math.max(fin, px(z[0])), b = Math.max(a + 4, px(z[1]));
				fin = b;
				if (z[2] !== "gris") { forme(s, "rect", "f-" + z[2], { x: a.toFixed(1), y: 16, width: (b - a).toFixed(1), height: 12 }); }
			});
			this.c = forme(s, "path", "curseur", { d: "M-10 0L10 0L10 4L2 16L2 32L-2 32L-2 16L-10 4Z" });
			this.px = new Attribut(this.c, "transform");
			this.maj(plages.min);
		}
		maj(v) { this.px.mettre("translate(" + Math.round(this.l * (borner(v, this.p.min, this.p.max) - this.p.min) / (this.p.max - this.p.min)) + " 0)"); }
	}

	/* barre de 0 a 100 */
	class Barre {
		constructor(parent, x, y, l, h) {
			this.fond = boite(parent, "rail", x, y, l, h);
			this.e = boite(this.fond, "plein", 0, 0, l, h);
			this.etat = new Etat(this.e);
			this.v = -1;
			this.maj(0, "blanc");
		}
		maj(v, couleur) {
			v = Math.round(borner(v, 0, 100) * 2) / 2;
			if (v !== this.v) { this.v = v; this.e.style.transform = "scale(" + v / 100 + ",1)"; }
			this.etat.mettre(couleur);
		}
	}

	/* ============================== 3. Lecture et ecriture ============================== */

	/* cle : [nom, unite, periode en images de 100 ms, facteur] */
	const LECTURES = {
		/* tablette */
		visible: [PRE + "TAB_VISIBLE", "number", 5], position: [PRE + "TAB_POS", "number", 5], allumee: [PRE + "TAB_ALLUMEE", "number", 2],
		lum: [PRE + "TAB_LUM", "number", 5], unites: [PRE + "TAB_UNITES", "number", 10], page: [PRE + "TAB_PAGE", "number", 10],
		/* situation */
		sol: ["SIM ON GROUND", "bool", 5], vsol: ["GROUND VELOCITY", "knots", 5], feu: ["GENERAL ENG COMBUSTION:1", "bool", 2], np: ["PROP RPM:1", "rpm", 5],
		zulu: ["E:ZULU TIME", "seconds", 10],
		/* FADEC */
		fadec: [PRE + "FADEC_ETAT", "number", 1], voie: [PRE + "FADEC_VOIE", "number", 10], cause: [PRE + "FADEC_CAUSE", "number", 5],
		demT: [PRE + "DEM_T", "number", 1], demNb: [PRE + "DEM_NB", "number", 5], attente: [PRE + "DEM_ATTENTE", "number", 5], ventil: [PRE + "VENTIL_T", "number", 5],
		horsDrapeau: [PRE + "HORS_DRAPEAU", "number", 1],
		protNg: [PRE + "PROT_NG", "number", 2], protTrq: [PRE + "PROT_TRQ", "number", 2], protNp: [PRE + "PROT_NP", "number", 2], protPas: [PRE + "PROT_PAS", "number", 2],
		itt: [PRE + "ITT_C", "number", 1], ng: [PRE + "NG_PCT", "number", 1], couple: [PRE + "TRQ_PCT", "number", 1], regime: [PRE + "NP_TR", "number", 1],
		huileP: [PRE + "HUILE_PSI", "number", 5], huileT: [PRE + "HUILE_C", "number", 5],
		/* messages */
		casItt: [PRE + "CAS_ITT", "number", 5], casNg: [PRE + "CAS_NG", "number", 5], casProp: [PRE + "CAS_PROP", "number", 5], casHuileP: [PRE + "CAS_HUILE_P", "number", 5],
		casHuileT: [PRE + "CAS_HUILE_T", "number", 5], casExceed: [PRE + "CAS_EXCEED", "number", 5], casProt: [PRE + "CAS_ENGPROT", "number", 5], casAbort: [PRE + "CAS_ABORT", "number", 5],
		casMism: [PRE + "CAS_FEATHER_MISM", "number", 5], casSec: [PRE + "CAS_FEATHER_SEC", "number", 5], casNp: [PRE + "CAS_NP2000", "number", 5], casFadec: [PRE + "CAS_FADEC", "number", 5],
		casChip: [PRE + "CAS_CHIP", "number", 5],
		/* depassements */
		depNb: [PRE + "DEP_NB", "number", 10], depTrqMax: [PRE + "DEP_TRQ_MAX", "number", 10], depTrqS: [PRE + "DEP_TRQ_S", "number", 10], depNgMax: [PRE + "DEP_NG_MAX", "number", 10],
		depNgS: [PRE + "DEP_NG_S", "number", 10], depIttMax: [PRE + "DEP_ITT_MAX", "number", 10], depIttS: [PRE + "DEP_ITT_S", "number", 10], depNpMax: [PRE + "DEP_NP_MAX", "number", 10],
		depNpS: [PRE + "DEP_NP_S", "number", 10], depVmoMax: [PRE + "DEP_VMO_MAX", "number", 10], depVmoS: [PRE + "DEP_VMO_S", "number", 10],
		/* usure et entretien */
		usure: [PRE + "U_ACTIF", "number", 5], vitesse: [PRE + "U_VITESSE", "number", 5], hCell: [PRE + "U_H_CELL", "number", 10], hMot: [PRE + "U_H_MOT", "number", 10],
		departs: [PRE + "U_DEPARTS", "number", 10], atter: [PRE + "U_ATTER", "number", 10], durs: [PRE + "U_DURS", "number", 10], uHuile: [PRE + "U_HUILE", "number", 10],
		uPneuN: [PRE + "U_PNEU_N", "number", 10], uPneuG: [PRE + "U_PNEU_G", "number", 10], uPneuD: [PRE + "U_PNEU_D", "number", 10], uFreinG: [PRE + "U_FREIN_G", "number", 10],
		uFreinD: [PRE + "U_FREIN_D", "number", 10], uBatt: [PRE + "U_BATT", "number", 10], uDemar: [PRE + "U_DEMAR", "number", 10], uBougies: [PRE + "U_BOUGIES", "number", 10],
		uFiltre: [PRE + "U_FILTRE", "number", 10], uHydrau: [PRE + "U_HYDRAU", "number", 10], uCompr: [PRE + "U_COMPR", "number", 10], uChaud: [PRE + "U_CHAUD", "number", 10],
		uHelice: [PRE + "U_HELICE", "number", 10], freinG: [PRE + "FREIN_G_C", "number", 10], freinD: [PRE + "FREIN_D_C", "number", 10],
		ordre: [PRE + "ENTRETIEN_ORDRE", "number", 2], reponse: [PRE + "ENTRETIEN_REPONSE", "number", 2],
		/* vibrations et efforts */
		vib: [PRE + "VIB_NIV", "number", 1], vibHelice: [PRE + "VIB_HELICE", "number", 2], vibPales: [PRE + "VIB_PALES", "number", 2], vibReson: [PRE + "VIB_RESON", "number", 1],
		vibDecro: [PRE + "VIB_DECRO", "number", 2], vibSol: [PRE + "VIB_SOL", "number", 2], vibHz: [PRE + "VIB_HZ", "number", 5],
		effProf: [PRE + "EFFORT_PROF", "number", 1], effGauch: [PRE + "EFFORT_GAUCH", "number", 1], effDir: [PRE + "EFFORT_DIR", "number", 1],
		/* carburant, masse */
		gauche: ["FUELSYSTEM TANK QUANTITY:1", "gallons", 10], droite: ["FUELSYSTEM TANK QUANTITY:2", "gallons", 10], debit: ["ENG FUEL FLOW GPH:1", "gallons per hour", 5],
		masse: ["TOTAL WEIGHT", "pounds", 5],
		s1: ["PAYLOAD STATION WEIGHT:1", "pounds", 5], s2: ["PAYLOAD STATION WEIGHT:2", "pounds", 5], s3: ["PAYLOAD STATION WEIGHT:3", "pounds", 5], s4: ["PAYLOAD STATION WEIGHT:4", "pounds", 5],
		s5: ["PAYLOAD STATION WEIGHT:5", "pounds", 5], s6: ["PAYLOAD STATION WEIGHT:6", "pounds", 5], s7: ["PAYLOAD STATION WEIGHT:7", "pounds", 5], s8: ["PAYLOAD STATION WEIGHT:8", "pounds", 5],
		/* autour de l'avion */
		p0: ["INTERACTIVE POINT OPEN EX1:0", "percent over 100", 2], p1: ["INTERACTIVE POINT OPEN EX1:1", "percent over 100", 2], p2: ["INTERACTIVE POINT OPEN EX1:2", "percent over 100", 2],
		p3: ["INTERACTIVE POINT OPEN EX1:3", "percent over 100", 2], p4: ["INTERACTIVE POINT OPEN EX1:4", "percent over 100", 5],
		b0: ["INTERACTIVE POINT GOAL:0", "percent", 2], b1: ["INTERACTIVE POINT GOAL:1", "percent", 2], b2: ["INTERACTIVE POINT GOAL:2", "percent", 2], b3: ["INTERACTIVE POINT GOAL:3", "percent", 2],
		cales: ["COVER ON:0", "bool", 5], parc: ["EXTERNAL POWER ON:1", "bool", 5], freinParc: ["BRAKE PARKING POSITION", "bool", 5],
		gpuDemande: [PRE + "GPU_DEMANDE", "number", 2], gpuApproche: [PRE + "GPU_APPROCHE", "number", 2], gpuCable: [PRE + "GPU_CABLE", "number", 2], gpuSortie: [PRE + "GPU_SORTIE", "number", 5],
		capotG: [PRE + "CAPOT_GAUCHE_OUVERT", "number", 2], capotD: [PRE + "CAPOT_DROIT_OUVERT", "number", 2], capotGPos: [PRE + "CAPOT_GAUCHE_POSITION", "number", 2], capotDPos: [PRE + "CAPOT_DROIT_POSITION", "number", 2],
		bouchon: [PORTEE + "Anim_Oil_Cap_Position_Progression", "number", 5],
		oxygene: [PRE + "TRAPPE_OXYGENE_OUVERTE", "number", 2], oxygenePos: [PRE + "TRAPPE_OXYGENE_POSITION", "number", 2],
		volets: ["FLAPS HANDLE INDEX", "number", 5], voletsAngle: ["TRAILING EDGE FLAPS LEFT ANGLE", "degrees", 5],
		trainAv: ["GEAR CENTER POSITION", "percent over 100", 5], trainG: ["GEAR LEFT POSITION", "percent over 100", 5], trainD: ["GEAR RIGHT POSITION", "percent over 100", 5],
		/* air */
		altP: ["PRESSURE ALTITUDE", "feet", 5], air: ["AMBIENT TEMPERATURE", "celsius", 10], vent: ["AMBIENT WIND VELOCITY", "knots", 10], ventDe: ["AMBIENT WIND DIRECTION", "degrees", 10],
		capVrai: ["PLANE HEADING DEGREES TRUE", "degrees", 10], separateur: ["ENG ANTI ICE:1", "bool", 10]
	};

	/* lu a toutes les pages : la tablette, la situation, les alarmes, l'enregistrement du demarrage et des vibrations */
	const COMMUN = ["visible", "position", "allumee", "lum", "unites", "sol", "vsol", "feu", "np", "zulu", "fadec", "demT", "attente", "ventil", "horsDrapeau", "itt", "ng", "regime", "vib", "vibReson", "ordre", "reponse",
		"casItt", "casNg", "casProp", "casHuileP", "casHuileT", "casExceed", "casProt", "casAbort", "casMism", "casSec", "casNp", "casFadec", "casChip",
		"p0", "p1", "p2", "p3", "cales", "parc", "gauche", "droite", "uHuile", "capotG", "capotD"];

	class Lecteur {
		constructor() {
			this.v = {};
			this.image = 0;
			this.defauts = {};
			this.garde = {};
			let rang = 0;
			for (const cle in LECTURES) { this.v[cle] = 0; LECTURES[cle].phase = rang++; }
			this.cles = COMMUN;
		}
		/* liste de la page affichee ; lue en entier tout de suite */
		choisir(cles) {
			this.cles = COMMUN.concat(cles.filter(c => COMMUN.indexOf(c) < 0));
			this.lire(true);
		}
		lire(tout) {
			const image = this.image++;
			for (let i = 0; i < this.cles.length; i++) {
				const d = LECTURES[this.cles[i]];
				if (tout || (image + d.phase) % d[2] === 0) { this.lireUne(this.cles[i]); }
			}
		}
		/* valeur que l'on vient d'ecrire : montree tout de suite, et pas relue pendant 400 ms, le temps que le jeu la prenne */
		poser(cle, valeur) { this.v[cle] = valeur; this.garde[cle] = this.image + 4; }
		lireUne(cle) {
			const d = LECTURES[cle];
			if (this.garde[cle] > this.image) { return; }
			let x;
			try {
				x = SimVar.GetSimVarValue(d[0], d[1]);
			} catch (e) {
				if (!this.defauts[cle]) { this.defauts[cle] = true; console.error("TBM960_Tablette, lecture de " + d[0] + " : " + e); }
				return;
			}
			if (x === null || x === undefined) { return; }
			x = Number(x);
			if (isFinite(x)) { this.v[cle] = x; }
		}
	}

	function ecrire(nom, unite, valeur) {
		try {
			const p = SimVar.SetSimVarValue(nom, unite, valeur);
			if (p && p.catch) { p.catch(function () { }); }
		} catch (e) {
			console.error("TBM960_Tablette, " + nom + " : " + e);
		}
	}

	/* ============================== 4. Avion : masse et centrage ============================== */

	/* silhouette vue de dessus, relevee sur notre modele 3D, en centimetres : x vers la droite, y vers l'arriere */
	const SILHOUETTE = {
		aile_g: "M-455 287L-449 287L-441 295L-437 307L-437 329L-431 333L-342 331L-319 330L-312 328L-245 328L-244 326L-157 324L-140 323L-139 321L-75 318L-75 432L-72 436L-72 442L-75 444L-75 486L-77 499L-124 496L-125 494L-139 494L-158 491L-178 491L-180 489L-191 488L-223 487L-224 485L-240 485L-246 483L-279 480L-282 480L-284 483L-286 483L-291 479L-402 469L-424 469L-425 467L-479 462L-484 462L-486 464L-487 477L-487 464L-490 461L-505 460L-507 463L-509 463L-512 460L-512 454L-514 452L-598 445L-606 445L-609 448L-609 452L-622 452L-631 456L-633 458L-633 474L-635 472L-638 472L-640 474L-641 485L-642 448L-638 426L-631 403L-624 363L-619 355L-614 352L-613 348L-607 344L-601 344L-598 341L-598 338L-509 336L-508 334L-471 334L-467 330L-467 305L-465 299L-462 293L-457 288Z",
		aile_d: "M75 318L136 321L137 323L156 324L245 326L246 328L312 328L320 330L343 331L403 333L480 333L481 335L598 338L598 341L601 344L607 344L611 346L614 352L619 355L624 363L627 385L634 414L636 417L642 448L641 485L640 474L638 472L635 472L633 474L633 458L631 456L622 452L599 452L582 453L579 456L579 468L578 461L575 456L572 456L571 458L561 458L560 460L550 460L548 457L536 457L525 458L523 460L511 460L509 463L507 463L505 460L490 461L487 464L487 477L485 464L483 462L479 462L425 467L424 469L392 470L291 479L286 483L284 483L283 481L269 481L235 484L230 486L213 486L212 488L190 488L179 489L177 491L157 491L114 495L112 497L91 497L90 499L77 499L75 486L75 444L72 442L72 436L75 434Z",
		fuselage: "M0 -58L4 -55L7 -48L9 -47L13 -35L17 -29L22 -13L26 13L28 14L33 24L35 33L38 36L50 36L58 40L65 51L68 62L72 69L72 71L70 71L64 77L60 87L60 94L57 94L55 96L55 103L60 119L65 158L67 316L69 318L76 319L76 482L78 501L66 542L65 578L56 672L52 693L46 749L28 862L24 879L23 894L25 896L40 896L41 898L245 908L248 911L248 920L250 921L246 989L242 994L239 989L235 989L179 995L178 997L168 997L168 993L165 990L153 990L114 992L110 996L105 996L103 993L96 993L36 997L34 999L34 1012L6 1015L1 1026L-2 1025L-3 1017L-5 1015L-34 1012L-34 999L-36 997L-96 993L-103 993L-105 996L-110 996L-114 992L-153 990L-165 990L-168 993L-168 997L-235 989L-239 989L-241 991L-241 994L-243 994L-243 991L-246 989L-247 958L-250 935L-250 922L-248 920L-249 915L-246 908L-40 898L-39 896L-24 896L-22 894L-50 721L-63 603L-66 541L-78 501L-76 482L-76 319L-69 318L-67 316L-65 159L-60 119L-52 88L-52 85L-54 83L-57 83L-59 87L-61 86L-61 72L-66 65L-71 63L-71 61L-65 48L-58 39L-56 39L-52 35L-37 35L-35 33L-30 17L-25 9L-22 -13L-17 -29L-6 -52L-3 -56Z",
		volet_g: "M-504 424L-484 424L-483 426L-343 433L-291 434L-236 439L-161 441L-148 443L-127 443L-120 445L-85 445L-81 447L-81 458L-78 460L-75 470L-76 494L-77 499L-89 499L-93 497L-124 496L-125 494L-139 494L-158 491L-178 491L-180 489L-191 488L-223 487L-224 485L-240 485L-246 483L-279 480L-282 480L-284 483L-286 483L-291 479L-402 469L-424 469L-425 467L-479 462L-484 462L-486 464L-487 477L-487 464L-490 461L-505 460L-507 463L-509 463L-512 460L-511 432Z",
		volet_d: "M484 424L504 424L504 426L511 432L512 438L512 460L509 463L507 463L505 460L490 461L487 464L487 477L485 464L483 462L479 462L425 467L424 469L392 470L291 479L286 483L284 483L283 481L269 481L235 484L230 486L213 486L212 488L190 488L179 489L177 491L157 491L114 495L112 497L91 497L90 499L77 499L76 494L75 470L77 462L81 458L81 447L85 445L119 445L127 443L148 443L155 441L192 441L204 439L255 438L256 436L277 436L291 434L343 433Z",
		aileron_g: "M-607 410L-572 411L-563 413L-510 413L-508 416L-508 429L-511 452L-608 445L-609 430Z",
		aileron_d: "M605 410L607 410L608 414L609 452L582 453L579 456L579 468L578 461L575 456L572 456L571 458L561 458L560 460L550 460L548 457L512 460L508 430L509 414L564 411Z",
		prof_g: "M-246 918L-228 918L-228 956L-225 959L-115 963L-114 965L-85 964L-83 966L-50 966L-46 968L-9 968L-6 983L-4 1015L-34 1012L-34 999L-36 997L-96 993L-103 993L-105 996L-110 996L-114 992L-153 990L-165 990L-168 993L-168 997L-235 989L-239 989L-241 991L-241 994L-243 994L-243 991L-246 989L-247 958L-250 935L-250 922L-248 919Z",
		prof_d: "M228 918L247 918L250 921L246 989L242 994L239 989L235 989L179 995L178 997L168 997L168 993L165 990L153 990L114 992L110 996L105 996L103 993L96 993L36 997L34 999L34 1012L4 1015L6 983L9 968L46 968L83 966L86 964L114 965L115 963L225 959L228 956Z",
		derive: "M-5 861L5 861L9 866L5 943L5 979L2 998L2 1019L-1 1017L-1 1005L-5 979L-5 941L-9 878L-9 866Z",
		cone: "M0 -58L4 -55L7 -48L9 -47L13 -35L17 -29L22 -13L26 12L-26 12L-22 -13L-17 -29L-6 -52L-3 -56Z"
	};

	/* tableaux du manuel, section 5 [O] : releves par outils/extrait_manuel.py */
	const MANUEL = {
		decollage: [
			{lb: 5512, sep: false, vr: 77, v50: 91, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30, 37], trq: [[100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100]], roulage: [[705, 755, 800, 850, 905, 960, 1020, 1075], [750, 825, 890, 945, 1005, 1085, 1155, 1205], [825, 920, 985, 1065, 1140, 1215, 1290, 1350], [915, 1020, 1110, 1190, 1275, 1360, 1450, 1510], [1015, 1155, 1245, 1335, 1425, 1520, 1620, 1695]], d50: [[1150, 1225, 1300, 1380, 1460, 1545, 1630, 1690], [1225, 1345, 1435, 1520, 1610, 1705, 1800, 1865], [1340, 1480, 1575, 1675, 1775, 1880, 1985, 2060], [1475, 1630, 1740, 1850, 1960, 2075, 2190, 2275], [1625, 1800, 1920, 2040, 2160, 2285, 2415, 2505]]},
			{lb: 6579, sep: false, vr: 85, v50: 94, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30, 37], trq: [[100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100]], roulage: [[1035, 1110, 1180, 1260, 1345, 1440, 1530, 1595], [1110, 1225, 1320, 1415, 1510, 1610, 1710, 1785], [1220, 1365, 1475, 1580, 1685, 1800, 1930, 2010], [1360, 1535, 1650, 1765, 1885, 2025, 2155, 2250], [1525, 1715, 1840, 1990, 2125, 2265, 2410, 2515]], d50: [[1500, 1605, 1710, 1820, 1930, 2045, 2160, 2240], [1605, 1770, 1895, 2010, 2135, 2260, 2390, 2480], [1765, 1955, 2090, 2225, 2360, 2500, 2645, 2745], [1950, 2165, 2310, 2460, 2610, 2760, 2920, 3030], [2155, 2390, 2550, 2715, 2880, 3045, 3220, 3340]]},
			{lb: 7394, sep: false, vr: 90, v50: 99, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30, 37], trq: [[100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100]], roulage: [[1395, 1500, 1610, 1720, 1835, 1955, 2095, 2185], [1495, 1670, 1800, 1920, 2065, 2205, 2345, 2440], [1665, 1865, 2020, 2165, 2310, 2465, 2620, 2730], [1855, 2100, 2255, 2415, 2580, 2750, 2950, 3075], [2090, 2345, 2520, 2700, 2880, 3095, 3285, 3425]], d50: [[1990, 2135, 2290, 2440, 2590, 2745, 2905, 3015], [2130, 2375, 2545, 2700, 2870, 3040, 3215, 3335], [2365, 2625, 2805, 2990, 3175, 3360, 3550, 3690], [2615, 2905, 3105, 3305, 3505, 3710, 3920, 4070], [2890, 3210, 3430, 3645, 3865, 4090, 4320, 4485]]},
			{lb: 7615, sep: false, vr: 90, v50: 99, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30, 37], trq: [[100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100], [100, 100, 100, 100, 100, 100, 100, 100]], roulage: [[1450, 1575, 1675, 1805, 1925, 2055, 2180, 2275], [1570, 1740, 1890, 2015, 2155, 2295, 2460, 2565], [1735, 1955, 2105, 2255, 2425, 2590, 2750, 2870], [1950, 2185, 2370, 2540, 2715, 2890, 3075, 3205], [2175, 2465, 2650, 2835, 3030, 3225, 3455, 3595]], d50: [[2065, 2215, 2380, 2535, 2695, 2855, 3020, 3135], [2210, 2465, 2645, 2805, 2985, 3160, 3345, 3470], [2455, 2730, 2915, 3110, 3300, 3495, 3695, 3840], [2720, 3020, 3230, 3435, 3645, 3860, 4080, 4235], [3010, 3340, 3570, 3795, 4025, 4260, 4500, 4670]]},
			{lb: 5512, sep: true, vr: 77, v50: 91, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30, 37], trq: [[100, 100, 100, 100, 100, 100, 89, 68], [100, 100, 100, 100, 100, 100, 84, 67], [100, 100, 100, 100, 100, 96, 80, 65], [100, 100, 100, 100, 100, 91, 75, 63], [100, 100, 100, 100, 97, 86, 71, 61]], roulage: [[705, 755, 800, 850, 905, 960, 1080, 1415], [750, 825, 890, 945, 1005, 1085, 1235, 1595], [825, 920, 985, 1065, 1140, 1230, 1430, 1780], [915, 1020, 1110, 1190, 1275, 1410, 1675, 2025], [1015, 1155, 1245, 1335, 1440, 1640, 1960, 2290]], d50: [[1150, 1225, 1300, 1380, 1460, 1545, 1710, 2160], [1225, 1345, 1435, 1520, 1610, 1705, 1935, 2400], [1340, 1480, 1575, 1675, 1775, 1900, 2205, 2670], [1475, 1630, 1740, 1850, 1960, 2160, 2530, 3000], [1625, 1800, 1920, 2040, 2180, 2460, 2940, 3385]]},
			{lb: 6579, sep: true, vr: 85, v50: 94, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30, 37], trq: [[100, 100, 100, 100, 100, 100, 89, 68], [100, 100, 100, 100, 100, 100, 84, 67], [100, 100, 100, 100, 100, 96, 80, 65], [100, 100, 100, 100, 100, 91, 75, 63], [100, 100, 100, 100, 97, 86, 71, 61]], roulage: [[1035, 1110, 1180, 1260, 1345, 1440, 1605, 2105], [1110, 1225, 1320, 1415, 1510, 1610, 1850, 2370], [1220, 1365, 1475, 1580, 1685, 1820, 2145, 2675], [1360, 1535, 1650, 1765, 1885, 2110, 2505, 3045], [1525, 1715, 1840, 1990, 2145, 2445, 2965, 3490]], d50: [[1500, 1605, 1710, 1820, 1930, 2045, 2275, 2905], [1605, 1770, 1895, 2010, 2135, 2260, 2590, 3250], [1765, 1955, 2090, 2225, 2360, 2535, 2970, 3640], [1950, 2165, 2310, 2460, 2610, 2890, 3435, 4115], [2155, 2390, 2550, 2715, 2905, 3305, 4020, 4685]]},
			{lb: 7394, sep: true, vr: 90, v50: 99, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30, 37], trq: [[100, 100, 100, 100, 100, 100, 89, 68], [100, 100, 100, 100, 100, 100, 84, 67], [100, 100, 100, 100, 100, 96, 80, 65], [100, 100, 100, 100, 100, 91, 75, 63], [100, 100, 100, 100, 97, 86, 71, 61]], roulage: [[1395, 1500, 1610, 1720, 1835, 1955, 2205, 2935], [1495, 1670, 1800, 1920, 2065, 2205, 2560, 3330], [1665, 1865, 2020, 2165, 2310, 2495, 2985, 3790], [1855, 2100, 2255, 2415, 2580, 2900, 3540, 4360], [2090, 2345, 2520, 2700, 2935, 3375, 4230, 5050]], d50: [[1990, 2135, 2290, 2440, 2590, 2745, 3085, 3995], [2130, 2375, 2545, 2700, 2870, 3040, 3540, 4505], [2365, 2625, 2805, 2990, 3175, 3410, 4090, 5100], [2615, 2905, 3105, 3305, 3505, 3915, 4770, 5835], [2890, 3210, 3430, 3645, 3905, 4505, 5645, 6730]]},
			{lb: 7615, sep: true, vr: 90, v50: 99, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30, 37], trq: [[100, 100, 100, 100, 100, 100, 89, 68], [100, 100, 100, 100, 100, 100, 84, 67], [100, 100, 100, 100, 100, 96, 80, 65], [100, 100, 100, 100, 100, 91, 75, 63], [100, 100, 100, 100, 97, 86, 71, 61]], roulage: [[1450, 1575, 1675, 1805, 1925, 2055, 2320, 3085], [1570, 1740, 1890, 2015, 2155, 2295, 2690, 3500], [1735, 1955, 2105, 2255, 2425, 2620, 3140, 3990], [1950, 2185, 2370, 2540, 2715, 3050, 3730, 4595], [2175, 2465, 2650, 2835, 3060, 3550, 4455, 5375]], d50: [[2065, 2215, 2380, 2535, 2695, 2855, 3210, 4170], [2210, 2465, 2645, 2805, 2985, 3160, 3685, 4705], [2455, 2730, 2915, 3110, 3300, 3545, 4265, 5335], [2720, 3020, 3230, 3435, 3645, 4080, 4985, 6115], [3010, 3340, 3570, 3795, 4065, 4700, 5905, 7070]]}
		],
		montee: [
			{lb: 5794, alt: [0, 2000, 4000, 6000, 8000], isa: [-20, -10, 0, 10, 20, 30], vz: [[2885, 2870, 2855, 2845, 2830, 2810], [2860, 2845, 2830, 2810, 2795, 2775], [2840, 2820, 2805, 2785, 2765, 2750], [2810, 2790, 2770, 2750, 2735, 2710], [2775, 2755, 2735, 2710, 2690, 2665]]},
			{lb: 6594, alt: [0, 2000, 4000, 6000, 8000], isa: [-20, -10, 0, 10, 20, 30], vz: [[2440, 2425, 2410, 2400, 2380, 2365], [2415, 2400, 2385, 2365, 2350, 2330], [2395, 2375, 2360, 2340, 2325, 2305], [2365, 2345, 2330, 2310, 2290, 2270], [2335, 2315, 2290, 2270, 2250, 2230]]},
			{lb: 7394, alt: [0, 2000, 4000, 6000, 8000], isa: [-20, -10, 0, 10, 20, 30], vz: [[2080, 2065, 2050, 2040, 2020, 2005], [2055, 2040, 2025, 2005, 1990, 1975], [2035, 2015, 1995, 1980, 1965, 1945], [2005, 1985, 1970, 1950, 1930, 1910], [1975, 1955, 1935, 1910, 1890, 1870]]},
			{lb: 7615, alt: [0, 2000, 4000, 6000, 8000], isa: [-20, -10, 0, 10, 20, 30], vz: [[2000, 1985, 1970, 1955, 1940, 1925], [1980, 1965, 1950, 1935, 1920, 1900], [1960, 1945, 1925, 1910, 1890, 1870], [1940, 1920, 1900, 1880, 1860, 1840], [1915, 1895, 1870, 1850, 1830, 1810]]}
		],
		atterrissage: [
			{lb: 5071, vapp: 80, vtoucher: 60, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30, 37], roulage: [[885, 950, 1000, 1030, 1080, 1115, 1180, 1230], [950, 1030, 1065, 1115, 1150, 1200, 1245, 1310], [1000, 1080, 1150, 1200, 1230, 1280, 1345, 1395], [1080, 1180, 1230, 1280, 1345, 1395, 1445, 1510], [1180, 1245, 1310, 1360, 1445, 1510, 1560, 1610]], d50: [[1900, 2000, 2070, 2135, 2200, 2300, 2360, 2430], [2000, 2100, 2200, 2265, 2330, 2430, 2495, 2560], [2100, 2230, 2330, 2395, 2460, 2560, 2655, 2755], [2230, 2360, 2460, 2525, 2645, 2720, 2820, 2920], [2360, 2490, 2590, 2690, 2790, 2885, 2985, 3085]]},
			{lb: 6250, vapp: 80, vtoucher: 65, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30, 37], roulage: [[1050, 1115, 1180, 1215, 1280, 1310, 1380, 1445], [1115, 1215, 1245, 1310, 1345, 1410, 1475, 1540], [1180, 1280, 1345, 1410, 1445, 1510, 1575, 1640], [1280, 1380, 1445, 1510, 1575, 1640, 1705, 1770], [1380, 1475, 1540, 1610, 1705, 1770, 1835, 1900]], d50: [[1900, 2000, 2070, 2135, 2200, 2300, 2360, 2430], [2000, 2100, 2200, 2265, 2330, 2430, 2495, 2560], [2100, 2230, 2330, 2395, 2460, 2560, 2655, 2755], [2230, 2360, 2460, 2525, 2645, 2720, 2820, 2920], [2360, 2490, 2590, 2690, 2790, 2885, 2985, 3085]]},
			{lb: 7110, vapp: 85, vtoucher: 78, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30, 37], roulage: [[1575, 1675, 1740, 1840, 1905, 2000, 2070, 2135], [1675, 1805, 1870, 1970, 2070, 2135, 2230, 2300], [1805, 1940, 2035, 2135, 2230, 2330, 2430, 2495], [1940, 2100, 2200, 2300, 2395, 2530, 2625, 2690], [2100, 2265, 2360, 2495, 2590, 2725, 2855, 2920]], d50: [[2135, 2265, 2330, 2430, 2530, 2625, 2690, 2790], [2265, 2395, 2495, 2590, 2690, 2790, 2890, 2955], [2395, 2560, 2660, 2790, 2890, 2985, 3085, 3185], [2560, 2725, 2855, 2955, 3050, 3215, 3315, 3380], [2725, 2920, 3020, 3180, 3280, 3410, 3570, 3640]]}
		]
	};

	/* postes de chargement : numero du simulateur, nom, bras en pouces [O 6.4], masse maximale [O 2.5 pour les soutes, E pour les sieges] */
	const POSTES = [
		{ n: 1, nom: "Pilote", bras: 178.5, max: 300 }, { n: 2, nom: "Copilote", bras: 178.5, max: 300 },
		{ n: 3, nom: "Mil. gauche", bras: 224.8, max: 300 }, { n: 4, nom: "Mil. droit", bras: 224.8, max: 300 },
		{ n: 5, nom: "Arr. gauche", bras: 267.1, max: 300 }, { n: 6, nom: "Arr. droit", bras: 267.1, max: 300 },
		{ n: 7, nom: "Soute arri\u00e8re", bras: 303.0, max: 220 }, { n: 8, nom: "Coffre avant", bras: 128.0, max: 110 }
	];
	/* avion vide [O 1.3 et 6.4.3] ; carburant a 4,820 m [O 6.4] */
	const VIDE = { masse: 4784, bras: 186.10 }, BRAS_CARBURANT = 189.76;
	const MASSES = { roulage: 7650, decollage: 7615, atterrissage: 7110, sansCarburant: 6252 };
	/* limites de centrage en % de la corde, train sorti, volets rentres [O 2.5] : [masse, %] */
	const CENTRAGE_AVANT = [[4409, 14], [6250, 18], [6579, 20.85], [7024, 23.8], [7394, 23.8], [7615, 34.4]];
	const CENTRAGE_ARRIERE = [[6986, 35.5], [7394, 35], [7615, 34.7]];
	const pourcent = bras => (bras - 172.93) / 59.45 * 100;        /* [O 6.4] */

	function chargement(V) {
		let charge = 0, moment = VIDE.masse * VIDE.bras;
		for (let i = 0; i < 8; i++) { const w = Math.max(0, V["s" + (i + 1)]); charge += w; moment += w * POSTES[i].bras; }
		const sans = VIDE.masse + charge, total = V.masse > 2000 ? V.masse : sans + (V.gauche + V.droite) * 6.7, carburant = Math.max(0, total - sans);
		const cgSans = pourcent(moment / sans), cg = pourcent((moment + carburant * BRAS_CARBURANT) / (sans + carburant));
		return { charge: charge, sans: sans, total: total, carburant: carburant, cgSans: cgSans, cg: cg };
	}

	/* liste des limites depassees ; vide = tout est bon. ausol : la masse au parking admise est celle du roulage */
	function limites(C, ausol) {
		const r = [], maxi = ausol ? MASSES.roulage : MASSES.decollage;
		if (C.total > maxi) { r.push("Trop lourd de " + masse(C.total - maxi)); }
		if (C.sans > MASSES.sansCarburant) { r.push("Sans carburant : trop lourd de " + masse(C.sans - MASSES.sansCarburant)); }
		/* au roulage la limite avant est la meme, decalee du carburant de roulage : 7430 a 7650 lb au lieu de 7394 a 7615 lb */
		const w = ausol && C.total > 7394 ? C.total - 35 : C.total;
		if (C.cg < interpoler(CENTRAGE_AVANT, w)) { r.push(C.total > 7394 ? "Trop lourd pour ce centrage" : "Centrage trop avant"); }
		if (C.cg > interpoler(CENTRAGE_ARRIERE, w)) { r.push("Centrage trop arri\u00e8re"); }
		if (r.length === 0) {
			if (C.cgSans < interpoler(CENTRAGE_AVANT, C.sans)) { r.push("R\u00e9servoirs vides : centrage trop avant"); }
			if (C.cgSans > interpoler(CENTRAGE_ARRIERE, C.sans)) { r.push("R\u00e9servoirs vides : centrage trop arri\u00e8re"); }
		}
		return r;
	}

	/* autonomie en heures ; negatif si le debit est trop faible pour etre calculee */
	function autonomie(V) { return V.debit > 8 ? (V.gauche + V.droite) / V.debit : -1; }

	/* ============================== 5. Performances du manuel ============================== */

	/* decrochage volets LDG : masse en lb, vitesse en KIAS [O 5.6.1] */
	const TABLE_DECROCHAGE_LDG = [[4850, 53], [5512, 57], [6579, 61], [7394, 65]];
	const PISTES = [["Dure et s\u00e8che", 1], ["Herbe dure", 1.07], ["Herbe courte", 1.1], ["Dure, mouill\u00e9e", 1.15], ["Herbe haute", 1.25], ["Glissante", 1.3]];

	const isa = alt => 15 - 1.9812 * alt / 1000;

	/* vent : -10 % tous les 10 kt de face, +30 % tous les 10 kt d'arriere [O 5.9 et 5.14] */
	function correction(vent, piste) { return (vent >= 0 ? 1 - 0.01 * vent : 1 - 0.03 * vent) * PISTES[piste][1]; }

	function rang(liste, x) {
		let i = 0;
		while (i < liste.length - 2 && x > liste[i + 1]) { i++; }
		return { i: i, f: borner((x - liste[i]) / (liste[i + 1] - liste[i]), 0, 1) };
	}
	/* lignes : altitude ; colonnes : ecart de temperature */
	function plan(tab, a, t) {
		const b = tab[a.i], c = tab[a.i + 1], x = b[t.i] + (b[t.i + 1] - b[t.i]) * t.f, y = c[t.i] + (c[t.i + 1] - c[t.i]) * t.f;
		return x + (y - x) * a.f;
	}
	/* tableaux : liste triee par masse. Sous la plus petite valeur d'un tableau, on garde celle-ci, plus prudente ; au-dela de la plus grande, on ne calcule pas */
	function lireTableaux(tableaux, champs, lb, alt, ecartIsa) {
		const t0 = tableaux[0], der = tableaux[tableaux.length - 1];
		if (lb > der.lb + 0.5) { return { refus: "Masse au-dessus du tableau (" + masse(der.lb) + ")" }; }
		if (alt > t0.alt[t0.alt.length - 1] + 0.5) { return { refus: "Altitude au-dessus du tableau (" + milliers(t0.alt[t0.alt.length - 1]) + " ft)" }; }
		if (ecartIsa > t0.isa[t0.isa.length - 1] + 0.05) { return { refus: "Trop chaud pour le tableau (ISA +" + t0.isa[t0.isa.length - 1] + " \u00b0C)" }; }
		const m = rang(tableaux.map(x => x.lb), lb), a = rang(t0.alt, alt), t = rang(t0.isa, ecartIsa), r = {};
		champs.forEach(c => { const x = plan(tableaux[m.i][c], a, t), y = plan(tableaux[m.i + 1][c], a, t); r[c] = x + (y - x) * m.f; });
		return r;
	}
	/* C : masse, alt, temp, vent, piste, separateur */
	function performances(C) {
		const e = C.temp - isa(C.alt), k = correction(C.vent, C.piste), D = MANUEL.decollage.filter(x => x.sep === C.separateur), A = MANUEL.atterrissage;
		const dec_ = lireTableaux(D, ["trq", "roulage", "d50"], C.masse, C.alt, e), mon = lireTableaux(MANUEL.montee, ["vz"], C.masse, C.alt, e), att = lireTableaux(A, ["roulage", "d50"], C.masse, C.alt, e);
		if (!dec_.refus) {
			dec_.roulage *= k; dec_.d50 *= k;
			dec_.vr = Math.round(interpoler(D.map(x => [x.lb, x.vr]), C.masse));
			dec_.v50 = Math.round(interpoler(D.map(x => [x.lb, x.v50]), C.masse));
		}
		if (!mon.refus && C.separateur) { mon.refus = "Pas de tableau avec le s\u00e9parateur d'inertie"; }
		if (!att.refus) {
			att.roulage *= k; att.d50 *= k;
			att.vapp = Math.round(interpoler(A.map(x => [x.lb, x.vapp]), C.masse));
			att.vtoucher = Math.round(interpoler(A.map(x => [x.lb, x.vtoucher]), C.masse));
			att.vs = Math.round(interpoler(TABLE_DECROCHAGE_LDG, C.masse));
		}
		return { ecartIsa: e, decollage: dec_, montee: mon, atterrissage: att };
	}

	/* ============================== 6. Alarmes ============================== */

	/* messages du contrat : texte de l'avion par niveau (2 ambre, 3 rouge, 1 blanc) et sens en francais [O 3.12] */
	const MESSAGES = [
		{ cle: "casItt", t: { 3: "ITT", 2: "ITT HI" }, s: "Temp\u00e9rature de turbine trop haute" },
		{ cle: "casNg", t: { 3: "NG" }, s: "Ng au-dessus de la limite" },
		{ cle: "casProp", t: { 3: "PROP" }, s: "R\u00e9gime d'h\u00e9lice trop haut" },
		{ cle: "casHuileP", t: { 3: "OIL PRESS" }, s: "Pression d'huile hors limites" },
		{ cle: "casHuileT", t: { 3: "OIL TEMP" }, s: "Temp\u00e9rature d'huile hors limites" },
		{ cle: "casFadec", t: { 3: "FADEC FAIL", 2: "FADEC FAULT" }, s: "D\u00e9faut de la r\u00e9gulation moteur" },
		{ cle: "casChip", t: { 2: "CHIP" }, s: "Limaille dans l'huile" },
		{ cle: "casProt", t: { 2: "ENG PROT ACTIVE" }, s: "Protection moteur en action" },
		{ cle: "casExceed", t: { 2: "EXCEEDANCE" }, s: "D\u00e9passement enregistr\u00e9" },
		{ cle: "casNp", t: { 2: "NP 2000 MAX" }, s: "H\u00e9lice command\u00e9e \u00e0 2 000 tr/min" },
		{ cle: "casMism", t: { 2: "FEATHER MISMATCH" }, s: "H\u00e9lice pas en drapeau" },
		{ cle: "casAbort", t: { 1: "ABORTING START" }, s: "D\u00e9marrage interrompu" },
		{ cle: "casSec", t: { 1: "FEATHER SECURED" }, s: "H\u00e9lice tenue en drapeau" }
	];

	/* liste triee, la plus grave en premier : { n: niveau, t: texte, s: sens } */
	function alarmes(V) {
		const r = [], aj = (n, t, s) => r.push({ n: n, t: t, s: s });
		MESSAGES.forEach(m => { const n = Math.round(V[m.cle]); if (n > 0) { aj(n, m.t[n] || m.t[3] || m.t[2] || m.t[1], m.s); } });
		const ouvertes = V.p0 > 0.01 || V.p1 > 0.01 || V.p2 > 0.01 || V.p3 > 0.01, vol = V.sol < 0.5, tourne = V.feu > 0.5;
		if (ouvertes) { aj(vol || tourne ? 3 : 1, "PORTE OUVERTE", vol ? "Une porte est ouverte en vol" : "Une porte ou un coffre est ouvert"); }
		if (V.capotG > 0.5 || V.capotD > 0.5) { aj(tourne ? 3 : 1, "CAPOT OUVERT", "Un capot moteur est ouvert"); }
		if (V.cales > 0.5 && !vol) { aj(tourne ? 2 : 1, "CALES POS\u00c9ES", tourne ? "\u00c0 retirer avant de rouler" : "Cales devant les roues"); }
		if (V.parc > 0.5) { aj(tourne ? 2 : 1, "GROUPE DE PARC", tourne ? "\u00c0 d\u00e9brancher avant de rouler" : "Avion aliment\u00e9 par le groupe"); }
		const total = V.gauche + V.droite, bas = Math.min(V.gauche, V.droite);
		if (total > 0 && bas < 9) { aj(2, "CARBURANT BAS", "Moins de " + volume(9) + " dans un r\u00e9servoir"); }
		if (Math.abs(V.gauche - V.droite) > ECART_MAX) { aj(2, "\u00c9CART CARBURANT", volume(Math.abs(V.gauche - V.droite)) + " entre les r\u00e9servoirs"); }
		if (V.uHuile > 1.05) { aj(V.uHuile > 3 ? 2 : 1, "NIVEAU D'HUILE", "Compl\u00e9ter de " + huile(V.uHuile)); }
		if (V.attente > 0.5 && !tourne) { aj(1, "D\u00c9MARREUR", "Attendre " + chrono(V.attente) + " avant un essai"); }
		return r.map((a, i) => { a.i = i; return a; }).sort((a, b) => b.n - a.n || a.i - b.i);
	}

	/* ============================== 7. Regles au sol ============================== */

	const moteurTourne = V => V.feu > 0.5 || V.np > 10;
	function refusSol(V) { return V.sol < 0.5 ? "Avion en vol : commande refus\u00e9e." : V.vsol > 0.5 ? "Avion en mouvement : arr\u00eatez-vous d'abord." : ""; }
	/* demarrage, ventilation apres une interruption, ventilation manuelle : le demarreur entraine le moteur */
	const demarreur = V => { const e = Math.round(V.fadec); return e === 3 || e === 7 || (e === 5 && V.ventil > 0.5); };
	function refusHelice(V) { return V.feu > 0.5 ? "Moteur en marche : personne ne s'approche de l'h\u00e9lice." : demarreur(V) ? "Le d\u00e9marreur tourne : personne ne s'approche de l'h\u00e9lice." : V.np > 10 ? "L'h\u00e9lice tourne encore : attendez son arr\u00eat." : ""; }
	/* position de 0 a 1, que le jeu la donne de 0 a 1 ou de 0 a 100 */
	const part = x => borner(x > 1.001 ? x / 100 : x, 0, 1);

	/* tout ce qui s'ouvre ou se pose autour de l'avion : pos rend la position (0 a 1), refus la raison d'un refus avant d'ouvrir ou de fermer, agir envoie la commande */
	const porte = (nom, point, mots) => ({
		nom: nom, ouvrir: "Ouvrir", fermer: "Fermer", mots: mots || ["FERM\u00c9E", "OUVERTE"], pos: V => part(V["p" + point]), but: V => V["b" + point] > 50, ordre: (oui, l) => l.poser("b" + point, oui ? 100 : 0),
		refus: (V, oui) => oui ? refusSol(V) || refusHelice(V) : "",
		agir: oui => ecrire("INTERACTIVE POINT GOAL:" + point, "percent", oui ? 100 : 0)
	});
	const capot = (nom, cle, variable) => ({
		nom: nom, ouvrir: "Ouvrir", fermer: "Fermer", mots: ["FERM\u00c9", "OUVERT"], pos: V => part(V[cle + "Pos"]), but: V => V[cle] > 0.5, ordre: (oui, l) => l.poser(cle, oui ? 1 : 0),
		refus: (V, oui) => oui ? refusSol(V) || refusHelice(V) : cle === "capotG" && V.bouchon > 0.001 ? "Remettez d'abord le bouchon d'huile." : "",
		agir: oui => ecrire(PRE + variable, "number", oui ? 1 : 0)
	});
	const AU_SOL = {
		cabine: porte("Porte de cabine", 0),
		pilote: porte("Porte pilote", 1),
		coffre: porte("Coffre avant", 2, ["FERM\u00c9", "OUVERT"]),
		issue: porte("Issue de secours", 3),
		capotG: capot("Capot gauche", "capotG", "CAPOT_GAUCHE_OUVERT"),
		capotD: capot("Capot droit", "capotD", "CAPOT_DROIT_OUVERT"),
		cales: {
			nom: "Cales de roue", ouvrir: "Poser", fermer: "Retirer", mots: ["RETIR\u00c9ES", "POS\u00c9ES"], pos: V => V.cales > 0.5 ? 1 : 0, ordre: (oui, l) => l.poser("cales", oui ? 1 : 0),
			refus: (V, oui) => V.sol < 0.5 ? "Avion en vol : commande refus\u00e9e." : oui ? refusSol(V) || refusHelice(V) : "",
			/* la variable seule : l'evenement COVER_SET ne marche qu'a pied, hors de l'avion */
			agir: oui => ecrire("COVER ON:0", "bool", oui ? 1 : 0)
		},
		parc: {
			nom: "Groupe de parc", ouvrir: "Appeler", fermer: "Renvoyer", mots: ["ABSENT", "BRANCH\u00c9"], pos: V => 0.6 * part(V.gpuApproche) + 0.4 * part(V.gpuCable), but: V => V.gpuDemande > 0.5, ordre: (oui, l) => l.poser("gpuDemande", oui ? 1 : 0),
			refus: (V, oui) => !oui ? "" : refusSol(V) || refusHelice(V) || (V.p4 > 0.01 ? "Un groupe du simulateur est d\u00e9j\u00e0 branch\u00e9." : ""),
			agir: oui => { const x = oui ? 1 : 0; ecrire(PRE + "GPU_DEMANDE", "number", x); ecrire(PRE + "GPU_BRANCHER", "number", x); }
		},
		oxygene: {
			nom: "Trappe d'oxyg\u00e8ne", ouvrir: "Ouvrir", fermer: "Fermer", mots: ["FERM\u00c9E", "OUVERTE"], pos: V => part(V.oxygenePos), but: V => V.oxygene > 0.5, ordre: (oui, l) => l.poser("oxygene", oui ? 1 : 0),
			refus: (V, oui) => oui ? refusSol(V) || refusHelice(V) : "",
			agir: oui => ecrire(PRE + "TRAPPE_OXYGENE_OUVERTE", "number", oui ? 1 : 0)
		}
	};

	/* ============================== 8. Entretien ============================== */

	/* pieces suivies : travail du contrat, nom, lecture (0 a 100 %), detail */
	const PIECES = [
		{ n: 1, nom: "Huile moteur", bouton: "Remplir", cles: ["uHuile"], u: V => V.uHuile <= 1 ? 50 * V.uHuile : borner(50 + (V.uHuile - 1) * 17.5, 0, 100), d: V => V.uHuile < 0.05 ? "plein" : "- " + huile(V.uHuile) },
		{ n: 2, nom: "Pneus  N / G / D", bouton: "Changer", cles: ["uPneuN", "uPneuG", "uPneuD"] },
		{ n: 3, nom: "Freins  G / D", bouton: "Changer", cles: ["uFreinG", "uFreinD"] },
		{ n: 4, nom: "Batterie", bouton: "Changer", cles: ["uBatt"] },
		{ n: 5, nom: "D\u00e9marreur-g\u00e9n\u00e9ratrice", bouton: "Changer", cles: ["uDemar"] },
		{ n: 6, nom: "Bougies d'allumage", bouton: "Changer", cles: ["uBougies"] },
		{ n: 7, nom: "Filtre \u00e0 carburant", bouton: "Changer", cles: ["uFiltre"] },
		{ n: 8, nom: "Hydraulique, 100 h", bouton: "Visiter", cles: ["uHydrau"], d: V => { const h = Math.round(100 - borner(V.uHydrau, 0, 100)); return h < 1 ? "\u00e0 faire" : "dans " + h + " h"; } },
		{ n: 9, nom: "Compresseur", bouton: "Laver", cles: ["uCompr"] },
		{ n: 10, nom: "Partie chaude", bouton: "Visiter", cles: ["uChaud"] },
		{ n: 11, nom: "Bords d'attaque des pales", bouton: "R\u00e9parer", cles: ["uHelice"] }
	];
	const TRAVAUX = {
		1: "Plein d'huile fait", 2: "Pneus remplac\u00e9s", 3: "Garnitures de frein remplac\u00e9es", 4: "Batterie remplac\u00e9e", 5: "D\u00e9marreur-g\u00e9n\u00e9ratrice remplac\u00e9", 6: "Bougies remplac\u00e9es",
		7: "Filtre \u00e0 carburant remplac\u00e9", 8: "Visite hydraulique faite", 9: "Compresseur lav\u00e9", 10: "Visite de la partie chaude faite", 11: "Bords d'attaque r\u00e9par\u00e9s",
		12: "D\u00e9passements effac\u00e9s", 13: "Avion remis \u00e0 neuf", 99: "Tout est remis \u00e0 z\u00e9ro"
	};
	const usureDe = (p, V) => p.u ? p.u(V) : Math.max.apply(null, p.cles.map(c => V[c]));
	const couleurUsure = u => u >= USURE_FAIRE ? "rouge" : u >= USURE_PREVOIR ? "ambre" : "vert";

	/* ============================== 9. Enregistreurs ============================== */

	/* heures de passage des quatre etapes du demarrage, lues sur les systemes de l'avion */
	class Demarrage {
		constructor() { this.t = [null, null, null, null]; this.actif = false; this.coupe = false; this.dernier = 0; }
		maj(V) {
			const e = Math.round(V.fadec);
			if (e === 3 && !this.actif) { this.actif = true; this.coupe = false; this.t = [0, null, null, null]; this.dernier = 0; }
			if (!this.actif) { return; }
			const t = V.demT > 0 ? V.demT : this.dernier;
			if (e === 3 || e === 4) {
				if (this.t[1] === null && V.feu > 0.5) { this.t[1] = t; }
				if (this.t[2] === null && V.feu > 0.5 && V.horsDrapeau > 0.5) { this.t[2] = t; }
				if (e === 4) { this.t[3] = t; this.actif = false; }
			} else { this.actif = false; this.coupe = true; }
			this.dernier = t;
		}
	}

	/* 60 dernieres secondes de vibration, deux points par seconde (le plus fort de la demi-seconde), et plage de resonance rencontree */
	class Vibrations {
		constructor() { this.pts = []; this.n = 0; this.fort = 0; this.cases = {}; this.version = 0; }
		maj(V) {
			this.fort = Math.max(this.fort, V.vib);
			if (V.regime > 100 && V.vibReson > 0.5) {
				const c = 25 * Math.round(V.regime / 25);
				if (!(this.cases[c] >= V.vibReson)) { this.cases[c] = V.vibReson; }
			}
			if (++this.n % 5 === 0) {
				this.pts.push(borner(this.fort, 0, 100));
				if (this.pts.length > 121) { this.pts.shift(); }
				this.fort = 0;
				this.version++;
			}
		}
		/* plage de regime ou la resonance a depasse la moitie de son maximum ; rien tant qu'elle est faible */
		plage() {
			let maxi = 0, a = 1e9, b = 0;
			for (const c in this.cases) { maxi = Math.max(maxi, this.cases[c]); }
			if (maxi < 5) { return null; }
			for (const c in this.cases) { if (this.cases[c] >= maxi / 2) { a = Math.min(a, Number(c)); b = Math.max(b, Number(c)); } }
			return { a: a - 25, b: b + 25 };
		}
	}

	/* ============================== 10. Pages : zone de 1220 x 864 points ============================== */

	const ETATS_FADEC = ["HORS TENSION", "AUTOTEST", "PR\u00caT, MOTEUR ARR\u00caT\u00c9", "D\u00c9MARRAGE", "MOTEUR EN MARCHE", "D\u00c9MARRAGE INTERROMPU", "ARR\u00caT DU MOTEUR", "VENTILATION MANUELLE"];
	const COULEURS_FADEC = ["gris", "cyan", "blanc", "cyan", "vert", "ambre", "blanc", "cyan"];
	const CAUSES = ["aucune", "pas d'allumage en 13 s", "Ng n'augmentait plus", "ITT au-dessus de 945 \u00b0C", "arr\u00eat demand\u00e9 par le pilote", "d\u00e9marreur au-del\u00e0 de 80 s"];
	const etatFadec = V => borner(Math.round(V.fadec), 0, 7);

	/* ---------- 1. Accueil ---------- */
	class PageAccueil {
		constructor(r, T) {
			this.T = T;
			const c = carte(r, 0, 0, 760, 864), K = 0.56, X = 380, Y = 92;
			this.situation = new Texte(c, "t28 gras g", 20, 12, 330, 40);
			this.moteur = new Texte(c, "t28 gras d", 400, 12, 340, 40);
			const s = dessin(c, 0, 0, 760, 700), S = SILHOUETTE, p = (nom, classe, miroir) => forme(s, "path", classe, { d: contour(S[nom], K, X, Y, miroir) });
			const px = x => X + K * x, py = y => Y + K * y;
			/* roues : sous les ailes et sous le nez, visibles train sorti */
			this.roues = [[-194, 409, "trainG"], [194, 409, "trainD"], [0, 117, "trainAv"]].map(q => ({ cle: q[2], x: q[0], y: q[1] }));
			p("aile_g", "aile"); p("aile_d", "aile");
			/* carburant dans les ailes : bande de 0,90 a 5,00 m de l'axe */
			[-1, 1].forEach(m => forme(s, "path", "gouverne", { d: "M" + px(m * 90) + " " + py(330) + "L" + px(m * 500) + " " + py(345) + "L" + px(m * 500) + " " + py(400) + "L" + px(m * 90) + " " + py(415) + "Z" }));
			this.carburant = [-1, 1].map(m => ({ m: m, d: new Attribut(forme(s, "path", "carburant", { d: "M0 0" }), "d"), e: null }));
			this.volets = ["volet_g", "volet_d"].map(n => new Etat(p(n, "volet")));
			p("aileron_g", "gouverne"); p("aileron_d", "gouverne");
			p("fuselage", "corps");
			p("prof_g", "gouverne"); p("prof_d", "gouverne"); p("derive", "gouverne");
			const glace = "M4 246L25 248L48 253L58 260L62 268L63 280L61 290L64 292L66 298L64 367L57 367L52 340L54 328L39 326L36 320L24 313L4 310Z";
			forme(s, "path", "glace", { d: contour(glace, K, X, Y) });
			forme(s, "path", "glace", { d: contour(glace, K, X, Y, -1) });
			p("cone", "cone");
			this.helice = new Etat(forme(s, "rect", "disque", { x: px(-115), y: py(-14), width: 230 * K, height: 6, rx: 3 }));
			this.roues.forEach(q => {
				q.e = forme(s, "rect", "roue", { x: px(q.x) - 7, y: py(q.y) - 13, width: 14, height: 26, rx: 5 });
				q.etat = new Etat(q.e);
				q.vu = new Vu(q.e, false);
				q.cale = [-1, 1].map(m => new Vu(forme(s, "path", "cale", { d: "M" + (px(q.x) - 14) + " " + (py(q.y) + m * 17) + "h28v" + m * 8 + "h-28Z" }), false));
			});
			/* ouvertures : [cle, cote, debut, fin, saillie en cm] */
			this.ouvertures = [["cabine", -1, 497, 611, 105], ["pilote", -1, 287, 372, 60], ["coffre", -1, 192, 232, 40], ["issue", 1, 435, 492, 34]].map(q => {
				const e = forme(s, "rect", "ouverture", { x: 0, y: py(q[2]), width: 5, height: (q[3] - q[2]) * K, rx: 2 });
				return { cle: q[0], cote: q[1], saillie: q[4] * K, e: e, etat: new Etat(e), l: new Attribut(e, "width"), x: new Attribut(e, "x"), bord: px(q[1] * (q[0] === "issue" ? 67 : 64)) };
			});
			/* legendes : nom, valeur, trait vers l'avion */
			/* long : largeur du nom ecrit, d'ou part le trait */
			const legende = (cle, nom, y, cote, long, tx, ty) => {
				const x = cote === "g" ? 20 : 520;
				etiquette(c, "t24 leg " + cote, x, y, 220, 28, nom);
				this[cle] = new Texte(c, "t26 gras " + cote, x, y + 27, 220, 32);
				if (tx !== undefined) { forme(s, "path", "renvoi", { d: "M" + (cote === "g" ? 32 + long : 728 - long) + " " + (y + 16) + "L" + tx + " " + ty }); }
			};
			legende("tParc", "Groupe de parc", 62, "g");
			legende("tCoffre", "Coffre avant", 124, "g", 127, px(-66), py(212));
			legende("tPilote", "Porte pilote", 186, "g", 120, px(-66), py(318));
			legende("tCabine", "Porte de cabine", 400, "g", 161, px(-70), py(554));
			legende("tTrain", "Train", 470, "g");
			legende("tCapots", "Capots moteur", 62, "d", 152, px(56), py(48));
			legende("tCales", "Cales de roue", 124, "d");
			legende("tFrein", "Frein de parc", 186, "d");
			legende("tIssue", "Issue de secours", 400, "d", 167, px(70), py(470));
			legende("tVolets", "Volets", 470, "d");
			/* groupe de parc : dessine apres les traits, qu'il cache */
			this.chariot = forme(s, "g", "chariot", {});
			forme(this.chariot, "rect", "chariot-corps", { x: px(-285), y: py(70), width: 170 * K, height: 130 * K, rx: 6 });
			trait(this.chariot, px(-262), py(100), px(-138), py(100), "s-fin", 3);
			trait(this.chariot, px(-262), py(120), px(-138), py(120), "s-fin", 3);
			this.chariotVu = new Vu(this.chariot, false);
			this.chariotPlace = new Attribut(this.chariot, "transform");
			this.cable = forme(s, "path", "cable", { d: "M" + px(-115) + " " + py(135) + "C" + px(-92) + " " + py(135) + " " + px(-88) + " " + py(176) + " " + px(-60) + " " + py(176) });
			this.cableVu = new Vu(this.cable, false);
			this.quantite = [-1, 1].map(m => new Texte(c, "t26 gras c ombre", px(m * 355) - 70, py(372) - 17, 140, 34));
			/* bandeau du bas */
			const tuile = (i, nom) => {
				const x = 16 + i * 184, t = boite(c, "tuile", x, 716, 176, 132);
				etiquette(t, "t24 leg c", 0, 12, 174, 30, nom);
				return [new Texte(t, "t36 gras c", 0, 44, 174, 44), new Texte(t, "t24 leg c", 0, 90, 174, 30)];
			};
			this.tCarburant = tuile(0, "Carburant");
			this.tAutonomie = tuile(1, "Autonomie");
			this.tMasse = tuile(2, "Masse");
			this.tHuile = tuile(3, "Huile");

			const a = carte(r, 776, 0, 444, 556, "Alarmes en cours");
			this.alarmesVide = new Texte(a, "t28 gras c", 0, 236, 442, 40, "Aucune alarme");
			this.lignes = [0, 1, 2, 3, 4, 5].map(i => {
				const e = boite(a, "alarme", 14, 54 + i * 82, 414, 76), l = { e: e, etat: new Etat(e), vu: new Vu(e, false) };
				l.t = new Texte(e, "t28 gras g", 18, 4, 390, 36);
				l.s = new Texte(e, "t24 g", 18, 38, 392, 32);
				return l;
			});

			const b = carte(r, 776, 572, 444, 292, "Raccourcis");
			const bouton = (i, cle) => {
				const g = AU_SOL[cle];
				return { g: g, b: new Bouton(b, 14 + (i % 2) * 210, 54 + Math.floor(i / 2) * 76, 202, 68, "accueil-" + cle, "", () => T.commander(cle)) };
			};
			this.boutons = [bouton(0, "cabine"), bouton(1, "pilote"), bouton(2, "cales"), bouton(3, "parc")];
			new Bouton(b, 14, 54 + 2 * 76, 202, 68, "accueil-moteur", "Moteur", () => T.ouvrir(2));
			new Bouton(b, 224, 54 + 2 * 76, 202, 68, "accueil-perfs", "D\u00e9collage", () => T.ouvrir(7));
		}
		maj(V, n) {
			if (n % 2) { return; }
			const vol = V.sol < 0.5, e = etatFadec(V);
			this.situation.mettre(vol ? "EN VOL" : V.vsol > 0.5 ? "AU SOL, ROULAGE" : "AU SOL, \u00c0 L'ARR\u00caT", vol ? "cyan" : "blanc");
			this.moteur.mettre(V.feu > 0.5 ? (e === 3 ? "D\u00c9MARRAGE" : "MOTEUR EN MARCHE") : "MOTEUR ARR\u00caT\u00c9", V.feu > 0.5 ? (e === 3 ? "cyan" : "vert") : vol ? "rouge" : "blanc");
			this.helice.mettre(moteurTourne(V) ? "tourne" : "arret");
			this.ouvertures.forEach(o => {
				const x = AU_SOL[o.cle].pos(V), l = 5 + x * o.saillie;
				o.l.mettre(l.toFixed(0));
				o.x.mettre((o.cote < 0 ? o.bord - l : o.bord).toFixed(0));
				o.etat.mettre(x > 0.01 ? "ouvert" : "ferme");
			});
			const po = (t, cle) => { const g = AU_SOL[cle], x = g.pos(V); t.mettre(x > 0.995 ? g.mots[1] : x < 0.005 ? g.mots[0] : Math.round(100 * x) + " %", x > 0.005 ? "ambre" : "blanc"); };
			po(this.tCabine, "cabine"); po(this.tPilote, "pilote"); po(this.tCoffre, "coffre"); po(this.tIssue, "issue");
			const g = AU_SOL.capotG.pos(V), d = AU_SOL.capotD.pos(V);
			this.tCapots.mettre(g > 0.01 && d > 0.01 ? "OUVERTS" : g > 0.01 ? "GAUCHE OUVERT" : d > 0.01 ? "DROIT OUVERT" : "FERM\u00c9S", g > 0.01 || d > 0.01 ? "ambre" : "blanc");
			const cales = V.cales > 0.5 && !vol;
			this.tCales.mettre(cales ? "POS\u00c9ES" : "RETIR\u00c9ES", cales ? "ambre" : "blanc");
			this.tFrein.mettre(V.freinParc > 0.5 ? "SERR\u00c9" : "DESSERR\u00c9", V.freinParc > 0.5 ? "cyan" : "blanc");
			const ap = part(V.gpuApproche), ca = part(V.gpuCable), sous = V.parc > 0.5;
			this.tParc.mettre(sous ? "SOUS TENSION" : ca > 0.995 ? "BRANCH\u00c9" : ap > 0.005 ? (V.gpuDemande > 0.5 ? "ARRIVE" : "REPART") : "ABSENT", sous ? "cyan" : ap > 0.005 ? "ambre" : "blanc");
			this.chariotVu.mettre(ap > 0.005);
			this.chariotPlace.mettre("translate(" + Math.round(-36 * (1 - ap)) + " 0)");
			this.cableVu.mettre(ca > 0.5);
			this.roues.forEach(q => { const x = part(V[q.cle]); q.vu.mettre(x > 0.01); q.etat.mettre(x > 0.99 ? "sorti" : "transit"); q.cale.forEach(k => k.mettre(cales)); });
			const sorti = V.trainAv > 0.99 && V.trainG > 0.99 && V.trainD > 0.99, rentre = V.trainAv < 0.01 && V.trainG < 0.01 && V.trainD < 0.01;
			this.tTrain.mettre(sorti ? "SORTI" : rentre ? "RENTR\u00c9" : "EN MOUVEMENT", sorti ? "vert" : rentre ? "blanc" : "ambre");
			const i = borner(Math.round(V.volets), 0, 2);
			this.tVolets.mettre(NOMS_VOLETS[i] + "  " + Math.round(V.voletsAngle) + "\u00b0", i ? "cyan" : "blanc");
			this.volets.forEach(v => v.mettre(V.voletsAngle > 20 ? "ldg" : V.voletsAngle > 2 ? "to" : "up"));
			const K = 0.56, X = 380, Y = 92, ecartFort = Math.abs(V.gauche - V.droite) > ECART_MAX;
			[V.gauche, V.droite].forEach((q, k) => {
				const c = this.carburant[k], f = borner(q / RESERVOIR, 0, 1), x = 90 + 410 * f, a = 330 + 15 * f, b = 415 - 15 * f, m = c.m;
				c.d.mettre("M" + (X + K * m * 90).toFixed(0) + " " + (Y + K * 330).toFixed(0) + "L" + (X + K * m * x).toFixed(0) + " " + (Y + K * a).toFixed(0) + "L" + (X + K * m * x).toFixed(0) + " " + (Y + K * b).toFixed(0) + "L" + (X + K * m * 90).toFixed(0) + " " + (Y + K * 415).toFixed(0) + "Z");
				this.quantite[k].mettre(volume(q), "blanc");
			});
			const total = V.gauche + V.droite, a = autonomie(V);
			this.tCarburant[0].mettre(volume(total), ecartFort || Math.min(V.gauche, V.droite) < 9 ? "ambre" : "blanc");
			this.tCarburant[1].mettre("\u00e9cart " + volume(Math.abs(V.gauche - V.droite)));
			this.tAutonomie[0].mettre(heures(a), a >= 0 && a < 0.75 ? "ambre" : "blanc");
			this.tAutonomie[1].mettre(a >= 0 ? volume(V.debit) + "/h" : "moteur arr\u00eat\u00e9");
			const maxi = V.sol > 0.5 ? MASSES.roulage : MASSES.decollage;      /* meme limite que la page Masse */
			this.tMasse[0].mettre(masse(V.masse), V.masse > maxi ? "ambre" : "blanc");
			this.tMasse[1].mettre("maxi " + masse(maxi));
			this.tHuile[0].mettre(V.uHuile <= 1.05 ? "BON" : "- " + huile(V.uHuile), V.uHuile > 3 ? "rouge" : V.uHuile > 1.05 ? "ambre" : "vert");
			this.tHuile[1].mettre(V.uHuile <= 1.05 ? "niveau normal" : "\u00e0 compl\u00e9ter");

			const L = this.T.alarmes, trop = L.length > 6;
			this.lignes.forEach((l, k) => {
				const x = L[k];
				l.vu.mettre(!!x);
				if (!x) { return; }
				if (trop && k === 5) { l.etat.mettre("1"); l.t.mettre("ET " + (L.length - 5) + " AUTRES"); const al = L.slice(5).filter(a => a.n >= 2).length, me = L.length - 5 - al; l.s.mettre((al ? al + (al > 1 ? " alarmes" : " alarme") : "") + (al && me ? " et " : "") + (me ? me + (me > 1 ? " messages" : " message") : "")); return; }
				l.etat.mettre(String(x.n)); l.t.mettre(x.t); l.s.mettre(x.s);
			});
			this.alarmesVide.mettre(L.length ? "" : "Aucune alarme", "vert");
			const court = { "Porte de cabine": "cabine", "Porte pilote": "pilote" };
			this.boutons.forEach(q => { const oui = this.T.ouvert(q.g), refus = q.g.refus(V, !oui); q.b.mettre((oui ? q.g.fermer : q.g.ouvrir) + " " + (court[q.g.nom] || (q.g === AU_SOL.cales ? "cales" : "GPU")), refus ? "gris" : ""); });
		}
	}
	PageAccueil.cles = ["b0", "b1", "b2", "b3", "debit", "masse", "p4", "freinParc", "gpuDemande", "gpuApproche", "gpuCable", "capotGPos", "capotDPos", "bouchon", "volets", "voletsAngle", "trainAv", "trainG", "trainD"];

	/* ---------- 2. Moteur et FADEC ---------- */
	/* couleur de chaque valeur, avec les durees admises, comptees par les systemes [O 2.4 et 2.8] */
	function couleursMoteur(V) {
		const depart = etatFadec(V) === 3 || V.ng < 50, tourne = V.feu > 0.5 && V.ng > 50, q = {};
		q.couple = V.couple > 118 || V.trq103 >= 20 ? "rouge" : V.couple > 103 ? "ambre" : V.couple > 1 ? "vert" : "blanc";
		q.itt = depart ? (V.itt > 1000 || V.itt900 >= 5 || V.itt850 >= 20 ? "rouge" : V.itt > 850 ? "ambre" : V.itt >= 400 ? "vert" : "blanc") : (V.itt > 900 || V.itt850 >= 20 ? "rouge" : V.itt > 850 ? "ambre" : V.itt >= 400 ? "vert" : "blanc");
		q.ng = V.ng > 104.3 || V.ng104 >= 20 ? "rouge" : V.ng > 104 ? "ambre" : V.ng >= 90 ? "vert" : "blanc";
		q.regime = V.regime >= 2100 || V.np2030 >= 20 ? "rouge" : V.regime > 2030 ? "ambre" : V.regime >= 1905 && V.regime <= 1955 ? "vert" : "blanc";
		q.huileP = V.casHuileP > 2.5 ? "rouge" : !tourne ? "blanc" : V.huileP < 40 || V.huileP > 175 ? "rouge" : V.huileP < 100 || V.huileP > 135 ? "ambre" : "vert";
		q.huileT = V.casHuileT > 2.5 || V.huileT > 110 ? "rouge" : V.huileT > 104 || (tourne && V.huileT < 15) ? "ambre" : tourne ? "vert" : "blanc";
		return q;
	}
	LECTURES.trq103 = [PRE + "TRQ_T103", "number", 5];
	LECTURES.itt850 = [PRE + "ITT_T850", "number", 5];
	LECTURES.itt900 = [PRE + "ITT_T900", "number", 5];
	LECTURES.ng104 = [PRE + "NG_T104", "number", 5];
	LECTURES.np2030 = [PRE + "NP_T2030", "number", 5];

	class PageMoteur {
		constructor(r, T) {
			this.T = T;
			const jauge = (x, y, l, h, nom, unite, plages, grand) => {
				const c = carte(r, x, y, l, h, nom);
				etiquette(c, "t26 leg d", 20, 10, l - 42, 36, unite);
				return { v: new Texte(c, (grand ? "t72" : "t48") + " gras c", 0, grand ? 48 : 42, l - 2, grand ? 80 : 54), r: new Reglette(c, 22, h - 50, l - 46, plages) };
			};
			this.j = {
				couple: jauge(0, 0, 293, 190, "Couple", "%", JAUGES.couple, true), itt: jauge(309, 0, 293, 190, "ITT", "\u00b0C", JAUGES.itt, true),
				ng: jauge(618, 0, 293, 190, "Ng", "%", JAUGES.ng, true), regime: jauge(927, 0, 293, 190, "H\u00e9lice", "tr/min", JAUGES.helice, true),
				huileP: jauge(0, 206, 293, 154, "Huile", "psi", JAUGES.huileP), huileT: jauge(309, 206, 293, 154, "Huile", "\u00b0C", JAUGES.huileT), debit: jauge(618, 206, 293, 154, "D\u00e9bit", "", JAUGES.debit)
			};
			this.debitUnite = new Texte(this.j.debit.v.e.parentNode, "t26 leg d", 20, 10, 251, 36);
			const p = carte(r, 927, 206, 293, 154, "Protections");
			this.prot = [["protTrq", "Couple"], ["protNg", "Ng"], ["protNp", "R\u00e9gime"], ["protPas", "Pas"]].map((q, i) => ({ cle: q[0], e: new Etat(etiquette(p, "puce t24 gras c", 16 + (i % 2) * 132, 50 + Math.floor(i / 2) * 48, 126, 42, q[1])) }));

			const f = carte(r, 0, 376, 748, 488, "FADEC");
			this.etat = new Texte(f, "t40 gras g", 20, 48, 700, 52);
			this.voie = new Texte(f, "t26 gras d", 380, 10, 346, 36);
			/* chronologie : quatre etapes et le trait qui avance */
			this.rail = boite(f, "rail", 96, 148, 552, 6);
			this.fil = boite(this.rail, "plein rougeRay", 0, 0, 552, 6);
			this.filT = "";
			this.etapes = ["D\u00e9marreur", "Allumage", "Sortie du drapeau", "Ralenti"].map((nom, i) => {
				const x = 96 + i * 184, e = boite(f, "etape", x - 15, 136, 30, 30);
				etiquette(f, "t24 c leg", x - 98, 176, 196, 32, nom);
				const t = new Texte(f, "t32 gras c", x - 80, 208, 160, 42);
				etiquette(f, "t24 c leg", x - 98, 250, 196, 30, i ? "rep\u00e8re " + REPERES_DEMARRAGE[i] + " s" : "d\u00e9part");
				return { e: new Etat(e), t: t };
			});
			boite(f, "filet", 20, 296, 706, 2);
			const ligne = (i, nom) => { etiquette(f, "t26 leg g", 20, 306 + i * 44, 360, 44, nom); return new Texte(f, "t28 gras d", 330, 306 + i * 44, 396, 44); };
			this.sequences = ligne(0, "Essais de suite");
			this.attente = ligne(1, "Prochain d\u00e9marrage");
			this.cause = ligne(2, "Derni\u00e8re interruption");
			this.ventil = ligne(3, "Ventilation du moteur");

			const d = carte(r, 764, 376, 456, 488, "D\u00e9passements");
			this.nb = new Texte(d, "t26 gras d", 240, 10, 194, 36);
			etiquette(d, "t24 leg d", 150, 50, 170, 30, "maximum");
			etiquette(d, "t24 leg d", 324, 50, 110, 30, "dur\u00e9e");
			this.dep = [["Couple", "depTrq", v => dec(v, 0) + " %"], ["Ng", "depNg", v => dec(v, 1) + " %"], ["ITT", "depItt", v => milliers(v) + " \u00b0C"], ["H\u00e9lice", "depNp", v => milliers(v) + " tr"], ["Vitesse", "depVmo", v => dec(v, 0) + " kt"]].map((q, i) => {
				const y = 86 + i * 62;
				boite(d, "filet", 20, y, 414, 2);
				etiquette(d, "t28 g", 20, y + 6, 140, 52, q[0]);
				return { cle: q[1], f: q[2], m: new Texte(d, "t28 gras d", 130, y + 6, 190, 52), s: new Texte(d, "t28 gras d", 324, y + 6, 110, 52) };
			});
			new Bouton(d, 16, 408, 420, 64, "moteur-entretien", "Voir l'entretien", () => T.ouvrir(5));
		}
		maj(V, n) {
			const q = couleursMoteur(V), j = this.j, S = this.T;
			j.couple.v.mettre(dec(V.couple, 0), q.couple); j.couple.r.maj(V.couple);
			j.itt.v.mettre(milliers(V.itt), q.itt); j.itt.r.maj(V.itt);
			j.ng.v.mettre(dec(V.ng, 1), q.ng); j.ng.r.maj(V.ng);
			j.regime.v.mettre(milliers(5 * Math.round(V.regime / 5)), q.regime); j.regime.r.maj(V.regime);
			const D = S.demarrage, e = etatFadec(V), tourne = D.actif;
			if (tourne || n % 5 === 0) {
				const faits = D.t.filter(x => x !== null).length;
				this.etapes.forEach((k, i) => {
					const t = D.t[i];
					k.e.mettre(t !== null ? "fait" : tourne && i === faits ? "encours" : "attend");
					k.t.mettre(t === null ? (tourne && i === faits ? dec(V.demT, 0) + " s" : "-") : dec(t, 1) + " s", t !== null ? "blanc" : tourne && i === faits ? "cyan" : "gris");
				});
				let av = Math.max(0, faits - 1) / 3;
				if (tourne && faits > 0 && faits < 4) { av += borner((V.demT - D.t[faits - 1]) / (REPERES_DEMARRAGE[faits] - REPERES_DEMARRAGE[faits - 1]), 0, 0.95) / 3; }
				const s = "scale(" + (Math.round(av * 200) / 200) + ",1)";
				if (s !== this.filT) { this.filT = s; this.fil.style.transform = s; }
			}
			if (n % 2) { return; }
			j.huileP.v.mettre(dec(V.huileP, 0), q.huileP); j.huileP.r.maj(V.huileP);
			j.huileT.v.mettre(dec(V.huileT, 0), q.huileT); j.huileT.r.maj(V.huileT);
			j.debit.v.mettre(milliers(nVolume(V.debit)), "blanc"); j.debit.r.maj(V.debit);
			this.debitUnite.mettre(uniteVolume() + "/h");
			this.prot.forEach(k => k.e.mettre(V[k.cle] > 0.5 ? "actif" : "repos"));
			this.etat.mettre(ETATS_FADEC[e], COULEURS_FADEC[e]);
			this.voie.mettre(e === 0 ? "" : V.voie > 1.5 ? "Voie B aux commandes" : "Voie A aux commandes", "blanc");
			this.sequences.mettre(Math.round(V.demNb) + "", V.demNb >= 3 ? "ambre" : "blanc");
			const enMarche = V.feu > 0.5;
			this.attente.mettre(enMarche ? "moteur en marche" : V.attente > 0.5 ? "attendre " + chrono(V.attente) : e === 0 ? "hors tension" : "possible", enMarche || e === 0 ? "blanc" : V.attente > 0.5 ? "ambre" : "vert");
			const c = borner(Math.round(V.cause), 0, 5);
			this.cause.mettre(CAUSES[c], c ? "ambre" : "blanc");
			this.ventil.mettre(V.ventil > 0.5 ? "encore " + Math.ceil(V.ventil) + " s" : "arr\u00eat\u00e9e", V.ventil > 0.5 ? "cyan" : "blanc");
			const nb = Math.round(V.depNb);
			this.nb.mettre(nb ? nb + (nb > 1 ? " enregistr\u00e9s" : " enregistr\u00e9") : "aucun", nb ? "ambre" : "vert");
			this.dep.forEach(k => { const m = V[k.cle + "Max"], s = V[k.cle + "S"], oui = m > 0; k.m.mettre(oui ? k.f(m) : "-", oui ? "ambre" : "gris"); k.s.mettre(oui ? (s < 100 ? dec(s, 0) + " s" : chrono(s)) : "-", oui ? "ambre" : "gris"); });
		}
	}
	PageMoteur.cles = ["couple", "huileP", "huileT", "debit", "voie", "cause", "demNb", "ventil", "protNg", "protTrq", "protNp", "protPas", "trq103", "itt850", "itt900", "ng104", "np2030", "depNb", "depTrqMax", "depTrqS", "depNgMax", "depNgS", "depIttMax", "depIttS", "depNpMax", "depNpS", "depVmoMax", "depVmoS"];

	/* ---------- 3. Carburant et masse ---------- */
	class PageMasse {
		constructor(r, T) {
			this.T = T;
			this.choix = 0;
			/* carburant */
			const c = carte(r, 0, 0, 560, 250, "Carburant");
			this.cuves = [["Gauche", 20], ["Droite", 384]].map(q => {
				etiquette(c, "t24 leg c", q[1], 46, 154, 30, q[0]);
				const e = boite(c, "cuve", q[1], 78, 154, 100), p = boite(e, "plein", 0, 0, 150, 96);
				return { p: p, etat: new Etat(p), t: "", v: new Texte(e, "t36 gras c ombre", 0, 26, 150, 44) };
			});
			this.total = new Texte(c, "t48 gras c", 176, 74, 206, 56);
			this.ecart = new Texte(c, "t26 c", 176, 132, 206, 34);
			this.bas = [0, 1].map(i => { etiquette(c, "t26 leg g", 20 + i * 280, 194, 140, 40, ["Autonomie", "D\u00e9bit"][i]); return new Texte(c, "t28 gras d", 110 + i * 280, 194, 148, 40); });

			/* chargement : sieges et soutes */
			const s = carte(r, 0, 266, 560, 598, "Chargement");
			this.ordre = [7, 0, 1, 2, 3, 4, 5, 6];
			this.places = {};
			this.ordre.forEach(i => {
				const p = POSTES[i], rangee = i === 7 ? 0 : i === 6 ? 4 : 1 + Math.floor(i / 2), large = i >= 6;
				const e = boite(s, "place", large ? 20 : i % 2 ? 284 : 20, 52 + rangee * 72, large ? 516 : 252, 64);
				e.setAttribute("nom", "masse-poste-" + p.n);
				etiquette(e, "t24 leg g", 14, 0, 190, 60, p.nom);
				this.places[i] = { e: new Etat(e), v: new Texte(e, "t28 gras d", large ? 330 : 100, 0, large ? 166 : 136, 60) };
				toucher(e, () => { this.choix = i; this.peindre(); });
			});
			const b = (x, y, l, nom, texte, f) => new Bouton(s, x, y, l, 68, "masse-" + nom, texte, f);
			b(20, 426, 120, "moins", "-", () => this.ajouter(-1));
			this.valeur = new Texte(s, "t40 gras c", 146, 426, 268, 68);
			b(420, 426, 120, "plus", "+", () => this.ajouter(1));
			b(20, 508, 168, "vide", "Vide", () => this.fixer(0));
			this.adulte = b(196, 508, 168, "adulte", "", () => this.fixer(this.type()));
			b(372, 508, 168, "maxi", "Maxi", () => this.fixer(POSTES[this.choix].max));

			/* enveloppe du manuel */
			const g = carte(r, 576, 0, 644, 560, "Centrage, en % de la corde"), GX = 92, GY = 56, GL = 528, GH = 440;
			const M0 = 4400, M1 = 7800, C0 = 12, C1 = 38, px = v => GX + GL * (v - C0) / (C1 - C0), py = m => GY + GH * (M1 - m) / (M1 - M0);
			this.px = px; this.py = py;
			const d = dessin(g, 0, 0, 642, 558);
			for (let v = 14; v <= 36; v += 4) { trait(d, px(v), GY, px(v), GY + GH, "s-grille", 2); etiquette(g, "t24 leg c", px(v) - 40, GY + GH + 6, 80, 30, String(v)); }
			(kg() ? [2000, 2500, 3000, 3500] : [4500, 5500, 6500, 7500]).forEach(v => { const m = kg() ? v / KILO : v; if (m > M1) { return; } trait(d, GX, py(m), GX + GL, py(m), "s-grille", 2); etiquette(g, "t24 leg d", 0, py(m) - 16, GX - 10, 32, milliers(v)); });
			const pts = l => l.map(q => px(q[1]).toFixed(1) + " " + py(q[0]).toFixed(1));
			const poly = pts([[M0, 14]].concat(CENTRAGE_AVANT)).concat(pts(CENTRAGE_ARRIERE.slice().reverse().concat([[M0, 35.5]])));
			forme(d, "path", "enveloppe", { d: "M" + poly.join("L") + "Z" });
			/* les trois masses limites */
			[[MASSES.decollage, "MTOW"], [MASSES.atterrissage, "MLW"], [MASSES.sansCarburant, "MZFW"]].forEach(q => {
				trait(d, GX, py(q[0]), GX + GL, py(q[0]), "s-limite", 2);
				etiquette(g, "t24 leg g", GX + 8, py(q[0]) + 2, 90, 30, q[1]);
			});
			this.trajet = new Attribut(forme(d, "path", "trajet", { d: "M0 0" }), "d");
			this.pSans = new Attribut(forme(d, "circle", "point-vide", { cx: 0, cy: 0, r: 9 }), "transform");
			const pt = forme(d, "circle", "point", { cx: 0, cy: 0, r: 12 });
			this.pTotal = new Attribut(pt, "transform");
			this.pEtat = new Etat(pt);

			const t = carte(r, 576, 576, 644, 288);
			this.verdict = new Texte(t, "t32 gras c verdict", 16, 14, 610, 52);
			const lig = (i, nom) => { const x = 20 + (i % 2) * 314, y = 76 + Math.floor(i / 2) * 50; etiquette(t, "t26 leg g", x, y, 180, 50, nom); return new Texte(t, "t28 gras d", x + 120, y, 168, 50); };
			this.lignes = [lig(0, "Avion vide"), lig(1, "Masse totale"), lig(2, "Charge"), lig(3, "Centrage"), lig(6, "Carburant"), lig(7, "Marge"), lig(4, "Sans carburant"), lig(5, "R\u00e9servoirs vides")];
		}
		refus() { return refusSol(this.T.V); }
		/* charge courante du poste choisi : un adulte de 187 lb, ou un sac */
		type() { return this.choix < 6 ? 187 : kg() ? 25 / KILO : 50; }
		fixer(lb) {
			const p = POSTES[this.choix], r = this.refus();
			if (r) { this.T.dire(r, "refus"); return; }
			const w = borner(lb, 0, p.max);
			this.T.lecteur.poser("s" + p.n, w);
			ecrire("PAYLOAD STATION WEIGHT:" + p.n, "pounds", w);
			this.peindre();
			if (lb > p.max + 0.01) { this.T.dire(p.nom + " : " + masse(p.max) + " au plus.", "refus"); }
		}
		/* pas de 10 lb ou de 5 kg, sur des valeurs rondes */
		ajouter(sens) {
			const p = POSTES[this.choix], u = kg() ? KILO : 1, a = kg() ? 5 : 10, x = this.T.V["s" + p.n] * u;
			this.fixer((sens > 0 ? (Math.floor(x / a + 0.001) + 1) * a : (Math.ceil(x / a - 0.001) - 1) * a) / u);
		}
		peindre() {
			const V = this.T.V;
			this.ordre.forEach(i => { const w = V["s" + (i + 1)], q = this.places[i]; q.e.mettre(i === this.choix ? "choisi" : w > 0.5 ? "charge" : "vide"); q.v.mettre(w > 0.5 ? masse(w) : "vide", w > 0.5 ? "blanc" : "gris"); });
			this.valeur.mettre(masse(V["s" + (this.choix + 1)]), "blanc");
			this.adulte.mettre(this.choix < 6 ? "1 adulte" : masse(this.type()), "");
		}
		maj(V, n) {
			if (n % 2) { return; }
			const C = chargement(V), sol = V.sol > 0.5, L = limites(C, sol), ecartG = Math.abs(V.gauche - V.droite), a = autonomie(V);
			[V.gauche, V.droite].forEach((q, i) => {
				const c = this.cuves[i], h = Math.round(96 * borner(q / RESERVOIR, 0, 1)), t = "translate3d(0," + (96 - h) + "px,0)";
				if (t !== c.t) { c.t = t; c.p.style.transform = t; }
				c.etat.mettre(q < 9 ? "ambre" : "bleu");
				c.v.mettre(volume(q), "blanc");
			});
			this.total.mettre(volume(V.gauche + V.droite), "blanc");
			this.ecart.mettre("\u00e9cart " + volume(ecartG), ecartG > ECART_MAX ? "ambre" : "leg");
			this.bas[0].mettre(heures(a), a >= 0 && a < 0.75 ? "ambre" : "blanc");
			this.bas[1].mettre(volume(V.debit) + "/h", "blanc");
			this.peindre();
			const tr = (g, m) => "translate(" + this.px(borner(g, 12, 38)).toFixed(1) + " " + this.py(borner(m, 4400, 7800)).toFixed(1) + ")";
			this.pTotal.mettre(tr(C.cg, C.total));
			this.pSans.mettre(tr(C.cgSans, C.sans));
			this.trajet.mettre("M" + this.px(borner(C.cg, 12, 38)).toFixed(1) + " " + this.py(borner(C.total, 4400, 7800)).toFixed(1) + "L" + this.px(borner(C.cgSans, 12, 38)).toFixed(1) + " " + this.py(borner(C.sans, 4400, 7800)).toFixed(1));
			this.pEtat.mettre(L.length ? "hors" : "bon");
			this.verdict.mettre(L.length ? L[0] : "Dans les limites du manuel", L.length ? "rouge" : "vert");
			const q = this.lignes, marge = (sol ? MASSES.roulage : MASSES.decollage) - C.total;      /* meme limite que le verdict */
			q[0].mettre(masse(VIDE.masse), "blanc"); q[1].mettre(masse(C.total), C.total > (sol ? MASSES.roulage : MASSES.decollage) ? "ambre" : "blanc");
			q[2].mettre(masse(C.charge), "blanc"); q[3].mettre(dec(C.cg, 1) + " %", "blanc");
			q[4].mettre(masse(C.carburant), "blanc"); q[5].mettre(masse(marge), marge < 0 ? "ambre" : "blanc");
			q[6].mettre(masse(C.sans), C.sans > MASSES.sansCarburant ? "ambre" : "blanc"); q[7].mettre(dec(C.cgSans, 1) + " %", "blanc");
		}
	}
	PageMasse.cles = ["debit", "masse", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8"];

	/* ---------- 4. Au sol ---------- */
	class PageSol {
		constructor(r, T) {
			this.T = T;
			const b = boite(r, "carte", 0, 0, 1220, 76);
			this.bandeau = new Texte(b, "t28 gras g", 24, 0, 880, 72);
			new Bouton(b, 954, 6, 254, 60, "sol-fermer", "Tout fermer", () => this.toutFermer());
			this.liste = ["cabine", "pilote", "coffre", "issue", "capotG", "capotD", "cales", "parc", "oxygene"].map((cle, i) => {
				const g = AU_SOL[cle], c = carte(r, (i % 3) * 412, 92 + Math.floor(i / 3) * 260, 396, 252);
				etiquette(c, "t30 gras g", 20, 12, 354, 44, g.nom);
				return {
					cle: cle, g: g, etat: new Texte(c, "t28 gras g", 20, 58, 354, 40), barre: new Barre(c, 20, 106, 352, 10),
					raison: new Texte(c, "t24 leg g", 20, 126, 354, 32), b: new Bouton(c, 16, 168, 360, 68, "sol-" + cle, "", () => T.commander(cle))
				};
			});
		}
		toutFermer() {
			const V = this.T.V;
			let n = 0, refus = "";
			["cabine", "pilote", "coffre", "issue", "capotG", "capotD", "oxygene"].forEach(cle => {
				const g = AU_SOL[cle];
				if (g.pos(V) < 0.005 && !this.T.ouvert(g)) { return; }
				const r = g.refus(V, false);
				if (r) { refus = g.nom + " : " + r.charAt(0).toLowerCase() + r.slice(1); return; }
				this.T.agir(cle, false);
				n++;
			});
			this.T.dire(refus || (n ? "Fermeture demand\u00e9e." : "Tout est d\u00e9j\u00e0 ferm\u00e9."), refus ? "refus" : "bon");
		}
		maj(V, n) {
			if (n % 2) { return; }
			const r = refusSol(V) || refusHelice(V);
			this.bandeau.mettre(r || "Avion au sol, moteur arr\u00eat\u00e9 : tout est permis.", r ? "ambre" : "vert");
			this.liste.forEach(q => {
				const g = q.g, x = g.pos(V), oui = this.T.ouvert(g), refus = g.refus(V, !oui);
				let mot = x > 0.995 ? g.mots[1] : x < 0.005 ? g.mots[0] : "EN MOUVEMENT  " + Math.round(100 * x) + " %", c = x > 0.995 ? "ambre" : x < 0.005 ? "blanc" : "cyan", aide = "";
				if (q.cle === "parc") {
					const ap = part(V.gpuApproche);
					if (V.parc > 0.5) { mot = "SOUS TENSION"; c = "cyan"; }
					else if (x > 0.005 && x < 0.995) { mot = !oui ? "D\u00c9PART DU CHARIOT" : ap < 1 ? "LE CHARIOT ARRIVE" : "BRANCHEMENT"; }
				}
				q.etat.mettre(mot, c);
				q.barre.maj(100 * x, c === "blanc" ? "gris" : c);
				if (refus) { aide = V.sol < 0.5 ? "Impossible en vol" : V.vsol > 0.5 ? "Avion en mouvement" : V.feu > 0.5 ? "Moteur en marche" : demarreur(V) ? "Le d\u00e9marreur tourne" : V.np > 10 ? "L'h\u00e9lice tourne encore" : q.cle === "capotG" ? "Bouchon d'huile \u00e0 remettre" : "Groupe du simulateur branch\u00e9"; }
				q.raison.mettre(aide, "ambre");
				q.b.mettre(oui ? g.fermer : g.ouvrir, refus ? "gris" : "");
			});
		}
	}
	PageSol.cles = ["b0", "b1", "b2", "b3", "p4", "gpuDemande", "gpuApproche", "gpuCable", "capotGPos", "capotDPos", "bouchon", "oxygene", "oxygenePos"];

	/* ---------- 5. Entretien ---------- */
	class PageEntretien {
		constructor(r, T) {
			this.T = T;
			const c = carte(r, 0, 0, 760, 864, "Usure des pi\u00e8ces");
			this.lignes = PIECES.map((p, i) => {
				const y = 54 + i * 73;
				if (i) { boite(c, "filet", 20, y - 3, 718, 2); }
				etiquette(c, "t26 g", 20, y, 300, 67, p.nom);
				const k = p.u ? 1 : p.cles.length, l = (148 - (k - 1) * 8) / k;
				return {
					p: p, barres: Array.apply(null, Array(k)).map((x, j) => new Barre(c, 322 + j * (l + 8), y + 28, l, 12)), v: new Texte(c, "t26 gras d", 472, y, 136, 67),
					b: new Bouton(c, 616, y + 4, 128, 58, "entretien-" + p.n, p.bouton, () => T.demander(p.n))
				};
			});
			this.freins = new Texte(c, "t24 leg d", 160, 54 + 2 * 73, 150, 67);
			const h = carte(r, 776, 0, 444, 262, "Heures et cycles");
			this.h = ["Heures de vol", "Heures moteur", "D\u00e9marrages", "Atterrissages", "dont durs"].map((nom, i) => { etiquette(h, "t26 leg g", 20, 48 + i * 41, 250, 41, nom); return new Texte(h, "t28 gras d", 230, 48 + i * 41, 192, 41); });

			const v = carte(r, 776, 278, 444, 150, "\u00c0 pr\u00e9voir");
			this.nombre = new Texte(v, "t26 gras d", 160, 10, 262, 36);
			this.prevoir = [0, 1].map(i => ({ n: new Texte(v, "t26 g", 20, 48 + i * 46, 300, 46), v: new Texte(v, "t26 gras d", 262, 48 + i * 46, 160, 46) }));

			const u = carte(r, 776, 444, 444, 166, "Usure");
			this.actif = new Bouton(u, 226, 10, 202, 60, "entretien-actif", "", () => { const x = T.V.usure > 0.5 ? 0 : 1; T.ecrireTab("U_ACTIF", "usure", x); });
			this.vit = [1, 5, 20, 100].map((x, i) => ({ x: x, b: new Bouton(u, 16 + i * 104, 86, 100, 62, "entretien-vitesse-" + x, "\u00d7 " + x, () => { T.ecrireTab("U_VITESSE", "vitesse", x); }) }));

			const z = carte(r, 776, 626, 444, 238);
			const gros = (y, nom, texte, n, titre, detail) => new Bouton(z, 16, y, 410, 64, "entretien-" + nom, texte, () => T.confirmer(titre, detail, () => T.demander(n)));
			gros(14, "12", "Effacer les d\u00e9passements", 12, "Effacer les d\u00e9passements ?", "Les valeurs enregistr\u00e9es seront perdues.\n\u00c0 faire apr\u00e8s la visite du moteur.");
			gros(86, "13", "Remettre l'avion \u00e0 neuf", 13, "Remettre l'avion \u00e0 neuf ?", "Toutes les pi\u00e8ces reviennent \u00e0 neuf.\nLes heures et les cycles sont gard\u00e9s.");
			gros(158, "99", "Tout remettre \u00e0 z\u00e9ro", 99, "Tout remettre \u00e0 z\u00e9ro ?", "Pi\u00e8ces, heures, cycles et d\u00e9passements repartent de z\u00e9ro.");
		}
		maj(V, n) {
			if (n % 5) { return; }
			const attend = this.T.travail > 0, L = [];
			this.lignes.forEach(q => {
				const p = q.p, u = usureDe(p, V), vals = p.u ? [u] : p.cles.map(c => V[c]);
				q.barres.forEach((b, i) => b.maj(vals[i], couleurUsure(vals[i])));
				q.v.mettre(p.d ? p.d(V) : Math.round(u) + " %", couleurUsure(u));
				q.b.etat.mettre(attend && this.T.travail !== p.n ? "gris" : attend ? "choisi" : u >= USURE_PREVOIR ? "appel" : "");
				L.push({ nom: p.nom.replace(/ {2}.*$/, "").replace(", 100 h", ""), u: u, d: p.d ? p.d(V) : Math.round(u) + " %" });
			});
			L.sort((a, b) => b.u - a.u);
			const nb = L.filter(x => x.u >= USURE_PREVOIR).length;
			this.nombre.mettre(nb ? nb + (nb > 1 ? " travaux" : " travail") : "rien d'urgent", nb ? couleurUsure(L[0].u) : "vert");
			this.freins.mettre(Math.round(V.freinG) + " / " + Math.round(V.freinD) + " \u00b0C");
			this.prevoir.forEach((q, i) => { q.n.mettre(L[i].nom, "blanc"); q.v.mettre(L[i].d, couleurUsure(L[i].u)); });
			this.h[0].mettre(compteur(V.hCell), "blanc"); this.h[1].mettre(compteur(V.hMot), "blanc");
			this.h[2].mettre(milliers(V.departs), "blanc"); this.h[3].mettre(milliers(V.atter), "blanc"); this.h[4].mettre(milliers(V.durs), V.durs > 0.5 ? "ambre" : "blanc");
			const actif = V.usure > 0.5, vit = V.vitesse > 0.5 ? Math.round(V.vitesse) : 1;
			this.actif.mettre(actif ? "ACTIVE" : "ARR\u00caT\u00c9E", actif ? "choisi" : "");
			this.vit.forEach(q => q.b.etat.mettre(q.x === vit ? "choisi" : actif ? "" : "gris"));
		}
	}
	PageEntretien.cles = ["usure", "vitesse", "hCell", "hMot", "departs", "atter", "durs", "uPneuN", "uPneuG", "uPneuD", "uFreinG", "uFreinD", "uBatt", "uDemar", "uBougies", "uFiltre", "uHydrau", "uCompr", "uChaud", "uHelice", "freinG", "freinD"];

	/* ---------- 6. Vibrations et efforts ---------- */
	class PageVibrations {
		constructor(r, T) {
			this.T = T;
			const a = carte(r, 0, 0, 396, 330, "Niveau dans le poste");
			this.niveau = new Texte(a, "t96 gras c", 0, 62, 394, 108);
			this.mot = new Texte(a, "t32 gras c", 0, 176, 394, 44);
			this.barre = new Barre(a, 24, 238, 344, 16);
			etiquette(a, "t24 leg g", 24, 262, 100, 30, "0"); etiquette(a, "t24 leg d", 268, 262, 100, 30, "100");

			const b = carte(r, 412, 0, 396, 330, "D'o\u00f9 viennent-elles ?");
			this.parts = [["H\u00e9lice", "vibHelice"], ["Pales", "vibPales"], ["R\u00e9sonance", "vibReson"], ["D\u00e9crochage", "vibDecro"], ["Roulage", "vibSol"]].map((q, i) => {
				const y = 54 + i * 53;
				etiquette(b, "t26 g", 20, y, 150, 48, q[0]);
				return { cle: q[1], b: new Barre(b, 172, y + 18, 138, 12), v: new Texte(b, "t28 gras d", 316, y, 58, 48) };
			});

			const c = carte(r, 824, 0, 396, 330, "Efforts aux commandes");
			this.efforts = [["Profondeur", "effProf", 60, "pousser", "tirer"], ["Gauchissement", "effGauch", 40, "gauche", "droite"], ["Direction", "effDir", 150, "gauche", "droite"]].map((q, i) => {
				const y = 50 + i * 92;
				etiquette(c, "t26 g", 20, y, 200, 36, q[0]);
				const f = boite(c, "rail", 20, y + 42, 352, 14), p = boite(f, "plein", 176, 0, 176, 14);
				boite(c, "repere", 195, y + 36, 2, 26);
				return { cle: q[1], max: q[2], mots: [q[3], q[4]], p: p, t: "", v: new Texte(c, "t28 gras d", 170, y, 202, 36) };
			});

			const g = carte(r, 0, 346, 1220, 300, "60 derni\u00e8res secondes"), GX = 70, GY = 52, GL = 1126, GH = 200;
			const d = dessin(g, 0, 0, 1218, 298);
			[0, 50, 100].forEach(v => { const y = GY + GH * (1 - v / 100); trait(d, GX, y, GX + GL, y, "s-grille", 2); etiquette(g, "t24 leg d", 0, y - 16, GX - 12, 32, String(v)); });
			["- 60 s", "- 45 s", "- 30 s", "- 15 s", "maintenant"].forEach((t, i) => etiquette(g, "t24 leg " + (i === 0 ? "g" : i === 4 ? "d" : "c"), i === 0 ? GX : i === 4 ? GX + GL - 160 : GX + GL * i / 4 - 80, GY + GH + 6, 160, 32, t));
			this.aire = new Attribut(forme(d, "path", "aire", { d: "M0 0" }), "d");
			this.courbe = new Attribut(forme(d, "path", "courbe", { d: "M0 0" }), "d");
			this.g = { x: GX, y: GY, l: GL, h: GH };
			this.version = -1;

			const m = carte(r, 0, 662, 1220, 202, "R\u00e9gime de l'h\u00e9lice");
			const col = (i, nom) => { etiquette(m, "t24 leg c", 20 + i * 296, 54, 280, 30, nom); return new Texte(m, "t36 gras c", 20 + i * 296, 84, 280, 46); };
			this.regime = col(0, "R\u00e9gime actuel");
			this.hz = col(1, "Fr\u00e9quence principale");
			this.plage = col(2, "R\u00e9sonance rencontr\u00e9e");
			this.conseil = col(3, "R\u00e9gime conseill\u00e9");
			this.phrase = new Texte(m, "t26 c", 20, 142, 1178, 44);
		}
		maj(V, n) {
			const H = this.T.vibrations, v = borner(V.vib, 0, 100);
			if (n % 2 === 0) {
				const c = v >= 60 ? "rouge" : v >= 30 ? "ambre" : "vert";
				this.niveau.mettre(String(Math.round(v)), c === "vert" ? "blanc" : c);
				this.mot.mettre(v >= 60 ? "FORTES" : v >= 30 ? "SENSIBLES" : v >= 1 ? "NORMALES" : "AUCUNE", c);
				this.barre.maj(v, c);
				this.parts.forEach(q => { const x = V[q.cle]; q.b.maj(x, x >= 60 ? "rouge" : x >= 30 ? "ambre" : "blanc"); q.v.mettre(String(Math.round(x)), x >= 1 ? "blanc" : "gris"); });
			}
			this.efforts.forEach(q => {
				const x = V[q.cle], f = Math.round(100 * borner(x / q.max, -1, 1)) / 100, t = f < 0 ? "translate3d(" + (176 * f).toFixed(0) + "px,0,0) scale(" + -f + ",1)" : "scale(" + f + ",1)";
				if (t !== q.t) { q.t = t; q.p.style.transform = t; }
				if (n % 2 === 0) { const w = Math.round(nMasse(Math.abs(x))); q.v.mettre(w ? q.mots[x < 0 ? 0 : 1] + "  " + w + " " + uniteMasse() : "aucun", w ? "blanc" : "gris"); }
			});
			if (H.version !== this.version) {
				this.version = H.version;
				const g = this.g, p = H.pts, m = p.length;
				if (m > 1) {
					let s = "";
					for (let i = 0; i < m; i++) { s += (i ? "L" : "M") + (g.x + g.l * (1 - (m - 1 - i) / 120)).toFixed(1) + " " + (g.y + g.h * (1 - p[i] / 100)).toFixed(1); }
					this.courbe.mettre(s);
					this.aire.mettre(s + "L" + (g.x + g.l) + " " + (g.y + g.h) + "L" + (g.x + g.l * (1 - (m - 1) / 120)).toFixed(1) + " " + (g.y + g.h) + "Z");
				}
			}
			if (n % 5) { return; }
			const P = H.plage(), tr = Math.round(V.regime), tourne = tr > 50, dedans = P && tourne && tr >= P.a && tr <= P.b && V.vibReson >= 5, vol = V.sol < 0.5;
			this.regime.mettre(tourne ? milliers(5 * Math.round(tr / 5)) + " tr/min" : "arr\u00eat\u00e9e", dedans ? "ambre" : "blanc");
			this.hz.mettre(V.vibHz > 0.05 ? dec(V.vibHz, 1) + " Hz" : "- -", "blanc");
			this.plage.mettre(P ? milliers(P.a) + " \u00e0 " + milliers(P.b) : "aucune", P ? "ambre" : "blanc");
			/* en vol, le FADEC tient 1 925 tr/min : plage verte de 1 905 a 1 955 [O 2.8.7] */
			this.conseil.mettre(vol ? "1 905 \u00e0 1 955" : P ? (dedans && tr < (P.a + P.b) / 2 ? "moins de " + milliers(P.a) : "plus de " + milliers(P.b)) : "libre", "vert");
			this.phrase.mettre(dedans ? "Le montage du moteur r\u00e9sonne \u00e0 ce r\u00e9gime : ne vous y attardez pas." : vol ? "En vol, le FADEC garde l'h\u00e9lice \u00e0 1 925 tr/min." : P ? "Traversez la plage de r\u00e9sonance sans vous y arr\u00eater." : tourne ? "Aucune r\u00e9sonance rencontr\u00e9e depuis l'allumage de la tablette." : "H\u00e9lice arr\u00eat\u00e9e.", dedans ? "ambre" : "leg");
		}
	}
	PageVibrations.cles = ["vibHelice", "vibPales", "vibDecro", "vibSol", "vibHz", "effProf", "effGauch", "effDir"];

	/* ---------- 7. Performances ---------- */
	class PagePerfs {
		constructor(r, T) {
			this.T = T;
			this.choix = { masse: null, alt: null, temp: null, separateur: null };   /* null : valeur du moment */
			this.vent = 0;
			this.piste = 0;
			this.cle = "";
			const c = carte(r, 0, 0, 1220, 282, "Conditions");
			new Bouton(c, 862, 8, 342, 56, "perfs-moment", "Valeurs du moment", () => { this.choix = { masse: null, alt: null, temp: null, separateur: null }; this.mesurerVent(); });
			const reglage = (i, nom, cle, plus) => {
				const x = 16 + i * 298;
				etiquette(c, "t26 leg c", x, 70, 290, 34, nom);
				const v = new Texte(c, "t40 gras c", x, 104, 290, 50), s = new Texte(c, "t24 c", x, 152, 290, 32);
				if (plus) { new Bouton(c, x + 6, 194, 134, 70, "perfs-" + cle + "-moins", "-", () => plus(-1)); new Bouton(c, x + 148, 194, 134, 70, "perfs-" + cle + "-plus", "+", () => plus(1)); }
				return { v: v, s: s };
			};
			this.rMasse = reglage(0, "Masse", "masse", s => { const u = kg() ? KILO : 1, a = kg() ? 50 : 100, x = this.valeurs().masse * u; this.choix.masse = borner((s > 0 ? Math.floor(x / a + 0.001) + 1 : Math.ceil(x / a - 0.001) - 1) * a / u, 4800, 7650); });
			this.rAlt = reglage(1, "Altitude-pression", "altitude", s => { const x = this.valeurs().alt; this.choix.alt = borner((s > 0 ? Math.floor(x / 500 + 0.001) + 1 : Math.ceil(x / 500 - 0.001) - 1) * 500, -1000, 10000); });
			this.rTemp = reglage(2, "Temp\u00e9rature", "temperature", s => { this.choix.temp = borner(Math.round(this.valeurs().temp) + s, -50, 55); });
			this.rVent = reglage(3, "Vent dans l'axe", "vent", s => { this.vent = borner((s > 0 ? Math.floor(this.vent / 5 + 0.001) + 1 : Math.ceil(this.vent / 5 - 0.001) - 1) * 5, -10, 30); });

			this.bPiste = new Bouton(r, 0, 298, 602, 68, "perfs-piste", "", () => { this.piste = (this.piste + 1) % PISTES.length; });
			this.bSep = new Bouton(r, 618, 298, 602, 68, "perfs-separateur", "", () => { this.choix.separateur = !this.valeurs().separateur; });

			const bloc = (i, titre, lignes) => {
				const b = carte(r, i * 412, 382, 396, 406);
				etiquette(b, "t30 gras g", 20, 12, 354, 40, titre);
				/* deux calques : les valeurs, ou la raison pour laquelle le tableau ne repond pas */
				const f = boite(b, "", 0, 0, 392, 402), w = boite(b, "", 0, 0, 392, 402);
				etiquette(w, "t24 leg c multi", 40, 260, 312, 80, "R\u00e9glez les valeurs plus haut.");
				return { f: new Vu(f), w: new Vu(w, false), refus: new Texte(w, "t28 gras c refus", 40, 150, 312, 90), l: lignes.map((nom, k) => { const y = 62 + k * 56; boite(f, "filet", 20, y, 354, 2); etiquette(f, "t26 leg g", 20, y + 2, 200, 54, nom); return new Texte(f, "t32 gras d", 170, y + 2, 204, 54); }) };
			};
			this.dec = bloc(0, "D\u00e9collage", ["Rotation", "\u00c0 15 m", "Roulage", "Passage 15 m", "Couple au l\u00e2cher"]);
			this.mon = bloc(1, "Mont\u00e9e", ["Vitesse", "Taux", "Pour 1 000 ft", "Couple"]);
			this.att = bloc(2, "Atterrissage", ["Approche", "Toucher", "Roulage", "Passage 15 m", "D\u00e9crochage"]);
			const p = boite(r, "carte", 0, 804, 1220, 60);
			this.source = new Texte(p, "t24 leg c", 10, 0, 1196, 56);
		}
		demarrer() { this.mesurerVent(); }
		/* composante du vent dans l'axe de l'avion, au sol seulement */
		mesurerVent() { const V = this.T.V; this.vent = V.sol > 0.5 ? borner(Math.round(V.vent * Math.cos((V.ventDe - V.capVrai) * Math.PI / 180)), -10, 30) : 0; }
		valeurs() {
			const V = this.T.V, c = this.choix;
			return { masse: c.masse === null ? V.masse : c.masse, alt: c.alt === null ? V.altP : c.alt, temp: c.temp === null ? V.air : c.temp, vent: this.vent, piste: this.piste, separateur: c.separateur === null ? V.separateur > 0.5 : c.separateur };
		}
		maj(V, n) {
			if (n % 2) { return; }
			const C = this.valeurs(), c = this.choix;
			/* recalcul seulement si une condition a change de facon visible */
			const cle = [Math.round(C.masse / 5), Math.round(C.alt / 20), Math.round(C.temp * 2), C.vent, C.piste, C.separateur, U.code, c.masse === null, c.alt === null, c.temp === null].join("/");
			if (cle === this.cle) { return; }
			this.cle = cle;
			const P = performances(C), e = Math.round(P.ecartIsa), dit = x => x === null ? ["du moment", "leg"] : ["choisie", "cyan"];
			this.rMasse.v.mettre(masse(C.masse), "blanc"); this.rMasse.s.mettre(dit(c.masse)[0], dit(c.masse)[1]);
			this.rAlt.v.mettre(milliers(10 * Math.round(C.alt / 10)) + " ft", "blanc"); this.rAlt.s.mettre(dit(c.alt)[0], dit(c.alt)[1]);
			this.rTemp.v.mettre(Math.round(C.temp) + " \u00b0C", "blanc"); this.rTemp.s.mettre((c.temp === null ? "du moment" : "choisie") + ", ISA " + (e < 0 ? "- " : "+ ") + Math.abs(e), dit(c.temp)[1]);
			this.rVent.v.mettre(Math.abs(C.vent) + " kt", "blanc"); this.rVent.s.mettre(C.vent > 0 ? "de face" : C.vent < 0 ? "arri\u00e8re" : "nul", C.vent < 0 ? "ambre" : "leg");
			this.bPiste.mettre("Piste : " + PISTES[C.piste][0].toLowerCase(), C.piste ? "choisi" : "");
			this.bSep.mettre("S\u00e9parateur d'inertie : " + (C.separateur ? "marche" : "arr\u00eat"), C.separateur ? "choisi" : "");
			const remplir = (b, R, v) => { b.f.mettre(!R.refus); b.w.mettre(!!R.refus); if (R.refus) { b.refus.mettre(R.refus, "ambre"); return; } const t = v(R); b.l.forEach((l, i) => l.mettre(t[i], "blanc")); };
			remplir(this.dec, P.decollage, R => [R.vr + " kt", R.v50 + " kt", distance(R.roulage), distance(R.d50), Math.round(R.trq) + " %"]);
			remplir(this.mon, P.montee, R => ["124 kt", milliers(10 * Math.round(R.vz / 10)) + " ft/min", chrono(Math.round(60000 / R.vz)) + " min", "100 %"]);
			remplir(this.att, P.atterrissage, R => [R.vapp + " kt", R.vtoucher + " kt", distance(R.roulage), distance(R.d50), R.vs + " kt"]);
			this.source.mettre("Manuel du TBM 960, tableaux 5.9, 5.10.1 et 5.14, piste plate, freinage maximal sans inversion. Simulation seulement.");
		}
	}
	PagePerfs.cles = ["masse", "altP", "air", "vent", "ventDe", "capVrai", "separateur"];

	/* ---------- 8. Reglages ---------- */
	class PageReglages {
		constructor(r, T) {
			this.T = T;
			const c = carte(r, 0, 0, 1220, 238, "Luminosit\u00e9");
			this.lum = new Texte(c, "t40 gras c", 500, 14, 220, 52);
			new Bouton(c, 20, 92, 130, 116, "reglages-lum-moins", "-", () => this.regler(this.valeur() - 10));
			new Bouton(c, 1066, 92, 130, 116, "reglages-lum-plus", "+", () => this.regler(this.valeur() + 10));
			this.crans = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((i, k) => { const e = boite(c, "cran", 168 + k * 88, 92, 80, 116); e.setAttribute("nom", "reglages-lum-" + i * 10); toucher(e, () => this.regler(i * 10)); return new Etat(e); });

			const u = carte(r, 0, 254, 1220, 262, "Unit\u00e9s");
			this.u = [["Masses et efforts", 1, "Livres (lb)", "Kilos (kg)"], ["Carburant", 2, "Gallons (gal)", "Litres (L)"], ["Distances", 4, "Pieds (ft)", "M\u00e8tres (m)"]].map((q, i) => {
				const x = 20 + i * 400;
				etiquette(u, "t26 leg c", x, 54, 376, 36, q[0]);
				return { bit: q[1], b: [0, 1].map(k => new Bouton(u, x, 98 + k * 76, 376, 68, "reglages-unite-" + q[1] + "-" + k, q[2 + k], () => T.unites(q[1], k))) };
			});

			const a = carte(r, 0, 532, 602, 170, "Tablette");
			new Bouton(a, 20, 60, 274, 86, "reglages-ranger", "Ranger", () => T.ranger());
			new Bouton(a, 306, 60, 274, 86, "reglages-eteindre", "\u00c9teindre l'\u00e9cran", () => T.allumer(false));
			const s = carte(r, 618, 532, 602, 170, "Liaison avec l'avion");
			this.liaison = new Texte(s, "t32 gras c", 20, 58, 560, 44);
			this.detail = new Texte(s, "t24 leg c", 20, 104, 560, 36);
			const b = carte(r, 0, 718, 1220, 146);
			etiquette(b, "t28 gras c", 20, 18, 1178, 40, "Tablette Raystudio pour TBM 960");
			etiquette(b, "t24 leg c", 20, 62, 1178, 32, "\u00c9teinte, un appui sur l'\u00e9cran la rallume. Rang\u00e9e, elle est dans son logement de la planche.");
			etiquette(b, "t24 leg c", 20, 96, 1178, 32, "Pour la simulation seulement.");
		}
		valeur() { const x = this.T.V.lum; return x >= 10 ? 10 * Math.round(Math.min(x, 100) / 10) : REGLAGES.luminosite; }
		regler(x) { x = borner(x, 10, 100); this.T.ecrireTab("TAB_LUM", "lum", x); this.T.eclairer(); this.maj(this.T.V, 0); }
		maj(V, n) {
			if (n % 2) { return; }
			const x = this.valeur(), relie = this.T.relie;
			this.lum.mettre(x + " %", "blanc");
			this.crans.forEach((e, k) => e.mettre(10 * (k + 1) <= x ? "plein" : "vide"));
			this.u.forEach(q => { const k = (U.code & q.bit) > 0 ? 1 : 0; q.b[0].etat.mettre(k ? "" : "choisi"); q.b[1].etat.mettre(k ? "choisi" : ""); });
			this.liaison.mettre(relie ? "SYST\u00c8MES RELI\u00c9S" : "PAS DE DONN\u00c9ES", relie ? "vert" : "ambre");
			this.detail.mettre(relie ? "FADEC, usure et vibrations re\u00e7us" : "Les syst\u00e8mes de l'avion ne r\u00e9pondent pas");
		}
	}
	PageReglages.cles = [];

	/* ============================== 11. Instrument ============================== */

	const PAGES = [
		{ nom: "Accueil", titre: "\u00c9tat de l'avion", classe: PageAccueil, i: "M22 3L26 14L42 23V27L26 23L25 35L31 39V42L22 40L13 42V39L19 35L18 23L2 27V23L18 14Z" },
		{ nom: "Moteur", titre: "Moteur et FADEC", classe: PageMoteur, i: "M7 34A18 18 0 1 1 37 34M22 25L32 13M20 25a2 2 0 1 0 4 0a2 2 0 1 0 -4 0" },
		{ nom: "Masse", titre: "Carburant et masse", classe: PageMasse, i: "M22 4C30 16 36 21 36 28A14 14 0 0 1 8 28C8 21 14 16 22 4ZM15 29A7 7 0 0 0 22 36" },
		{ nom: "Au sol", titre: "Autour de l'avion, au sol", classe: PageSol, i: "M4 40H40M10 40V5H34V40M28 21V26" },
		{ nom: "Entretien", titre: "Usure et entretien", classe: PageEntretien, i: "M31 5A11 11 0 0 0 19 19L5 33A4 4 0 0 0 11 39L25 25A11 11 0 0 0 39 13L32 20L25 18L24 12Z" },
		{ nom: "Vibrations", titre: "Vibrations et efforts", classe: PageVibrations, i: "M2 22H9L14 8L20 36L26 12L31 28L34 22H42" },
		{ nom: "Perfs", titre: "Performances du manuel", classe: PagePerfs, i: "M4 40H40M6 31L36 11M25 11H36V22" },
		{ nom: "R\u00e9glages", titre: "R\u00e9glages", classe: PageReglages, i: "M5 11H12M20 11H39M5 22H24M32 22H39M5 33H10M18 33H39M12 11a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M24 22a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M10 33a4 4 0 1 0 8 0a4 4 0 1 0 -8 0" }
	];

	class Tbm960Tablette extends BaseInstrument {
		constructor() {
			super();
			this.taille = "";
			this.defauts = {};
			this.n = 0;
			this.dernier = 0;
			this.alarmes = [];
			this.pages = [];
			this.page = 0;
			this.travail = 0;
			this.relie = false;
		}
		get templateID() { return "TBM960_TABLETTE"; }
		get isInteractive() { return true; }

		connectedCallback() {
			super.connectedCallback();
			const adresse = String(this.getAttribute("url") || this.getAttribute("Url") || window.location.search || ""), q = /[?&]page=([1-8])/i.exec(adresse);
			this.pageAdresse = q ? Number(q[1]) : 0;
			this.racine = this.querySelector("#Tablette");
			this.noir = this.querySelector("#Noir");
			toucher(this.noir, () => this.allumer(true));
			this.lecteur = new Lecteur();
			this.V = this.lecteur.v;
			this.demarrage = new Demarrage();
			this.vibrations = new Vibrations();
			this.racineVue = new Vu(this.racine, false);
		}

		/* la page est dessinee pour 1464 x 984 et mise a l'echelle pour toute autre taille */
		cadrer() {
			const c = this.getBoundingClientRect(), l = c.width > 50 ? c.width : window.innerWidth || LARGEUR, h = c.height > 50 ? c.height : window.innerHeight || HAUTEUR, t = Math.round(l) + "x" + Math.round(h);
			if (t === this.taille) { return; }
			this.taille = t;
			const k = Math.min(l / LARGEUR, h / HAUTEUR);
			this.racine.style.transform = Math.abs(k - 1) < 0.001 ? "none" : "scale(" + k + ")";
		}

		construire() {
			const r = this.racine;
			while (r.firstChild) { r.removeChild(r.firstChild); }
			this.pages = [];
			/* bandeau */
			const h = boite(r, "bandeau", 0, 0, LARGEUR, 72), logo = dessin(h, 22, 0, 40, 72);
			forme(logo, "path", "rougeSvg", { d: "M12 22H22L14 50H4Z" });
			forme(logo, "path", "rougeSvg", { d: "M28 22H38L30 50H20Z" });
			etiquette(h, "marque gras g", 70, 0, 190, 70, "Raystudio");
			this.titre = new Texte(h, "t30 gras g", 268, 0, 420, 70);
			this.heure = new Texte(h, "t28 gras c", 700, 0, 150, 70);
			this.puce = new Bouton(h, 866, 8, 352, 56, "alarmes", "", () => this.ouvrir(1), "puceAlarme");
			new Bouton(h, 1234, 8, 214, 56, "ranger", "Ranger", () => this.ranger(), "ranger");
			/* menu */
			const m = boite(r, "menu", 0, 72, 196, 912);
			this.menu = PAGES.map((p, i) => {
				const e = boite(m, "entree", 0, i * 114, 196, 114), s = dessin(e, 76, 18, 44, 44);
				e.setAttribute("nom", "menu-" + (i + 1));
				forme(s, "path", "icone", { d: p.i });
				etiquette(e, "t24 c", 0, 68, 196, 32, p.nom);
				boite(e, "marqueur", 0, 0, 8, 114);
				toucher(e, () => this.ouvrir(i + 1));
				return new Etat(e);
			});
			this.zone = boite(r, "zone", 220, 96, 1220, 864);
			/* message passager, a la place du titre et de l'heure : il ne cache aucun bouton ; puis question */
			this.message = boite(r, "message", 252, 6, 602, 60);
			this.messageTexte = new Texte(this.message, "t24 gras c messageTexte", 14, 0, 570, 28);
			this.messageEtat = new Etat(this.message);
			this.messageVu = new Vu(this.message, false);
			this.voile = boite(r, "voile", 196, 72, 1268, 912);
			this.voileVu = new Vu(this.voile, false);
			const q = boite(this.voile, "question", 184, 270, 900, 340);
			this.qTitre = new Texte(q, "t40 gras c", 20, 40, 856, 56);
			this.qDetail = new Texte(q, "t28 c multi", 60, 116, 776, 80);
			new Bouton(q, 40, 228, 396, 78, "question-annuler", "Annuler", () => this.repondre(false));
			new Bouton(q, 460, 228, 396, 78, "question-confirmer", "Confirmer", () => this.repondre(true), "danger");
		}

		/* ---- navigation ---- */
		ouvrir(n) {
			n = borner(Math.round(n) || 1, 1, PAGES.length);
			this.voileVu.mettre(false);
			this.suite = null;
			if (n !== this.page) { this.page = n; ecrire(PRE + "TAB_PAGE", "number", n); }
			this.pages.forEach((p, i) => { if (p) { p.vu.mettre(i === n - 1); } });
			const P = PAGES[n - 1];
			this.lecteur.choisir(P.classe.cles);
			if (!this.pages[n - 1]) {
				const z = boite(this.zone, "page", 0, 0, 1220, 864);
				this.pages[n - 1] = { p: new P.classe(z, this), vu: new Vu(z, true) };
			}
			this.titre.mettre(P.titre);
			this.menu.forEach((e, i) => e.mettre(i === n - 1 ? "choisi" : ""));
			const p = this.pages[n - 1].p;
			if (p.demarrer) { p.demarrer(); }
			this.alarmes = alarmes(this.V);
			p.maj(this.V, 0);
		}

		/* ---- commandes de la tablette ---- */
		ecrireTab(nom, cle, valeur) { ecrire(PRE + nom, "number", valeur); this.lecteur.poser(cle, valeur); }
		ranger() { this.ecrireTab("TAB_VISIBLE", "visible", 0); }
		allumer(oui) { this.ecrireTab("TAB_ALLUMEE", "allumee", oui ? 1 : 0); this.montrer(); }
		eclairer() {
			const x = this.V.lum >= 10 ? Math.min(this.V.lum, 100) : REGLAGES.luminosite, o = (0.12 + 0.88 * x / 100).toFixed(2);
			if (o !== this.opacite) { this.opacite = o; this.racine.style.opacity = o; }
		}
		unites(bit, oui) {
			const x = oui ? U.code | bit : U.code & ~bit;
			if (x === U.code) { return; }
			this.ecrireTab("TAB_UNITES", "unites", x);
			this.changerUnites(x);
		}
		changerUnites(x) { U.code = x; const n = this.page; this.construire(); this.page = n; this.ouvrir(n); }

		/* ---- commandes autour de l'avion ---- */
		/* vrai si l'ordre en cours est "ouvert" ou "pose" */
		ouvert(g) { return g.but ? g.but(this.V) : g.pos(this.V) > 0.5; }
		commander(cle) {
			const g = AU_SOL[cle], oui = !this.ouvert(g), r = g.refus(this.V, oui);
			if (r) { this.dire(r, "refus"); return; }
			this.agir(cle, oui);
		}
		agir(cle, oui) {
			const g = AU_SOL[cle];
			g.agir(oui);
			g.ordre(oui, this.lecteur);
			this.pages[this.page - 1].p.maj(this.V, 0);
		}

		/* ---- entretien ---- */
		demander(n) {
			const V = this.V, r = refusSol(V) || (V.feu > 0.5 ? "Moteur en marche : coupez-le d'abord." : demarreur(V) ? "Le d\u00e9marreur tourne : attendez son arr\u00eat." : "");
			if (this.travail) { this.dire("Un travail est d\u00e9j\u00e0 en cours.", "refus"); return; }
			if (r) { this.dire(r, "refus"); return; }
			ecrire(PRE + "ENTRETIEN_ORDRE", "number", n);
			this.travail = n;
			this.travailFin = this.horloge + REGLAGES.reponseDuree;
			this.dire("Travail demand\u00e9...", "attente");
		}
		suivreTravail() {
			const x = Math.round(this.V.reponse);
			if (x === 0) { this.reponseLue = 0; }
			else if (x !== this.reponseLue) {
				this.reponseLue = x;
				if (x === -1) { this.dire("Refus\u00e9 : avion en vol ou en mouvement.", "refus"); }
				else if (x === -2) { this.dire("Refus\u00e9 : moteur en marche.", "refus"); }
				else { this.dire(TRAVAUX[x] ? TRAVAUX[x] + "." : "Travail " + x + " termin\u00e9.", "bon"); }
				this.travail = 0;
				ecrire(PRE + "ENTRETIEN_REPONSE", "number", 0);
				this.lecteur.lire(true);
			}
			if (this.travail && this.horloge > this.travailFin) {
				this.travail = 0;
				ecrire(PRE + "ENTRETIEN_ORDRE", "number", 0);
				this.dire("Les syst\u00e8mes de l'avion ne r\u00e9pondent pas : travail annul\u00e9.", "refus");
			}
		}

		/* ---- messages ---- */
		dire(texte, sorte) {
			/* trop long pour une ligne : coupe apres les deux-points */
			this.messageTexte.mettre(texte.length > 44 ? texte.replace(" : ", " :\n") : texte);
			this.messageEtat.mettre(sorte);
			this.messageVu.mettre(true);
			this.messageFin = this.horloge + REGLAGES.messageDuree;
		}
		confirmer(titre, detail, suite) { this.qTitre.mettre(titre); this.qDetail.mettre(detail); this.suite = suite; this.voileVu.mettre(true); }
		repondre(oui) { const f = this.suite; this.suite = null; this.voileVu.mettre(false); if (oui && f) { f(); } }

		/* ---- marche ---- */
		montrer() {
			const range = this.V.visible < 0.5 && this.V.position < 0.5, oui = this.V.allumee > 0.5 && !range;
			this.affiche = oui;
			this.racineVue.mettre(oui);
			this.noir.style.display = oui ? "none" : "block";
		}
		Init() { super.Init(); }
		Update() {
			super.Update();
			try {
				this.actualiser();
			} catch (e) {
				/* une panne ne doit ni figer les autres ecrans ni remplir le journal */
				const m = String(e);
				if (!this.defauts[m]) { this.defauts[m] = true; console.error("TBM960_Tablette : " + m + "\n" + (e.stack || "")); }
			}
		}
		actualiser() {
			const t = window.performance && performance.now ? performance.now() : Date.now();
			if (this.pret2 && t - this.dernier < REGLAGES.cadence - 4) { return; }
			this.dernier = t;
			this.horloge = t;
			if (!this.pret2) {
				this.pret2 = true;
				this.lecteur.choisir(["page"]);
				U.code = borner(Math.round(this.V.unites), 0, 7);
				this.construire();
				this.ouvrir(this.pageAdresse || Math.round(this.V.page) || 1);
				this.montrer();
				this.eclairer();
			}
			const n = this.n++, V = this.V;
			if (n % 10 === 0) { this.cadrer(); }
			this.lecteur.lire(false);
			this.demarrage.maj(V);
			this.vibrations.maj(V);
			this.suivreTravail();
			if (n % 2 === 0) { this.montrer(); }
			if (!this.affiche) { return; }
			if (n % 5 === 0) {
				this.eclairer();
				if (Math.round(V.unites) !== U.code) { this.changerUnites(borner(Math.round(V.unites), 0, 7)); }
				this.alarmes = alarmes(V);
				this.relie = V.fadec > 0.5 || V.itt !== 0 || V.ng > 0.1;
				const L = this.alarmes, grave = L.length ? L[0].n : 0, nb = L.filter(a => a.n >= 2).length;
				this.puce.mettre(nb ? (nb > 1 ? nb + " alarmes" : L[0].t) : this.relie ? "Aucune alarme" : "Syst\u00e8mes sans donn\u00e9es", nb ? String(grave) : this.relie ? "0" : "2");
				const s = Math.floor(V.zulu / 60);
				this.heure.mettre(V.zulu > 0 ? deux(Math.floor(s / 60) % 24) + ":" + deux(s % 60) + " Z" : "");
			}
			if (this.messageFin && t > this.messageFin) { this.messageFin = 0; this.messageVu.mettre(false); }
			this.pages[this.page - 1].p.maj(V, n);
		}
	}

	/* acces aux calculs pour la page d'essai */
	Tbm960Tablette.outils = {
		PRE: PRE, LECTURES: LECTURES, COMMUN: COMMUN, PAGES: PAGES, AU_SOL: AU_SOL, TRAVAUX: TRAVAUX, POSTES: POSTES, MANUEL: MANUEL, U: U, performances: performances, chargement: chargement, limites: limites, alarmes: alarmes, interpoler: interpoler
	};

	registerInstrument("tbm960-tablette", Tbm960Tablette);
})();
