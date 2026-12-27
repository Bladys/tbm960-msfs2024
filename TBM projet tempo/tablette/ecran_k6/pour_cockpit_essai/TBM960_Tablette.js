/*
 * TBM 960 : ecran de la tablette Raystudio (1464 x 984 points), reliee aux systemes de l'avion.
 *
 * Adresse dans panel.cfg :
 *   Rays/TBM960C/Tablette/TBM960_Tablette.html
 * Option : ?page=1 a 9 ouvre une page precise ; sans option, la tablette rouvre la derniere page (TAB_PAGE).
 *
 * Variables : systemes/CONTRAT.md. Origine des valeurs : [O] manuel officiel du pilote, [M] mesure, [E] estimation.
 * Ecrit en JavaScript ES2017 au plus (moteur Coherent GT) ; aucun accent brut dans le fichier livre.
 * Tout ce qui s'affiche est en anglais, avec les mots du manuel officiel (PIM TBM 960) ; les commentaires et les noms du code restent en francais.
 */
(function () {
	"use strict";

	/* ============================== 1. Reglages ============================== */

	/* prefixe des variables de l'avion, ecrit ici seulement ; lu et ecrit depuis une page dans le jeu le 24/12/2026 */
	const PRE = "L:1:TBM960_";
	/* meme portee, sans le nom de l'avion : sert a la seule variable du bouchon d'huile */
	const PORTEE = PRE.slice(0, PRE.length - 7);

	const LARGEUR = 1464, HAUTEUR = 984;

	/* rang des pages dans le menu, valeur de TAB_PAGE */
	const PAGE = { accueil: 1, vol: 2, moteur: 3, masse: 4, sol: 5, entretien: 6, vibrations: 7, perfs: 8, reglages: 9 };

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
	const CARBURANT_BAS = 9;          /* FUEL LOW : 9 gallons utilisables ou moins dans un reservoir [O tableau 7.8.1] */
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

	/* nombres a l'anglaise : 12340 donne "12,340" */
	function milliers(x) {
		const n = Math.abs(Math.round(x)), s = String(n).replace(/\B(?=(\d{3})+$)/g, ",");
		return x < 0 && n > 0 ? "-" + s : s;
	}

	/* n chiffres apres le point, milliers separes, sans "-0.0" : 1284.72 donne "1,284.7" */
	function dec(x, n) {
		const s = Math.abs(x).toFixed(n), p = s.indexOf(".");
		return (x < 0 && Number(s) > 0 ? "-" : "") + milliers(Number(p < 0 ? s : s.slice(0, p))) + (p < 0 ? "" : s.slice(p));
	}

	function deux(n) { return (n < 10 ? "0" : "") + n; }

	const connu = x => typeof x === "number" && isFinite(x);

	/* cran suivant (s = 1) ou precedent (s = -1) d'une graduation de pas a : 487 avec un pas de 10 donne 490 ou 480 */
	const cran = (x, a, s) => (s > 0 ? Math.floor(x / a + 0.001) + 1 : Math.ceil(x / a - 0.001) - 1) * a;

	/* texte coupe a n signes */
	const couper = (t, n) => t.length > n ? t.slice(0, n - 3).replace(/[ ,.]+$/, "") + "..." : t;

	/* secondes en "1:05" */
	function chrono(s) {
		const n = Math.max(0, Math.ceil(s));
		return Math.floor(n / 60) + ":" + deux(n % 60);
	}

	/* heures en "3h05", jamais arrondies vers le haut ; 1e-6 : 7 380 s divisees par 3 600 font un peu moins de 123 min */
	function heures(h) {
		if (h < 0) { return "-"; }
		const m = Math.floor(Math.min(h, 99) * 60 + 1e-6);
		return Math.floor(m / 60) + "h" + deux(m % 60);
	}

	/* compteur d'heures, jamais arrondi vers le haut : 1284.79 donne "1,284.7 h" */
	function compteur(h) { const d = Math.floor(h * 10 + 1e-6); return milliers(Math.floor(d / 10)) + "." + d % 10 + " h"; }

	/* ---- unites : somme de 1 (kg), 2 (litres), 4 (metres) ; 0 = unites du manuel et des autres ecrans ---- */
	const U = { code: 0 };
	const kg = () => (U.code & 1) > 0, litres = () => (U.code & 2) > 0, metres = () => (U.code & 4) > 0;
	const uniteMasse = () => kg() ? "kg" : "lb", uniteVolume = () => litres() ? "L" : "gal", uniteLongueur = () => metres() ? "m" : "ft";
	const nMasse = lb => kg() ? lb * KILO : lb, nVolume = g => litres() ? g * LITRES : g, nLongueur = p => metres() ? p * METRE : p;
	function masse(lb) { return milliers(nMasse(lb)) + " " + uniteMasse(); }
	/* masse en trop : arrondie vers le haut, jamais "0 lb" */
	const masseHaut = lb => milliers(Math.ceil(nMasse(lb) - 1e-6)) + " " + uniteMasse();
	/* les limites sont en livres : en kilos entiers, la valeur affichee peut depasser la limite d'un demi-kilo sans que rien ne soit en trop */
	const toleranceMasse = () => kg() ? 0.5 / KILO : 1e-6;
	function volume(g) { return milliers(nVolume(g)) + " " + uniteVolume(); }
	/* distance arrondie vers le haut : 10 pieds ou 5 metres */
	function distance(p) { const x = nLongueur(p), a = metres() ? 5 : 10; return milliers(Math.ceil(x / a - 1e-6) * a) + " " + uniteLongueur(); }

	/* huile manquante, en quarts americains ou en litres */
	function huile(q) { return litres() ? dec(q * 0.946353, 1) + " L" : dec(q, 1) + " qt"; }

	/* ---- construction de la page : tout est cree une seule fois ---- */

	/* temps en ms depuis l'ouverture de la page : l'horloge de l'ordinateur, elle, peut etre remise a l'heure */
	const montre = () => window.performance && performance.now ? performance.now() : Date.now();
	/* l'ecran vient de changer sous le doigt : le second appui d'un double appui visait l'ecran d'avant, il est ignore.
	 * [E] 350 ms pour une page, une liste ou un clavier qui s'ouvre ; 600 ms quand un panneau, une question ou un clavier se ferme ou demande un accord : un double appui de Windows va jusqu'a 500 ms */
	const CHANGE = 350, CHANGE_LONG = 600;
	let sourd = -1e9;
	const ecranChange = duree => { sourd = Math.max(sourd, montre() + (duree || CHANGE)); };

	/* un appui complet declenche l'action une seule fois, que le jeu envoie "click" ou seulement "mousedown" puis "mouseup".
	 * Un second appui en moins de 250 ms sur le meme bouton est ignore, sauf sur les boutons que l'on tape vite, chiffres, lettres, + et - : vite */
	function toucher(e, action, vite) {
		let arme = false, fin = -1e9, suite = -1e9;
		const lache = () => { arme = false; e.removeAttribute("appui"); };
		const agir = () => { lache(); if (!vite && montre() - fin < 250) { return; } try { action(); } finally { fin = montre(); } };
		e.addEventListener("mousedown", () => { arme = montre() >= sourd; if (arme) { e.setAttribute("appui", "oui"); } });
		/* suite : le "click" qui vient juste apres le relachement fait partie du meme appui, meme ignore */
		e.addEventListener("mouseup", () => { if (arme) { agir(); } suite = montre() + 300; });
		e.addEventListener("mouseleave", lache);
		e.addEventListener("click", () => { if (montre() < suite) { suite = -1e9; return; } if (montre() >= sourd) { agir(); } });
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
		constructor(parent, x, y, l, h, nom, texte, action, classe, taille) {
			const e = this.e = boite(parent, "btn " + (classe || ""), x, y, l, h);
			e.setAttribute("nom", nom);
			this.etat = new Etat(e);
			if (texte === "+" || texte === "-") {      /* signes traces : plus lisibles que ceux de la police */
				boite(e, "signe", l / 2 - 17, h / 2 - 5, 30, 6);
				if (texte === "+") { boite(e, "signe", l / 2 - 5, h / 2 - 17, 6, 30); }
			} else { this.t = new Texte(e, "c gras " + (taille || (h >= 60 ? "t28" : "t26")), 0, 0, l - 4, h - 4, texte); }
			toucher(e, action, /^([0-9A-Z.+-]|Del)$/.test(texte));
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
		/* vue du poste choisie dans le jeu : type (1 pilote, 2 instruments), puis rang */
		vueType: ["CAMERA VIEW TYPE AND INDEX:0", "number", 3], vueRang: ["CAMERA VIEW TYPE AND INDEX:1", "number", 3],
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
		casFiltre: [PRE + "CAS_FILTRE", "number", 5],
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
		gauche: ["FUELSYSTEM TANK QUANTITY:1", "gallons", 10], droite: ["FUELSYSTEM TANK QUANTITY:2", "gallons", 10], debit: ["L:1:TBM960_DEBIT_GPH", "number", 5],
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
		capVrai: ["PLANE HEADING DEGREES TRUE", "degrees", 10], separateur: ["ENG ANTI ICE:1", "bool", 10],
		qnh: ["SEA LEVEL PRESSURE", "millibars", 10], lat: ["PLANE LATITUDE", "degrees", 10], lon: ["PLANE LONGITUDE", "degrees", 10],
		/* identifiant SimBrief, personnel : lu pour la demande et la page Settings seulement, jamais dans un message ni dans le journal */
		simbrief: [PRE + "SIMBRIEF_ID", "number", 10]
	};

	/* lu a toutes les pages : la tablette, la situation, les alarmes, l'enregistrement du demarrage et des vibrations */
	const COMMUN = ["vueType", "vueRang", "visible", "position", "allumee", "lum", "unites", "sol", "vsol", "feu", "np", "zulu", "fadec", "demT", "attente", "ventil", "horsDrapeau", "itt", "ng", "regime", "vib", "vibReson", "ordre", "reponse",
		"casItt", "casNg", "casProp", "casHuileP", "casHuileT", "casExceed", "casProt", "casAbort", "casMism", "casSec", "casNp", "casFadec", "casChip", "casFiltre", "uPneuN", "uPneuG", "uPneuD", "uFreinG", "uFreinD", "uBatt", "uDemar", "uBougies", "uFiltre", "uHydrau", "uCompr", "uChaud", "uHelice",
		"p0", "p1", "p2", "p3", "cales", "parc", "gauche", "droite", "uHuile", "capotG", "capotD",
		"masse", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8"];

	class Lecteur {
		constructor() {
			this.v = {};
			this.image = 0;
			this.defauts = {};
			this.garde = {};
			let rang = 0;
			for (const cle in LECTURES) { this.v[cle] = LECTURES[cle].strict ? NaN : 0; LECTURES[cle].phase = rang++; }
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
		/* ce que le jeu a vraiment garde, sans tenir compte d'une valeur posee */
		relire(cle) { delete this.garde[cle]; this.lireUne(cle); return this.v[cle]; }
		lireUne(cle) {
			const d = LECTURES[cle];
			if (this.garde[cle] > this.image) { return; }
			let x;
			try {
				x = SimVar.GetSimVarValue(d[0], d[1]);
			} catch (e) {
				if (d.strict) { this.v[cle] = NaN; }
				if (!this.defauts[cle]) { this.defauts[cle] = true; console.error("TBM960_Tablette, reading " + d[0] + ": " + e); }
				return;
			}
			if (x === null || x === undefined) { if (d.strict) { this.v[cle] = NaN; } return; }
			x = Number(x);
			if (isFinite(x)) { this.v[cle] = x; }
		}
	}

	function ecrire(nom, unite, valeur) {
		try {
			const p = SimVar.SetSimVarValue(nom, unite, valeur);
			if (p && p.catch) { p.catch(function () { }); }
		} catch (e) {
			console.error("TBM960_Tablette, writing " + nom + ": " + e);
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
		remise: [
			{lb: 6594, ias: 90, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30], vz: [[1635, 1610, 1590, 1565, 1545, 1525, 1505], [1615, 1580, 1555, 1535, 1510, 1490, 1470], [1585, 1545, 1525, 1500, 1480, 1455, 1435], [1555, 1515, 1490, 1465, 1440, 1420, 1395], [1520, 1480, 1455, 1430, 1400, 1375, 1345]]},
			{lb: 7394, ias: 95, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30], vz: [[1350, 1320, 1295, 1275, 1255, 1235, 1215], [1325, 1290, 1265, 1245, 1225, 1205, 1180], [1295, 1255, 1235, 1210, 1190, 1165, 1140], [1265, 1225, 1200, 1175, 1150, 1120, 1095], [1230, 1190, 1160, 1135, 1105, 1075, 1050]]},
			{lb: 7615, ias: 95, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30], vz: [[1280, 1250, 1225, 1205, 1185, 1165, 1145], [1255, 1215, 1195, 1170, 1150, 1130, 1110], [1220, 1185, 1160, 1140, 1115, 1090, 1065], [1190, 1150, 1130, 1100, 1075, 1045, 1020], [1160, 1120, 1090, 1060, 1030, 1000, 975]]}
		],
		atterrissage: [
			{lb: 5071, vapp: 80, vtoucher: 60, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30, 37], roulage: [[885, 950, 1000, 1030, 1080, 1115, 1180, 1230], [950, 1030, 1065, 1115, 1150, 1200, 1245, 1310], [1000, 1080, 1150, 1200, 1230, 1280, 1345, 1395], [1080, 1180, 1230, 1280, 1345, 1395, 1445, 1510], [1180, 1245, 1310, 1360, 1445, 1510, 1560, 1610]], d50: [[1900, 2000, 2070, 2135, 2200, 2300, 2360, 2430], [2000, 2100, 2200, 2265, 2330, 2430, 2495, 2560], [2100, 2230, 2330, 2395, 2460, 2560, 2655, 2755], [2230, 2360, 2460, 2525, 2645, 2720, 2820, 2920], [2360, 2490, 2590, 2690, 2790, 2885, 2985, 3085]]},
			{lb: 6250, vapp: 80, vtoucher: 65, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30, 37], roulage: [[1050, 1115, 1180, 1215, 1280, 1310, 1380, 1445], [1115, 1215, 1245, 1310, 1345, 1410, 1475, 1540], [1180, 1280, 1345, 1410, 1445, 1510, 1575, 1640], [1280, 1380, 1445, 1510, 1575, 1640, 1705, 1770], [1380, 1475, 1540, 1610, 1705, 1770, 1835, 1900]], d50: [[1900, 2000, 2070, 2135, 2200, 2300, 2360, 2430], [2000, 2100, 2200, 2265, 2330, 2430, 2495, 2560], [2100, 2230, 2330, 2395, 2460, 2560, 2655, 2755], [2230, 2360, 2460, 2525, 2645, 2720, 2820, 2920], [2360, 2490, 2590, 2690, 2790, 2885, 2985, 3085]]},
			{lb: 7110, vapp: 85, vtoucher: 78, alt: [0, 2000, 4000, 6000, 8000], isa: [-35, -20, -10, 0, 10, 20, 30, 37], roulage: [[1575, 1675, 1740, 1840, 1905, 2000, 2070, 2135], [1675, 1805, 1870, 1970, 2070, 2135, 2230, 2300], [1805, 1940, 2035, 2135, 2230, 2330, 2430, 2495], [1940, 2100, 2200, 2300, 2395, 2530, 2625, 2690], [2100, 2265, 2360, 2495, 2590, 2725, 2855, 2920]], d50: [[2135, 2265, 2330, 2430, 2530, 2625, 2690, 2790], [2265, 2395, 2495, 2590, 2690, 2790, 2890, 2955], [2395, 2560, 2660, 2790, 2890, 2985, 3085, 3185], [2560, 2725, 2855, 2955, 3050, 3215, 3315, 3380], [2725, 2920, 3020, 3180, 3280, 3410, 3570, 3640]]}
		]
	};

	/* postes de chargement : numero du simulateur, nom, bras en pouces [O 6.4], masse maximale [O 2.5 pour les soutes, E pour les sieges] */
	const POSTES = [
		{ n: 1, nom: "Pilot", bras: 178.5, max: 300 }, { n: 2, nom: "Copilot", bras: 178.5, max: 300 },
		{ n: 3, nom: "Mid left", bras: 224.8, max: 300 }, { n: 4, nom: "Mid right", bras: 224.8, max: 300 },
		{ n: 5, nom: "Rear left", bras: 267.1, max: 300 }, { n: 6, nom: "Rear right", bras: 267.1, max: 300 },
		{ n: 7, nom: "AFT baggage", bras: 303.0, max: 220 }, { n: 8, nom: "FWD baggage", bras: 128.0, max: 110 }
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

	const TOLERANCE_LIMITE = 0.05;      /* lb [E] : bruit du calcul du simulateur, sous ce que l'ecran montre */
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

	/* autonomie en heures ; negatif si le debit est trop faible pour etre calculee */
	function autonomie(V) { return V.debit > 8 ? (V.gauche + V.droite) / V.debit : -1; }

	/* ============================== 5. Performances du manuel ============================== */

	/* decrochage volets LDG : masse en lb, vitesse en KIAS [O 5.6.1] */
	const TABLE_DECROCHAGE_LDG = [[4850, 53], [5512, 57], [6579, 61], [7394, 65]];
	const PISTES = [["Hard, dry", 1], ["Hard grass", 1.07], ["Short grass", 1.1], ["Wet", 1.15], ["High grass", 1.25], ["Slippery", 1.3]];

	/* rotation : masse en lb, vitesse en KIAS. Graduations de la figure page 5.9.2 [O], relevees sur l'image, et masses des tableaux 5.9 ; entre deux graduations, a 1 kt pres */
	const TABLE_VR = [[4863, 73], [4998, 74], [5134, 75], [5271, 76], [5418, 77], [5512, 77], [5553, 78], [5696, 79], [5841, 80], [5987, 81], [6136, 82], [6289, 83], [6441, 84], [6579, 85], [6595, 85],
		[6751, 86], [6910, 87], [7068, 88], [7229, 89], [7394, 90], [7615, 90]];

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
	/* tableaux : liste triee par masse. Sous la plus petite valeur d'un tableau, on garde celle-ci, plus prudente, et garde le dit ; au-dela de la plus grande, on ne calcule pas.
	   maxi : nom de la limite de l'avion quand le tableau s'arrete la */
	function lireTableaux(tableaux, champs, lb, alt, ecartIsa, maxi) {
		const t0 = tableaux[0], der = tableaux[tableaux.length - 1];
		if (lb > der.lb + 0.5) { return { refus: (maxi ? "Above max " + maxi + " weight (" : "Weight above table limit (") + masse(der.lb) + ")" }; }
		if (alt > t0.alt[t0.alt.length - 1] + 0.5) { return { refus: "Altitude above table limit (" + milliers(t0.alt[t0.alt.length - 1]) + " ft)" }; }
		if (ecartIsa > t0.isa[t0.isa.length - 1] + 0.05) { return { refus: "Too hot for the table (ISA +" + t0.isa[t0.isa.length - 1] + " \u00b0C)" }; }
		const m = rang(tableaux.map(x => x.lb), lb), a = rang(t0.alt, alt), t = rang(t0.isa, ecartIsa), r = { garde: [] };
		if (lb < t0.lb - 0.5) { r.garde.push(masse(t0.lb)); }
		if (ecartIsa < t0.isa[0] - 0.05) { r.garde.push("ISA " + t0.isa[0]); }
		champs.forEach(c => { const x = plan(tableaux[m.i][c], a, t), y = plan(tableaux[m.i + 1][c], a, t); r[c] = x + (y - x) * m.f; });
		return r;
	}
	/* C : masse, alt, temp, vent, piste, separateur */
	function performances(C) {
		const e = C.temp - isa(C.alt), k = correction(C.vent, C.piste), D = MANUEL.decollage.filter(x => x.sep === C.separateur), A = MANUEL.atterrissage;
		const dec_ = lireTableaux(D, ["trq", "roulage", "d50"], C.masse, C.alt, e, "takeoff"), mon = lireTableaux(MANUEL.montee, ["vz"], C.masse, C.alt, e), att = lireTableaux(A, ["roulage", "d50"], C.masse, C.alt, e, "landing");
		const rem = lireTableaux(MANUEL.remise, ["vz"], C.masse, C.alt, e);
		if (!dec_.refus) {
			dec_.roulage *= k; dec_.d50 *= k;
			dec_.vr = Math.round(interpoler(TABLE_VR, C.masse));
			dec_.v50 = Math.round(interpoler(D.map(x => [x.lb, x.v50]), C.masse));
		}
		if (!mon.refus && C.separateur) { mon.refus = "No manual table with INERT SEP on"; }
		/* remise des gaz, train sorti et volets LDG : la vitesse change avec la masse [O 5.10.10] */
		if (!rem.refus) { rem.ias = Math.round(interpoler(MANUEL.remise.map(x => [x.lb, x.ias]), C.masse)); if (C.separateur) { rem.refus = "No manual table with INERT SEP on"; } }
		if (!att.refus) {
			att.roulage *= k; att.d50 *= k;
			att.vapp = Math.round(interpoler(A.map(x => [x.lb, x.vapp]), C.masse));
			att.vtoucher = Math.round(interpoler(A.map(x => [x.lb, x.vtoucher]), C.masse));
			att.vs = Math.round(interpoler(TABLE_DECROCHAGE_LDG, C.masse));
		}
		return { ecartIsa: e, decollage: dec_, montee: mon, remise: rem, atterrissage: att };
	}

	/* ============================== 6. Alarmes ============================== */

	/* messages du contrat : texte de l'avion par niveau (2 ambre, 3 rouge, 1 blanc) et sens en clair [O 3.3, 3A.3, 3A.12.22 et 4.4] */
	const MESSAGES = [
		{ cle: "casItt", t: { 3: "ITT", 2: "ITT HI" }, s: "Interturbine temperature too high" },
		{ cle: "casNg", t: { 3: "NG" }, s: "Ng above limit" },
		{ cle: "casProp", t: { 3: "PROP" }, s: "Propeller RPM too high" },
		{ cle: "casHuileP", t: { 3: "OIL PRESS" }, s: "Oil pressure out of limits" },
		{ cle: "casHuileT", t: { 3: "OIL TEMP" }, s: "Oil temperature out of limits" },
		{ cle: "casFadec", t: { 3: "FADEC FAIL", 2: "FADEC FAULT" }, s: "Engine control system fault" },
		{ cle: "casChip", t: { 2: "CHIP" }, s: "Metallic chips in the engine oil" },
		{ cle: "casFiltre", t: { 3: "FUEL CLOGGING", 2: "FUEL CLOGGING" }, s: "Fuel filter clogged, bypassed" },
		{ cle: "casProt", t: { 2: "ENG PROT ACTIVE" }, s: "FADEC is limiting engine power" },
		{ cle: "casExceed", t: { 2: "EXCEEDANCE" }, s: "Exceedance recorded" },
		{ cle: "casNp", t: { 2: "NP 2000 MAX" }, s: "Propeller commanded to 2,000 RPM" },
		{ cle: "casMism", t: { 2: "FEATHER MISMATCH" }, s: "Propeller not feathered" },
		{ cle: "casAbort", t: { 1: "ABORTING START" }, s: "Engine start aborted" },
		{ cle: "casSec", t: { 1: "FEATHER SECURED" }, s: "Propeller secured in feather" }
	];

	/* liste triee, la plus grave en premier : { n: niveau, t: texte, s: sens } */
	function alarmes(V) {
		const r = [], aj = (n, t, s) => r.push({ n: n, t: t, s: s });
		MESSAGES.forEach(m => { const n = Math.round(V[m.cle]); if (n > 0) { aj(n, m.t[n] || m.t[3] || m.t[2] || m.t[1], m.s); } });
		const ouvertes = V.p0 > 0.01 || V.p1 > 0.01 || V.p2 > 0.01 || V.p3 > 0.01, vol = V.sol < 0.5, tourne = V.feu > 0.5;
		if (ouvertes) { aj(vol || tourne ? 3 : 1, "DOOR OPEN", vol ? "A door is open in flight" : "A door or exit is open"); }
		if (V.capotG > 0.5 || V.capotD > 0.5) { aj(tourne ? 3 : 1, "COWL OPEN", "An engine cowl is open"); }
		if (V.cales > 0.5 && !vol) { aj(tourne ? 2 : 1, "CHOCKS IN PLACE", tourne ? "Remove before taxi" : "Wheels are chocked"); }
		if (V.parc > 0.5) { aj(tourne ? 2 : 1, "GPU CONNECTED", tourne ? "Disconnect before taxi" : "Airplane powered by the GPU"); }
		const total = V.gauche + V.droite, bas = Math.min(V.gauche, V.droite);
		if ((total > 0 || V.masse > 2000) && bas <= CARBURANT_BAS) { aj(2, "FUEL LOW", volume(CARBURANT_BAS) + " usable or less in a tank"); }
		if (Math.abs(V.gauche - V.droite) > ECART_MAX) { aj(2, "FUEL IMBALANCE", volume(Math.abs(V.gauche - V.droite)) + " between tanks"); }
		const charge = !vol && V.masse > 2000 ? limites(chargement(V), true) : [];
		if (charge.length) { aj(2, "LOADING LIMIT", charge[0]); }
		if (V.uHuile > 1.05) { aj(V.uHuile > 3 ? 2 : 1, "OIL LEVEL", "Add " + huile(V.uHuile)); }
		if (V.attente > 0.5 && !tourne) { aj(1, "STARTER", "Wait " + chrono(V.attente) + " before next start"); }
		/* entretien : bientot a faire en blanc, hors d'usage en ambre. 1 = huile et 7 = filtre ont leur propre message */
		PIECES.forEach(p => {
			const u = p.n > 1 && p.n !== 7 ? usureDe(p, V) : 0;
			if (u >= USURE_FAIRE) { aj(u >= 100 ? 2 : 1, "MAINTENANCE", p.nom.replace(/ {2}.*$/, "").replace(", 100 h", "") + (u < 100 ? " due soon" : p.n === 5 ? " dead: no start" : p.n === 4 && V.parc < 0.5 ? " dead: use GPU" : p.n === 8 || p.n === 10 ? " inspection overdue" : p.n === 9 ? " wash overdue" : " worn out")); }
		});
		return r.map((a, i) => { a.i = i; return a; }).sort((a, b) => b.n - a.n || a.i - b.i);
	}

	/* ============================== 7. Regles au sol ============================== */

	const moteurTourne = V => V.feu > 0.5 || V.np > 10;
	function refusSol(V) { return V.sol < 0.5 ? "Airplane in flight: command refused." : V.vsol > 0.5 ? "Airplane moving: stop first." : ""; }
	/* la meme raison en trois mots, a cote de boutons gris */
	const motSol = V => V.sol < 0.5 ? "Airplane in flight" : V.vsol > 0.5 ? "Airplane moving" : "";
	/* demarrage, ventilation apres une interruption, ventilation manuelle : le demarreur entraine le moteur */
	const demarreur = V => { const e = Math.round(V.fadec); return e === 3 || e === 7 || (e === 5 && V.ventil > 0.5); };
	function refusHelice(V) { return V.feu > 0.5 ? "Engine running: keep clear of the propeller." : demarreur(V) ? "Starter engaged: keep clear of the propeller." : V.np > 10 ? "Propeller still turning: wait for it to stop." : ""; }
	/* position de 0 a 1, que le jeu la donne de 0 a 1 ou de 0 a 100 */
	const part = x => borner(x > 1.001 ? x / 100 : x, 0, 1);

	/* tout ce qui s'ouvre ou se pose autour de l'avion : pos rend la position (0 a 1), refus la raison d'un refus avant d'ouvrir ou de fermer, agir envoie la commande */
	const porte = (nom, point) => ({
		nom: nom, ouvrir: "Open", fermer: "Close", mots: ["CLOSED", "OPEN"], pos: V => part(V["p" + point]), but: V => V["b" + point] > 50, ordre: (oui, l) => l.poser("b" + point, oui ? 100 : 0),
		refus: (V, oui) => oui ? refusSol(V) || refusHelice(V) : "",
		agir: oui => ecrire("INTERACTIVE POINT GOAL:" + point, "percent", oui ? 100 : 0)
	});
	const capot = (nom, cle, variable) => ({
		nom: nom, ouvrir: "Open", fermer: "Close", mots: ["CLOSED", "OPEN"], pos: V => part(V[cle + "Pos"]), but: V => V[cle] > 0.5, ordre: (oui, l) => l.poser(cle, oui ? 1 : 0),
		refus: (V, oui) => oui ? refusSol(V) || refusHelice(V) : cle === "capotG" && V.bouchon > 0.001 ? "Refit the oil cap first." : "",
		agir: oui => ecrire(PRE + variable, "number", oui ? 1 : 0)
	});
	const AU_SOL = {
		cabine: porte("Cabin door", 0),
		pilote: porte("Pilot door", 1),
		coffre: porte("FWD baggage door", 2),
		issue: porte("Emergency exit", 3),
		capotG: capot("Left engine cowl", "capotG", "CAPOT_GAUCHE_OUVERT"),
		capotD: capot("Right engine cowl", "capotD", "CAPOT_DROIT_OUVERT"),
		cales: {
			nom: "Wheel chocks", ouvrir: "Place", fermer: "Remove", mots: ["REMOVED", "IN PLACE"], pos: V => V.cales > 0.5 ? 1 : 0, ordre: (oui, l) => l.poser("cales", oui ? 1 : 0),
			refus: (V, oui) => V.sol < 0.5 ? "Airplane in flight: command refused." : oui ? refusSol(V) || refusHelice(V) : "",
			/* la variable seule : l'evenement COVER_SET ne marche qu'a pied, hors de l'avion */
			agir: oui => ecrire("COVER ON:0", "bool", oui ? 1 : 0)
		},
		parc: {
			nom: "Ground power unit", ouvrir: "Connect", fermer: "Disconnect", mots: ["NOT CONNECTED", "CONNECTED"], pos: V => 0.6 * part(V.gpuApproche) + 0.4 * part(V.gpuCable), but: V => V.gpuDemande > 0.5, ordre: (oui, l) => l.poser("gpuDemande", oui ? 1 : 0),
			refus: (V, oui) => !oui ? "" : refusSol(V) || refusHelice(V) || (V.p4 > 0.01 ? "A simulator GPU is already connected." : ""),
			agir: oui => { const x = oui ? 1 : 0; ecrire(PRE + "GPU_DEMANDE", "number", x); ecrire(PRE + "GPU_BRANCHER", "number", x); }
		},
		oxygene: {
			nom: "Oxygen service door", ouvrir: "Open", fermer: "Close", mots: ["CLOSED", "OPEN"], pos: V => part(V.oxygenePos), but: V => V.oxygene > 0.5, ordre: (oui, l) => l.poser("oxygene", oui ? 1 : 0),
			refus: (V, oui) => oui ? refusSol(V) || refusHelice(V) : "",
			agir: oui => ecrire(PRE + "TRAPPE_OXYGENE_OUVERTE", "number", oui ? 1 : 0)
		}
	};

	/* ============================== 8. Entretien ============================== */

	/* pieces suivies : travail du contrat, nom, lecture (0 a 100 %), detail */
	const PIECES = [
		{ n: 1, nom: "Engine oil", bouton: "Fill", cles: ["uHuile"], u: V => V.uHuile <= 1 ? 50 * V.uHuile : borner(50 + (V.uHuile - 1) * 17.5, 0, 100), d: V => V.uHuile < 0.05 ? "full" : "-" + huile(V.uHuile) },
		{ n: 2, nom: "Tires  N / L / R", bouton: "Replace", cles: ["uPneuN", "uPneuG", "uPneuD"] },
		{ n: 3, nom: "Brakes  L / R", bouton: "Replace", cles: ["uFreinG", "uFreinD"] },
		{ n: 4, nom: "Battery", bouton: "Replace", cles: ["uBatt"] },
		{ n: 5, nom: "Starter generator", bouton: "Replace", cles: ["uDemar"] },
		{ n: 6, nom: "Spark igniters", bouton: "Replace", cles: ["uBougies"] },
		{ n: 7, nom: "Fuel filter", bouton: "Replace", cles: ["uFiltre"] },
		{ n: 8, nom: "Hydraulics, 100 h", bouton: "Inspect", cles: ["uHydrau"], d: V => { const h = Math.round(100 - borner(V.uHydrau, 0, 100)); return h < 1 ? "due" : "in " + h + " h"; } },
		{ n: 9, nom: "Compressor", bouton: "Wash", cles: ["uCompr"] },
		{ n: 10, nom: "Hot section", bouton: "Inspect", cles: ["uChaud"] },
		{ n: 11, nom: "Blade leading edges", bouton: "Repair", cles: ["uHelice"] }
	];
	const TRAVAUX = {
		1: "Engine oil filled", 2: "Tires replaced", 3: "Brake pads replaced", 4: "Battery replaced", 5: "Starter generator replaced", 6: "Spark igniters replaced",
		7: "Fuel filter replaced", 8: "Hydraulic inspection done", 9: "Compressor washed", 10: "Hot section inspection done", 11: "Blade leading edges repaired",
		12: "Exceedances cleared", 13: "Airplane restored to new", 99: "Everything reset to zero"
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

	/* ============================== 9 bis. SimBrief ============================== */

	/*
	 * Lit un plan de vol SimBrief, puis place sa charge dans l'avion. Rien n'est ecrit dans le simulateur ici : la page montre le resultat, puis l'ecrit.
	 * Forme des reponses et sources : ../recherche_simbrief.md, partie 6. Essais : essai/verifie_simbrief.js.
	 * L'identifiant SimBrief est personnel : il ne va que dans l'adresse de la demande, jamais dans un message, dans le journal ni dans le plan rendu.
	 *
	 * adresse(id)            adresse de la demande ; "" si l'identifiant n'est pas fait de 1 a 9 chiffres (0 = aucun)
	 * lire(texte)            { erreur: "" ou texte anglais court, plan: null ou Plan }
	 * attente()              ms a laisser passer avant la prochaine demande, 0 si elle peut partir
	 * telecharger(id, fini)  fini({ erreur, plan }) est appele une fois et une seule, toujours apres le retour de telecharger, meme apres une annulation ; rend la fonction qui annule
	 * repartir(opts)         voir au-dessus de la fonction
	 * controler(opts)        meme resultat pour une charge deja en place, sans rien deplacer : { postes (8 masses, lb), gallons, etapeLb, roulageLb }
	 *
	 * Plan : masses en livres, null pour toute donnee absente (en JavaScript null + null = 0 : verifier avant d'additionner). Textes sur une ligne, coupes a 2000 signes.
	 *   vol (indicatif), immat, type, date (fabrication du plan, s depuis 1970), uniteRecue ("lb" ou "kg"), route, niveau (ft), distance (nm, le long de la route), duree et bloc (s),
	 *   ventMoyen (kt, + de face), ecartIsa (deg C), passagers, massePassager (une personne, sans bagage), bagages (total), fret, charge (total annonce par le plan, a comparer),
	 *   depart, arrivee, degagement (le premier, ou null) : { icao, nom, piste, altitude (ft), lat, lon, metar, taf }
	 *   masses : { vide, sans, decollage, atterrissage, maxSans, maxDecollage, maxAtterrissage } ; ces limites sont celles du profil SimBrief, pas celles du manuel
	 *   carburant : { bloc (roulage compris), roulage, etape, degagement, reserve, imprevu, extra, mini (au decollage), atterrissage }
	 *   points : [{ nom, type, voie, niveau (ft), distance (nm, troncon qui finit au point), temps (s depuis le decollage), carburant (lb restant), cap (magnetique), ventDe, vent (kt) }], [] si absents
	 */
	const SimBrief = (function () {
		const ATTENTE = 20000, ECART = 5000;      /* ms : reponse attendue au plus, temps entre deux demandes au moins */
		/* gallons inutilisables de chaque reservoir [O 2.3.2] ; livres par gallon : valeur du jeu [M] et de chargement() ; l'echelle de la figure 6.4.4 du manuel donne 6,67 */
		const INUTILISABLE = 4.5, DENSITE = 6.7;
		const DIT = {
			identifiant: "Enter your SimBrief Pilot ID first", inconnu: "SimBrief does not know this Pilot ID", aucun: "No flight plan on SimBrief: generate one first",
			incomplet: "Flight plan without departure or destination", unite: "Flight plan without a weight unit", illisible: "SimBrief reply cannot be read", erreur: "SimBrief reported an error",
			reseau: "No connection to SimBrief", delai: "No reply from SimBrief after 20 s", occupe: "Download already in progress", annule: "Download canceled"
		};
		const refus = texte => ({ erreur: texte, plan: null });

		/* ---- lecture : json=1 (tout en texte, vides en {}) et json=v2 (listes directes, dates ISO, durees HH:MM:SS) ---- */
		const objet = x => x !== null && typeof x === "object" && !Array.isArray(x);
		const section = (o, nom) => objet(o[nom]) ? o[nom] : {};
		const premier = x => Array.isArray(x) ? x[0] : x;
		/* texte sur une seule ligne ; null si absent, vide, {} ou [] */
		function mot(x) {
			const t = typeof x === "string" ? x : typeof x === "number" && isFinite(x) ? String(x) : "";
			return t.replace(/[\u0000-\u001f\u007f\s]+/g, " ").trim().slice(0, 2000) || null;
		}
		/* nombre, ou texte qui n'est qu'un nombre ; P et M sont les signes des plans : "M010" = -10 = vent de face */
		function nombre(x) {
			if (typeof x === "number") { return isFinite(x) ? x : null; }
			const m = typeof x === "string" ? /^\s*([-+PM]?)(\d+\.?\d*|\.\d+)\s*$/.exec(x) : null;
			if (!m) { return null; }
			const n = Number(m[2]);
			return n > 0 && (m[1] === "-" || m[1] === "M") ? -n : n;
		}
		const positif = x => { const n = nombre(x); return n !== null && n >= 0 ? n : null; };
		function duree(x) {
			const m = typeof x === "string" ? /^\s*(\d{1,3}):([0-5]\d):([0-5]\d)\s*$/.exec(x) : null;
			return m ? Number(m[1]) * 3600 + Number(m[2]) * 60 + Number(m[3]) : positif(x);
		}
		/* secondes depuis 1970, ou ISO 8601 lu a la main : sans fuseau, les vieux moteurs ne sont pas d'accord entre eux ; ici c'est du temps universel */
		function instant(x) {
			const m = typeof x === "string" ? /^\s*(\d{4})-(\d\d)-(\d\d)[T ](\d\d):(\d\d)(?::(\d\d)(?:\.\d+)?)?\s*(?:Z|([-+])(\d\d):?(\d\d))?\s*$/i.exec(x) : null;
			if (!m) { const n = positif(x); return n !== null && n > 1e9 && n < 1e10 ? n : null; }
			const q = m.map(v => Number(v) || 0);
			if (q[2] < 1 || q[2] > 12 || q[3] < 1 || q[3] > 31 || q[4] > 23 || q[5] > 59 || q[6] > 59) { return null; }
			return Date.UTC(q[1], q[2] - 1, q[3], q[4], q[5], q[6]) / 1000 - (m[7] === "-" ? -1 : 1) * (q[8] * 3600 + q[9] * 60);
		}
		function terrain(a, metar, taf) {
			if (!objet(a) || !mot(a.icao_code)) { return null; }
			return {
				icao: mot(a.icao_code).toUpperCase(), nom: mot(a.name), piste: mot(a.plan_rwy), altitude: nombre(a.elevation), lat: nombre(a.pos_lat), lon: nombre(a.pos_long),
				metar: mot(a.metar) || mot(metar), taf: mot(a.taf) || mot(taf)
			};
		}

		function lire(texte) {
			let o = null;
			try { o = JSON.parse(texte); } catch (e) { return refus(DIT.illisible); }
			if (!objet(o) || !(o.fetch || o.origin)) { return refus(DIT.illisible); }
			const statut = mot(section(o, "fetch").status);
			if (statut && !/^success/i.test(statut)) { return refus(/unknown user/i.test(statut) ? DIT.inconnu : /no flight ?plan/i.test(statut) ? DIT.aucun : DIT.erreur); }
			const G = section(o, "general"), A = section(o, "aircraft"), W = section(o, "weights"), F = section(o, "fuel"), T = section(o, "times"), M = section(o, "weather");
			const depart = terrain(o.origin, M.orig_metar, M.orig_taf), arrivee = terrain(o.destination, M.dest_metar, M.dest_taf);
			if (!depart || !arrivee) { return refus(depart || arrivee ? DIT.incomplet : DIT.aucun); }
			/* sans unite, un chiffre peut etre faux du simple au double : pas de plan */
			const u = /^(lb|kg)s?$/i.exec(mot(section(o, "params").units) || "");
			if (!u) { return refus(DIT.unite); }
			const unite = u[1].toLowerCase(), lb = x => { const n = positif(x); return n === null ? null : unite === "kg" ? n / KILO : n; };

			/* cargo = bagages + fret, payload = passagers x masse + cargo (reponses du support, partie 6). Sans fret connu, tout le cargo est compte en bagages.
			   Si les deux nombres de passagers different, on garde celui qui retombe sur la charge annoncee */
			const cargo = lb(W.cargo), fret = lb(W.freight_added), charge = lb(W.payload), massePassager = lb(W.pax_weight), sac = lb(W.bag_weight), sacs = positif(W.bag_count);
			const prevus = positif(W.pax_count), reels = positif(W.pax_count_actual), ecart = n => Math.abs(n * massePassager + cargo - charge);
			const reelsMieux = prevus === null || (reels !== null && massePassager !== null && cargo !== null && charge !== null && ecart(reels) < ecart(prevus));
			const vent = nombre(G.avg_wind_comp), compagnie = (mot(G.icao_airline) || "") + (mot(G.flight_number) || "");
			let L = objet(o.navlog) ? o.navlog.fix : o.navlog;
			L = Array.isArray(L) ? L : [L];
			return {
				erreur: "",
				plan: {
					vol: mot(section(o, "atc").callsign) || compagnie || null, immat: mot(A.reg), type: mot(A.icaocode) || mot(A.icao_code), date: instant(section(o, "params").time_generated), uniteRecue: unite,
					depart: depart, arrivee: arrivee, degagement: terrain(premier(o.alternate), premier(M.altn_metar), premier(M.altn_taf)),
					route: mot(G.route), niveau: positif(G.initial_altitude), distance: positif(G.route_distance), duree: duree(T.est_time_enroute), bloc: duree(T.est_block),
					ventMoyen: vent === null ? null : 0 - vent, ecartIsa: nombre(G.avg_temp_dev),
					passagers: reelsMieux ? reels : prevus, massePassager: massePassager, bagages: cargo !== null && cargo >= fret ? cargo - fret : sacs !== null && sac !== null ? sacs * sac : null, fret: fret, charge: charge,
					masses: { vide: lb(W.oew), sans: lb(W.est_zfw), decollage: lb(W.est_tow), atterrissage: lb(W.est_ldw), maxSans: lb(W.max_zfw), maxDecollage: lb(W.max_tow), maxAtterrissage: lb(W.max_ldw) },
					carburant: {
						bloc: lb(F.plan_ramp), roulage: lb(F.taxi), etape: lb(F.enroute_burn), degagement: lb(F.alternate_burn), reserve: lb(F.reserve), imprevu: lb(F.contingency), extra: lb(F.extra),
						mini: lb(F.min_takeoff), atterrissage: lb(F.plan_landing)
					},
					points: L.filter(p => objet(p) && (mot(p.ident) || mot(p.name))).map(p => ({
						nom: mot(p.ident) || mot(p.name), type: mot(p.type), voie: mot(p.via_airway), niveau: nombre(p.altitude_feet), distance: positif(p.distance), temps: duree(p.time_total),
						carburant: lb(p.fuel_plan_onboard), cap: positif(p.heading_mag), ventDe: positif(p.wind_dir), vent: positif(p.wind_spd)
					}))
				}
			};
		}

		/* ---- telechargement ---- */
		let enCours = null, derniere = -ECART;

		function adresse(id) { return /^[1-9]\d{0,8}$/.test(String(id).trim()) ? "https://www.simbrief.com/api/xml.fetcher.php?userid=" + String(id).trim() + "&json=1" : ""; }

		/* ms a laisser passer avant la prochaine demande ; 0 : tout de suite */
		function attente() { const r = derniere + ECART - Date.now(); return r > 0 && r <= ECART ? r : 0; }

		function telecharger(id, fini) {
			let x = null, garde = 0, rendu = false;
			/* la premiere issue compte, les suivantes sont ignorees. fini est appele juste apres, jamais pendant l'appel de telecharger : la page recevrait sa reponse avant la fonction qui annule */
			const rendre = r => {
				if (rendu) { return; }
				rendu = true;
				clearTimeout(garde);
				if (enCours === rendre) { enCours = null; }
				setTimeout(() => fini(r), 0);
			};
			const couper = () => { if (x) { try { x.abort(); } catch (e) { /* deja finie */ } } };
			const annuler = () => { if (!rendu) { rendre(refus(DIT.annule)); couper(); } };
			const url = adresse(id), t = Date.now(), reste = derniere + ECART - t;
			if (!url || enCours || (reste > 0 && reste <= ECART)) {
				rendre(refus(!url ? DIT.identifiant : enCours ? DIT.occupe : "Wait " + Math.ceil(reste / 1000) + " s before the next download"));
				return annuler;
			}
			enCours = rendre;
			derniere = t;
			garde = setTimeout(() => { rendre(refus(DIT.delai)); couper(); }, ATTENTE);
			/* une erreur HTTP a aussi un corps : SimBrief y dit pourquoi. Sans code HTTP, il n'y a pas eu de reponse */
			const recu = () => {
				const code = x.status, r = code ? lire(x.responseText) : refus(DIT.reseau), sens = r.erreur && r.erreur !== DIT.illisible;
				rendre(!code || code === 200 || sens ? r : refus("SimBrief refused the request (HTTP " + code + ")"));
			};
			try {
				x = new XMLHttpRequest();
				x.onload = recu;
				x.onerror = recu;
				x.open("GET", url, true);
				x.send();      /* demande simple : aucun en-tete ajoute, sinon le navigateur pose une question prealable que SimBrief refuse */
			} catch (e) {
				rendre(refus(DIT.reseau));      /* le texte de l'erreur peut contenir l'adresse, donc l'identifiant : on ne le garde pas */
			}
			return annuler;
		}

		/* ---- repartition ---- */

		/* sortie du domaine du manuel, en % de corde : negative = trop avant, positive = trop arriere, 0 = dedans */
		function sortie(cg, w) {
			const a = interpoler(CENTRAGE_AVANT, w), b = interpoler(CENTRAGE_ARRIERE, w);
			return cg < a ? cg - a : cg > b ? cg - b : 0;
		}
		/* place dans la plage permise : 0 = au milieu, 1 = sur une limite */
		function decentrage(C) {
			const a = interpoler(CENTRAGE_AVANT, C.total), b = interpoler(CENTRAGE_ARRIERE, C.total);
			return Math.abs(2 * (C.cg - a) / (b - a) - 1);
		}
		/* la limite avant monte au-dessus de 7394 lb ; au roulage, tout ce haut du domaine est decale de 35 lb (meme regle que limites()) */
		const COUDE = CENTRAGE_AVANT[CENTRAGE_AVANT.length - 2][0], ROULAGE = MASSES.roulage - MASSES.decollage;
		const PALIERS = CENTRAGE_AVANT.concat(CENTRAGE_ARRIERE).map(q => q[0]);

		/*
		 * Etats de l'avion pour une charge P (8 postes, lb) : R roulage, T decollage, L atterrissage, Z sans carburant, et liste a controler.
		 * Le carburant qui se vide deplace le centrage (avertissement du manuel [O 2.5.4]) : on controle aussi les masses ou une limite change de pente. Entre deux de ces masses la limite est
		 * droite, et la pire sortie est toujours a un bout (verifie livre par livre dans les essais).
		 */
		function etudier(P, F, roulage, etape) {
			const etat = f => chargement({ s1: P[0], s2: P[1], s3: P[2], s4: P[3], s5: P[4], s6: P[5], s7: P[6], s8: P[7], masse: 0, gauche: f / DENSITE / 2, droite: f / DENSITE / 2 });
			const R = etat(F), T = etat(F - roulage), L = etat(F - roulage - etape), Z = etat(0);
			const S = [{ nom: "ramp", C: R, w: R.total > COUDE ? R.total - ROULAGE : R.total }, { nom: "takeoff", C: T, w: T.total }, { nom: "landing", C: L, w: L.total }, { nom: "zero fuel", C: Z, w: Z.total }];
			PALIERS.forEach(w => { if (w > Z.total && w < T.total) { S.push({ nom: "in flight", C: etat(w - Z.total), w: w }); } });
			return { R: R, T: T, L: L, Z: Z, S: S, pire: S.reduce((m, e) => Math.max(m, Math.abs(sortie(e.C.cg, e.w))), 0), milieu: Math.max(decentrage(T), decentrage(L)) };
		}

		/* depassements arrondis vers le haut : jamais "0 lb over" */
		const livres = masseHaut, gallonsUS = g => milliers(Math.ceil(nVolume(g) - 1e-6)) + " " + uniteVolume();
		const gens = n => n + (n > 1 ? " passengers" : " passenger");

		/*
		 * Entree : pilote, copilote (0 = siege libre), massePassager, bagages (fret compris), etapeLb, roulageLb en livres ; passagers = nombre ;
		 *   gallons = carburant UTILISABLE voulu, roulage compris : carburant.bloc / 6.7 pour un plan, chargement(V).carburant / 6.7 pour l'avion tel qu'il est.
		 *   Depuis un plan p : passagers p.passagers, massePassager p.massePassager, bagages p.bagages + p.fret, gallons p.carburant.bloc / 6.7, etapeLb p.carburant.etape, roulageLb p.carburant.roulage ;
		 *   pilote et copilote viennent de la tablette, SimBrief ne les donne pas. Une valeur null, negative ou qui n'est pas un nombre compte pour 0, et c'est dit.
		 * Sortie : postes = livres a ecrire dans PAYLOAD STATION WEIGHT:1 a :8 ;
		 *   gallons = [gauche, droite] a ECRIRE dans FUELSYSTEM TANK QUANTITY:1 et :2, avec les 4,5 gal inutilisables de chaque reservoir ; le jeu les relit SANS [M le 24/12/2026 : 84,05 ecrits,
		 *   79,55 relus]. Dans les masses, comme dans le manuel, ils font partie de l'avion vide ;
		 *   roulage, decollage, atterrissage, sans = chargement() a ces quatre moments ; hors = vrai si le centrage sort du domaine a un moment quelconque, meme en vol ;
		 *   alertes = ce qui n'est pas charge, puis les limites depassees ; notes = ce qui a ete fait.
		 * Choix, dans l'ordre : ne pas sortir du domaine du manuel, ou le moins possible ; laisser libre le siege copilote ; rester au milieu de la plage de centrage, au plus mauvais des deux
		 *   moments, decollage ou atterrissage ; partager entre la gauche et la droite. Toutes les places et tous les partages de 5 en 5 lb sont essayes.
		 */
		function repartir(opts) {
			const alertes = [], notes = [], jeu = toleranceMasse(), lu = cle => typeof opts[cle] === "number" && isFinite(opts[cle]) && opts[cle] >= 0 ? opts[cle] : null;
			const borne = (x, maxi, dire, tolere) => { if (x > maxi + (tolere || 1e-6)) { alertes.push(dire(x - maxi)); } return Math.min(x, maxi); };
			const trop = nom => d => nom + ": " + livres(d) + " over the seat limit (estimated), not loaded";

			/* ce qui peut entrer dans l'avion */
			const pilote = borne(lu("pilote") || 0, POSTES[0].max, trop("Pilot"), jeu), copilote = borne(lu("copilote") || 0, POSTES[1].max, trop("Copilot"), jeu);
			if (!pilote) { alertes.push("No pilot weight"); }
			const places = [2, 3, 4, 5].concat(copilote ? [] : [1]);
			let n = Math.round(lu("passagers") || 0), masse1 = lu("massePassager") || 0;
			if (n && !masse1) { alertes.push("No passenger weight: " + gens(n) + " not loaded"); n = 0; }
			if (n > places.length) { alertes.push(gens(n - places.length) + " without a seat, not loaded"); n = places.length; }
			if (n) { masse1 = borne(masse1, Math.min.apply(null, places.map(i => POSTES[i].max)), trop(n > 1 ? "Each passenger" : "Passenger"), jeu); }
			const ar = POSTES[6].max, av = POSTES[7].max, bagages = borne(lu("bagages") || 0, ar + av, d => "Baggage: " + livres(d) + " over the two compartments, not loaded", jeu);
			const Q = doser(lu, borne, alertes, notes, [["passagers", "No passenger count: none loaded"], ["bagages", "No baggage weight: none loaded"]]), utile = Q.utile, F = Q.F, roulage = Q.roulage, etape = Q.etape;

			/* part des bagages mise a l'avant : multiples de 5 lb, et les deux bouts de ce qui est possible */
			const a0 = Math.max(0, bagages - ar), a1 = Math.min(av, bagages), partages = [a0];
			for (let a = 5 * Math.floor(a0 / 5 + 1); a < a1; a += 5) { partages.push(a); }
			if (a1 > a0) { partages.push(a1); }

			let x = null;
			for (let c = 0; c < 1 << places.length; c++) {      /* un bit par place : 1 = occupee */
				const assis = places.filter((p, k) => c >> k & 1);
				if (assis.length !== n) { continue; }
				partages.forEach(a => {
					const P = [pilote, copilote, 0, 0, 0, 0, bagages - a, a];
					assis.forEach(p => { P[p] = masse1; });
					const E = etudier(P, F, roulage, etape), note = [E.pire, assis.indexOf(1) < 0 ? 0 : 1, E.milieu, Math.abs(P[0] - P[1] + P[2] - P[3] + P[4] - P[5])];
					let k = 0;
					while (x && k < 3 && Math.abs(note[k] - x.note[k]) < 1e-9) { k++; }
					if (!x || note[k] < x.note[k] - 1e-9) { x = { P: P, E: E, note: note, assis: assis }; }
				});
			}

			depassements(x.E, alertes);
			const E = x.E, P = x.P, rangee = (i, nom) => { const k = x.assis.filter(p => p === i || p === i + 1).length; return k ? [k + nom] : []; };
			if (n) { notes.push("Passengers: " + rangee(2, " mid").concat(rangee(4, " rear"), x.assis.indexOf(1) < 0 ? [] : ["1 in the copilot seat"]).join(", ")); }
			if (n && n < 5 && x.assis.indexOf(1) >= 0) { notes.push("Copilot seat used for the C.G., cabin seats free"); }
			if (bagages) { notes.push("Baggage: " + masse(P[7]) + " FWD, " + masse(P[6]) + " AFT"); }
			return rendre(P, E, utile, alertes, notes);
		}

		/* carburant : ce qui tient dans les reservoirs, puis ce qui est brule au roulage et en route */
		function doser(lu, borne, alertes, notes, absents) {
			const utile = borne(lu("gallons") || 0, 2 * RESERVOIR, d => "Fuel: " + gallonsUS(d) + " over the tanks, not loaded"), F = utile * DENSITE;
			if (lu("gallons") === null) { alertes.push("No fuel quantity: checked with empty tanks"); }
			absents.concat([["roulageLb", "No taxi fuel: takeoff checked at ramp weight"], ["etapeLb", "No trip fuel: landing checked at takeoff weight"]]).forEach(q => { if (lu(q[0]) === null) { notes.push(q[1]); } });
			const besoin = (lu("roulageLb") || 0) + (lu("etapeLb") || 0), roulage = Math.min(lu("roulageLb") || 0, F), etape = Math.min(lu("etapeLb") || 0, F - roulage);
			if (besoin > F + 0.5) { alertes.push("Fuel short by " + livres(besoin - F) + " for taxi and trip"); }
			return { utile: utile, F: F, roulage: roulage, etape: etape };
		}

		function depassements(E, alertes) {
			/* limites depassees. Au-dessus de 7394 lb la masse admise depend du centrage : 7394 lb a 23,8 %, 7615 lb a 34,4 % [O 2.5] */
			const admise = cg => interpoler(CENTRAGE_AVANT.slice(-2).map(q => [q[1], q[0]]), cg);
			[["Ramp", E.R, admise(E.R.cg) + ROULAGE, MASSES.roulage], ["Takeoff", E.T, admise(E.T.cg), MASSES.decollage], ["Landing", E.L, MASSES.atterrissage, 0], ["Zero fuel", E.Z, MASSES.sansCarburant, 0]].forEach(q => {
				if (q[1].total > q[2] + 1e-6) { alertes.push(q[0] + " weight " + livres(q[1].total - q[2]) + " over the limit (" + masse(q[2]) + (q[2] < q[3] - 0.5 ? " at this C.G.)" : ")")); }
			});
			[["forward", -1], ["aft", 1]].forEach(q => {
				const S = E.S.map(e => ({ nom: e.nom, d: q[1] * sortie(e.C.cg, q[1] < 0 ? Math.min(e.w, COUDE) : e.w) })).filter(e => e.d > 1e-6), noms = S.filter(e => e.nom !== "in flight").map(e => e.nom);
				if (S.length) { alertes.push("C.G. too far " + q[0] + " by " + dec(Math.ceil(10 * S.reduce((m, e) => Math.max(m, e.d), 0) - 1e-6) / 10, 1) + "%: " + (noms.length ? noms.join(", ") : "in flight, as fuel burns")); }
			});
		}

		function rendre(P, E, utile, alertes, notes) {
			const plein = utile / 2 + INUTILISABLE;
			notes.push("Fuel: " + dec(nVolume(utile / 2), 1) + " " + uniteVolume() + " usable in each tank, plus " + dec(nVolume(INUTILISABLE), 1) + " unusable");
			return { postes: P, gallons: [plein, plein], roulage: E.R, decollage: E.T, atterrissage: E.L, sans: E.Z, hors: E.pire > 1e-6, alertes: alertes, notes: notes };
		}

		/* charge deja en place : les memes controles, sans rien deplacer ni limiter ; une masse au-dessus du maximum du poste est annoncee */
		function controler(opts) {
			const alertes = [], notes = [], lu = cle => typeof opts[cle] === "number" && isFinite(opts[cle]) && opts[cle] >= 0 ? opts[cle] : null;
			const borne = (x, maxi, dire) => { if (x > maxi + 1e-6) { alertes.push(dire(x - maxi)); return maxi; } return x; };
			const P = POSTES.map((p, i) => { const w = opts.postes[i]; return typeof w === "number" && isFinite(w) && w > 0 ? w : 0; });
			P.forEach((w, i) => { if (w > POSTES[i].max + 0.5) { alertes.push(POSTES[i].nom + ": " + livres(w - POSTES[i].max) + " over the " + (i < 6 ? "seat limit (estimated)" : "compartment limit")); } });
			const Q = doser(lu, borne, alertes, notes, []), E = etudier(P, Q.F, Q.roulage, Q.etape);
			depassements(E, alertes);
			return rendre(P, E, Q.utile, alertes, notes);
		}

		return { adresse: adresse, lire: lire, attente: attente, telecharger: telecharger, repartir: repartir, controler: controler };
	})();


	/* ============================== 9 ter. Terrains, METAR, vent et calcul par piste ============================== */

	/* Noms d'appels, unites et codes releves le 24/12/2026 dans le code public de Microsoft (msfs-avionics-mirror, src/sdk/navigation) et dans la
	 * documentation SimConnect ; aucun code n'en est repris. Le jeu donne des metres, des degres, des caps vrais, la position du milieu de la piste
	 * et une longueur qui comprend les seuils decales. Ici tout est rendu en pieds. Origine des valeurs : [O] manuel, [E] estimation.
	 *
	 * Terrains.charger(icao, fini)       fini({ erreur, terrain })
	 * Terrains.proche(lat, lon, fini)    fini({ erreur, terrain, distance })   terrain dont une piste est la plus proche ; distance a cette piste, milles nautiques
	 * Terrains.metar(icao, fini)         fini({ erreur, metar })               metar : objet de lireMetar
	 * Terrains.preparer()                facultatif, peu apres l'allumage : le branchement prend 2 s, autant les gagner sur le premier appel
	 *   erreur : "" ou un texte a afficher, et alors terrain ou metar vaut null. fini est appele une seule fois, toujours apres le retour de l'appel. Chaque appel a 8 s pour etre branche, puis
	 *   8 s pour repondre, et la recherche au loin 8 s de plus : 8 s au plus quand le jeu est muet.
	 *
	 * terrain : { icao, nom, lat, lon, altitude (ft), fermees: ["13L"] (sens de piste fermes, absents de la liste), pistes: [
	 *   { nom ("09", "27L"), capVrai, capMagnetique (null si la declinaison manque), longueur (ft, toute la piste : roulage au decollage),
	 *     longueurAtterrissage (ft, apres le seuil decale), largeur (ft), surface (nom anglais), piste (indice dans PISTES, piste seche ; null : rien au manuel),
	 *     altitude (ft, au seuil), pente (%, + si elle monte dans ce sens ; null si inconnue), seuilDecale (ft), lat, lon (debut de la piste dans ce sens) } ] }
	 *
	 * pisteDuMoment(terrain, lat, lon, capVrai, enVol), lireMetar(texte), ventPiste(de, vent, capVrai, variable), altitudePression(altitude, qnh), calculPiste({...}) :
	 * decrits plus bas, chacun au-dessus de sa fonction. Rien d'autre ne sort de ce morceau. */
	const PistesOutils = (function () {
		const MARGE_MINI = 0.15;          /* [E] sous 15 % de marge, "juste" : usage des calculateurs (Navigraph), pas une valeur du manuel */
		const VENT_FACE_MAXI = 40;        /* kt de face comptes au plus : fin du graphique 5.7.1 [O] */
		const TRAVERS_DEMONTRE = 20;      /* kt [O 4.5.26 et 5.7.1] ; valeur demontree, que le manuel ne presente pas comme une limite [O 1.4.2] : une reserve, pas un refus */
		const VENT_ARRIERE_TRACE = 20;    /* kt d'arriere : fin du graphique 5.7.1 [O] ; au-dela, le calcul continue avec la meme regle et le dit */
		const FROID_DECOLLAGE = -40;      /* deg C [O 2.6.1] : temperature minimale au demarrage et au decollage */
		const ATTENTE = 130;              /* [E] m entre l'axe et un avion au point d'attente : 90 a 107,5 m a l'Annexe 14, un peu plus sur les terrains hauts */
		const FINALE = 15000;             /* [E] m : au-dela, un avion dans l'axe n'est plus "devant" la piste */

		/* surface dans le simulateur : [nom, indice dans PISTES si elle est seche]. null : le manuel ne donne aucun chiffre, ou l'avion n'a rien a y faire.
		 * Herbe sans precision : comptee "courte" (+10 %), entre les deux autres [E]. Neige : null, le roulage peut tripler [O 4.5.10]. Glace : "glissante" (+30 %) */
		const SURFACES = {
			0: ["Concrete", 0], 1: ["Grass", 2], 2: ["Water", null], 3: ["Bumpy grass", null], 4: ["Asphalt", 0], 5: ["Short grass", 2], 6: ["Long grass", 4], 7: ["Hard turf", 1],
			8: ["Snow", null], 9: ["Ice", 5], 10: ["Urban", null], 11: ["Forest", null], 12: ["Dirt", null], 13: ["Coral", null], 14: ["Gravel", null], 15: ["Oil-treated", null],
			16: ["Steel mats", null], 17: ["Bituminous", 0], 18: ["Brick", 0], 19: ["Macadam", 0], 20: ["Planks", null], 21: ["Sand", null], 22: ["Shale", null], 23: ["Tarmac", 0],
			24: ["Track", null], 26: ["Water", null], 27: ["Water", null], 28: ["Water", null], 29: ["Water", null], 30: ["Water", null], 31: ["Water", null], 32: ["Painted", 0]
		};
		const HERBES = [1, 2, 4];         /* indices de PISTES */

		const RADIAN = Math.PI / 180, METRES_PAR_DEGRE = 6371008.8 * RADIAN, POUCE_MERCURE = 33.863886;      /* hPa par pouce de mercure */
		const nombre = x => typeof x === "number" && isFinite(x), dixieme = x => Math.round(x * 10) / 10;

		/* ---- petites distances : la Terre est prise plate autour de la piste ---- */
		function pointVers(lat, lon, cap, m) {
			return { lat: lat + m * Math.cos(cap * RADIAN) / METRES_PAR_DEGRE, lon: lon + m * Math.sin(cap * RADIAN) / (METRES_PAR_DEGRE * Math.cos(lat * RADIAN)) };
		}
		/* position vue du debut d'une piste, en metres : le long de l'axe, puis a droite de l'axe */
		function surAxe(p, lat, lon) {
			const e = (((lon - p.lon + 540) % 360 + 360) % 360 - 180) * METRES_PAR_DEGRE * Math.cos((lat + p.lat) / 2 * RADIAN), n = (lat - p.lat) * METRES_PAR_DEGRE;
			const s = Math.sin(p.capVrai * RADIAN), c = Math.cos(p.capVrai * RADIAN);
			return { long: e * s + n * c, droite: e * c - n * s };
		}
		/* distance en metres jusqu'au trait de la piste */
		function distancePiste(p, lat, lon) {
			const a = surAxe(p, lat, lon), l = p.longueur * METRE, d = a.long < 0 ? -a.long : a.long > l ? a.long - l : 0;
			return Math.sqrt(d * d + a.droite * a.droite);
		}

		/* ============ terrains, lus dans le jeu ============ */
		const Terrains = (function () {
			const DELAI = 8000;             /* ms sans reponse du jeu : au-dela, l'appel rend une erreur */
			const BRANCHEMENT = 2000;       /* ms entre le branchement et la premiere demande, comme le code public */
			const GARDE = 30000;            /* ms pendant lesquelles un terrain en retard est encore attendu : l'erreur est deja rendue, mais il servira a la demande suivante */
			const LECTURE_PROCHE = 3000;    /* ms laissees a chacun des terrains voisins */
			const DEMANDE_PISTES = 64;      /* donnees voulues : les pistes, sans les procedures ni les parkings */
			const CLASSES = 2 + 4 + 32;     /* terrains a piste dure, a piste souple, prives ; ni hydrobases ni helisurfaces */
			const PRES = 10000, LOIN = 50 * 1852, VOISINS = 12;      /* rayons de recherche en metres, nombre de terrains */
			const LETTRES = ["", "L", "R", "C", "W", "A", "B"], POINTS = { 37: "N", 38: "NE", 39: "E", 40: "SE", 41: "S", 42: "SW", 43: "W", 44: "NW" };
			/* seuls ces textes arrivent a l'ecran ; toute autre erreur devient ILLISIBLE, et son detail va dans la console */
			const SANS_JEU = "Simulator airport data not available", MUET = "No answer from the simulator", ILLISIBLE = "Simulator data not readable", INCONNU = "Airport not found";

			const memoire = {};             /* terrains deja lus : une piste ne change pas pendant un vol */
			let pret = null, attentes = [];
			let session = null, numero = null, presents = {}, enCours = {}, arrivees = {};

			/* ---- appels ---- */
			const pont = () => typeof Coherent !== "undefined" && !!Coherent && typeof Coherent.call === "function";
			/* toujours une promesse, meme si l'appel leve une exception */
			function appeler() {
				const a = arguments;
				return new Promise(oui => { oui(Coherent.call.apply(Coherent, a)); });
			}
			/* une reponse et une seule ; tardif : menage a faire quand le jeu n'a pas repondu a temps ; compter : le delai repart de zero */
			function reponse(fini, cle, tardif) {
				let clos = false, minuterie = 0;
				const rendre = r => {
					if (clos) { return; }
					clos = true;
					clearTimeout(minuterie);
					setTimeout(() => fini(r), 0);
				};
				const refuser = texte => { const r = { erreur: texte }; r[cle] = null; rendre(r); };
				const echouer = e => {
					if (clos) { return; }
					if (e === SANS_JEU || e === MUET || e === INCONNU) { refuser(e); return; }
					console.error("TBM960_Tablette, airports: " + e);
					refuser(ILLISIBLE);
				};
				const compter = () => { if (clos) { return; } clearTimeout(minuterie); minuterie = setTimeout(() => { if (tardif) { tardif(); } refuser(MUET); }, DELAI); };
				compter();
				return { rendre: rendre, refuser: refuser, echouer: echouer, compter: compter };
			}
			/* une seule fois par page. Si le jeu ne rappelle jamais, l'essai est oublie et l'appel suivant recommence */
			function brancher() {
				if (pret) { return pret; }
				if (typeof RegisterViewListener !== "function" || !pont()) { return Promise.reject(SANS_JEU); }
				let relie = false;
				const essai = new Promise((oui, non) => {
					let ecouteur = null, rappele = false;
					const abonner = () => {
						if (relie || !rappele || !ecouteur) { return; }
						relie = true;
						ecouteur.on("SendAirport", terrainRecu);
						ecouteur.on("NearestSearchCompletedWithStruct", rechercheFinie);
						setTimeout(oui, BRANCHEMENT);
					};
					try {
						ecouteur = RegisterViewListener("JS_LISTENER_FACILITY", () => { rappele = true; abonner(); }, true);
						abonner();
					} catch (e) {
						relie = false;
						console.error("TBM960_Tablette, airports: " + e);
						non(SANS_JEU);
					}
				});
				const oublier = () => { if (!relie && pret === essai) { pret = null; } };
				pret = essai;
				essai.then(null, oublier);
				setTimeout(oublier, DELAI);
				return essai;
			}

			/* ---- un terrain ---- */
			/* structure du jeu, ou ancien code de 12 caracteres dont le nom commence au huitieme */
			const identDe = x => String(!x ? "" : typeof x === "string" ? x.substr(7) : x.ident).trim();

			function terrainRecu(f) {
				if (!f) { return; }
				/* un autre instrument a pu demander le meme terrain sans ses pistes : on attend le bon envoi */
				if (nombre(f.loadedDataFlags) && (f.loadedDataFlags & DEMANDE_PISTES) === 0) { return; }
				const ident = identDe(f.icaoStruct || f.icao);
				attentes = attentes.filter(a => {
					if (a.ident !== ident) { return true; }
					a.oui(f);
					return false;
				});
			}
			/* demande un terrain ; le jeu dit d'abord s'il existe, puis l'envoie par evenement */
			function demander(icao, delai) {
				return new Promise((oui, non) => {
					const a = { ident: identDe(icao), oui: oui }, laisser = raison => { attentes = attentes.filter(x => x !== a); non(raison); };
					attentes.push(a);
					setTimeout(() => laisser(MUET), delai);
					appeler("LOAD_AIRPORT_FROM_STRUCT", icao, DEMANDE_PISTES).then(existe => { if (existe === false) { laisser(INCONNU); } }, laisser);
				}).then(f => {
					const t = convertir(f);
					if (t.pistes.length) { memoire[t.icao] = t; }
					return t;
				});
			}
			function lire(ident) {
				if (memoire[ident]) { return Promise.resolve(memoire[ident]); }
				return demander({ __Type: "JS_ICAO", type: "A", region: "", airport: "", ident: ident }, GARDE).catch(e => {
					if (e !== INCONNU) { throw e; }
					/* refuse tel quel : la recherche par nom rend la structure exacte, s'il y en a une */
					return appeler("SEARCH_BY_IDENT_WITH_STRUCT", ident, 1, 10).then(l => {
						const s = (l || []).filter(x => x && x.type === "A" && identDe(x) === ident)[0];
						if (!s) { throw INCONNU; }
						return demander(s, GARDE);
					});
				});
			}

			/* ---- du jeu vers la tablette ---- */
			const pied = m => Math.round(m / METRE);
			const cap360 = c => { const x = Math.round(((c % 360) + 360) % 360 * 100) / 100; return x === 0 ? 360 : x; };

			/* "9" et le code 1 donnent "09L" */
			function nomPiste(texte, code) {
				const t = String(texte).trim().toUpperCase(), m = /^(\d{1,2})([LRCWAB]?)$/.exec(t), n = m ? Number(m[1]) : 0;
				return (n >= 1 && n <= 36 ? deux(n) : POINTS[n] || t || "?") + (LETTRES[code] || (m ? m[2] : ""));
			}
			/* un nom qui commence par "TT:" est une cle a traduire par le jeu */
			function nomTerrain(x, secours) {
				let s = typeof x === "string" ? x : "";
				if (s.indexOf("TT:") === 0) {
					try { s = typeof Utils !== "undefined" && Utils && Utils.Translate ? Utils.Translate(s) : ""; } catch (e) { s = ""; }
					if (typeof s !== "string" || s.indexOf("TT:") === 0) { s = ""; }
				}
				return s.trim() || secours;
			}
			function convertir(f) {
				const ident = identDe(f.icaoStruct || f.icao), sol = nombre(f.altitude) ? f.altitude : null, decl = nombre(f.magvar) ? f.magvar : null;
				const T = { icao: ident, nom: nomTerrain(f.name, ident), lat: f.lat, lon: f.lon, altitude: sol === null ? null : pied(sol), pistes: [], fermees: [] };
				(f.runways || []).forEach(q => {
					if (!(q.length > 0) || !nombre(q.direction) || !nombre(q.latitude) || !nombre(q.longitude)) { return; }
					const milieu = nombre(q.elevation) ? q.elevation : sol, surface = SURFACES[q.surface] || ["Unknown", null];
					/* un seuil a zero juste alors que la piste est ailleurs : donnee absente. On prend l'altitude du milieu, et la pente est inconnue.
					 * Pente entre les deux seuils, longueur prise sans les seuils decales : meme convention que le code public */
					const seuils = [q.primaryElevation, q.secondaryElevation], connus = seuils.every(x => nombre(x) && !(x === 0 && Math.abs(milieu) > 5));
					const decales = [q.primaryThresholdLength, q.secondaryThresholdLength].map(x => x > 0 ? x : 0), entre = q.length - decales[0] - decales[1];
					String(q.designation || "?").split("-").slice(0, 2).forEach((texte, i) => {
						const nom = nomPiste(texte, i ? q.designatorCharSecondary : q.designatorCharPrimary), cap = q.direction + 180 * i;
						if ((i ? q.secondaryClosed : q.primaryClosed) === true) { T.fermees.push(nom); return; }
						const debut = pointVers(q.latitude, q.longitude, cap + 180, q.length / 2), alt = connus ? seuils[i] : milieu;
						T.pistes.push({
							nom: nom, capVrai: cap360(cap), capMagnetique: decl === null ? null : cap360(cap - decl),      /* declinaison positive vers l'est */
							longueur: pied(q.length), longueurAtterrissage: pied(q.length - decales[i]), largeur: q.width > 0 ? pied(q.width) : 0,
							surface: surface[0], piste: surface[1], altitude: alt === null ? null : pied(alt),
							pente: connus && entre > 0 ? Math.round((seuils[1 - i] - seuils[i]) / entre * 10000) / 100 || 0 : null,      /* jamais -0 */
							seuilDecale: pied(decales[i]), lat: debut.lat, lon: debut.lon
						});
					});
				});
				/* par numero, puis L, C, R */
				const cle = p => p.nom.replace("C", "M");
				T.pistes.sort((a, b) => cle(a) < cle(b) ? -1 : cle(a) > cle(b) ? 1 : 0);
				return T;
			}

			/* ---- terrain le plus proche ---- */
			/* une seule session : le jeu la garde jusqu'a la fin du vol, et n'envoie que ce qui a change depuis la recherche precedente */
			function ouvrirSession() {
				if (!session) {
					const s = appeler("START_NEAREST_SEARCH_SESSION_WITH_STRUCT", 1).then(id => {
						numero = id;
						appeler("SET_NEAREST_AIRPORT_FILTER", id, 0, CLASSES).then(null, () => { });
						return id;
					});
					session = s;
					s.then(null, () => { if (session === s) { session = null; } });
				}
				return session;
			}
			function oublierSession() { session = null; numero = null; presents = {}; enCours = {}; arrivees = {}; }

			function rechercheFinie(r) {
				if (!r || r.sessionId !== numero) { return; }
				(r.removed || []).forEach(x => { delete presents[identDe(x)]; });
				(r.added || []).forEach(x => { presents[identDe(x)] = x; });
				const liste = Object.keys(presents).map(k => presents[k]), suite = enCours[r.searchId];
				/* l'evenement peut devancer la reponse qui donne le numero de la recherche */
				if (suite) { delete enCours[r.searchId]; suite(liste); } else { arrivees[r.searchId] = liste; }
			}
			function chercher(lat, lon, rayon) {
				return ouvrirSession().then(id => appeler("SEARCH_NEAREST", id, lat, lon, rayon, VOISINS)).then(n => {
					if (arrivees[n]) { const l = arrivees[n]; delete arrivees[n]; return l; }
					return new Promise(oui => { enCours[n] = oui; });
				});
			}
			/* le point de reference d'un grand terrain peut etre plus loin que le petit terrain d'a cote : on compare les pistes elles-memes */
			function meilleur(liste, lat, lon) {
				const un = s => memoire[identDe(s)] ? Promise.resolve(memoire[identDe(s)]) : demander(s, LECTURE_PROCHE).catch(e => {
					if (e !== MUET && e !== INCONNU) { console.error("TBM960_Tablette, airport " + identDe(s) + ": " + e); }
					return null;
				});
				return Promise.all(liste.map(un)).then(l => {
					let r = null;
					l.forEach(t => {
						if (!t || !t.pistes.length) { return; }
						const d = Math.min.apply(null, t.pistes.map(p => distancePiste(p, lat, lon)));
						if (!r || d < r.d) { r = { t: t, d: d }; }
					});
					return r;
				});
			}

			/* ---- ce que la page appelle ---- */
			const code = x => String(x === null || x === undefined ? "" : x).trim().toUpperCase(), valable = c => /^[A-Z0-9]{2,8}$/.test(c), A_SAISIR = "Enter a valid airport code";

			function charger(icao, fini) {
				const ident = code(icao), r = reponse(fini, "terrain");
				if (!valable(ident)) { r.refuser(A_SAISIR); return; }
				(memoire[ident] ? Promise.resolve() : brancher().then(r.compter)).then(() => lire(ident)).then(t => {
					if (t.pistes.length) { r.rendre({ erreur: "", terrain: t }); } else { r.refuser(t.fermees.length ? "All runways closed at " + ident : "No runway at " + ident); }
				}).catch(e => { if (e === INCONNU) { r.refuser("Airport " + ident + " not found"); } else { r.echouer(e); } });
			}

			function proche(lat, lon, fini) {
				const r = reponse(fini, "terrain", oublierSession);
				if (!nombre(lat) || !nombre(lon) || Math.abs(lat) > 90 || Math.abs(lon) > 180) { r.refuser("Airplane position not available"); return; }
				const essai = rayon => chercher(lat, lon, rayon).then(l => meilleur(l, lat, lon));
				brancher().then(r.compter).then(() => essai(PRES)).then(x => { if (x) { return x; } r.compter(); return essai(LOIN); }).then(x => {
					if (x) { r.rendre({ erreur: "", terrain: x.t, distance: dixieme(x.d / 1852) }); } else { r.refuser("No airport within 50 NM"); }
				}).catch(r.echouer);
			}

			function metar(icao, fini) {
				const ident = code(icao), r = reponse(fini, "metar");
				if (!valable(ident)) { r.refuser(A_SAISIR); return; }
				brancher().then(r.compter).then(() => appeler("GET_METAR_BY_IDENT", ident)).then(m => {
					const x = metarDuJeu(m);
					if (x) { r.rendre({ erreur: "", metar: x }); } else { r.refuser("No METAR for " + ident); }
				}).catch(r.echouer);
			}
			/* le jeu rend un objet : le texte d'abord, puis ses champs pour ce que le texte ne dit pas ; null s'il n'y a rien d'utile */
			function metarDuJeu(m) {
				if (!m || m.icao === "") { return null; }
				const x = lireMetar(typeof m === "string" ? m : m.metarString), vitesse = [1, 3600 / 1852, 1000 / 1852][m.windSpeedUnits];
				if (x.vent === null && m.windSpeed >= 0 && vitesse) {
					x.vent = dixieme(m.windSpeed * vitesse);
					x.variable = m.vrb === true;
					x.de = !x.variable && x.vent > 0 && m.windDir >= 0 ? m.windDir : null;
					x.rafales = m.gust > 0 ? dixieme(m.gust * vitesse) : null;
				}
				if (x.temperature === null && m.temp > -100) { x.temperature = m.temp; }
				if (x.rosee === null && m.dew > -100) { x.rosee = m.dew; }
				if (x.qnh === null) { x.qnh = m.altimeterQ > 850 ? m.altimeterQ : m.altimeterA > 25 ? dixieme(m.altimeterA * POUCE_MERCURE) : null; }
				if (!x.station && m.icao) { x.station = String(m.icao); }
				return x.vent === null && x.temperature === null && x.qnh === null ? null : x;
			}

			return { charger: charger, proche: proche, metar: metar, preparer: () => { brancher().then(null, () => { }); } };
		})();

		/* ============ METAR ============
		 * rend { station, heure ("1700Z"), de (deg vrai) ou null, vent (kt), rafales ou null, variable (VRB), secteur ([de, a], annonce mais non compte) ou null,
		 * temperature, rosee (deg C), qnh (hPa), visibilite (m ; 10000 pour "10 km ou plus"), texte }. null pour ce qui manque. Calme : vent 0 et de null.
		 * Ni la tendance ni les remarques ne comptent */
		function lireMetar(texte) {
			const brut = String(texte === null || texte === undefined ? "" : texte).replace(/\s+/g, " ").replace(/^ | ?=? ?$/g, "");
			const r = { station: "", heure: "", de: null, vent: null, rafales: null, variable: false, secteur: null, temperature: null, rosee: null, qnh: null, visibilite: null, texte: brut };
			const mots = brut.toUpperCase().split(/ (?:RMK|TEMPO|BECMG|NOSIG|INTER|PROB\d\d|FM\d{4,6})(?: |$)/)[0].split(" ");
			const degres = s => /^M?\d/.test(s || "") ? (s.charAt(0) === "M" ? -Number(s.slice(1)) || 0 : Number(s)) : null;
			const vitesse = (s, unite) => dixieme(Number(s.replace("P", "")) * (unite === "MPS" ? 3600 / 1852 : unite === "KMH" ? 1000 / 1852 : 1));
			let lu = false;      /* temperature deja lue, meme si elle manque ("//") */
			mots.forEach((m, i) => {
				let x;
				if ((x = /^\d\d(\d{4}Z)$/.exec(m))) {
					if (!r.heure) { r.heure = x[1]; r.station = /^[A-Z][A-Z0-9]{3}$/.test(mots[i - 1] || "") ? mots[i - 1] : ""; }
				} else if ((x = /^(\d{3}|VRB|\/\/\/)(P?\d{2,3})(?:G(P?\d{2,3}))?(KT|MPS|KMH)$/.exec(m))) {
					if (r.vent !== null) { return; }
					r.vent = vitesse(x[2], x[4]);
					r.variable = x[1] === "VRB";
					r.de = r.vent > 0 && /^\d/.test(x[1]) ? Number(x[1]) : null;
					r.rafales = x[3] ? vitesse(x[3], x[4]) : null;
				} else if ((x = /^(\d{3})V(\d{3})$/.exec(m))) {
					if (!r.secteur) { r.secteur = [Number(x[1]), Number(x[2])]; }
				} else if (m === "CAVOK") {
					if (r.visibilite === null) { r.visibilite = 10000; }
				} else if ((x = /^(\d{4})(?:NDV|NE|NW|SE|SW|[NSEW])?$/.exec(m))) {
					/* la premiere est la visibilite dominante ; celles qui suivent sont celles d'un secteur */
					if (r.visibilite === null) { r.visibilite = x[1] === "9999" ? 10000 : Number(x[1]); }
				} else if ((x = /^[MP]?(\d{1,2})(?:\/(\d{1,2}))?SM$/.exec(m))) {
					/* milles terrestres ; "1 1/2SM" est ecrit en deux mots */
					const entier = Number(x[2]) > 0 && /^\d$/.test(mots[i - 1] || "") ? Number(mots[i - 1]) : 0;
					if (r.visibilite === null) { r.visibilite = Math.round((entier + Number(x[1]) / (Number(x[2]) || 1)) * 1609.344); }
				} else if ((x = /^(M?\d{1,2}|\/\/|XX)\/(M?\d{1,2}|\/\/|XX)?$/.exec(m))) {
					if (!lu) { lu = true; r.temperature = degres(x[1]); r.rosee = degres(x[2]); }
				} else if ((x = /^Q(\d{4})$/.exec(m))) {
					if (r.qnh === null && x[1] > 850 && x[1] < 1100) { r.qnh = Number(x[1]); }
				} else if ((x = /^A(\d{4})$/.exec(m))) {
					if (r.qnh === null && x[1] > 2500 && x[1] < 3250) { r.qnh = dixieme(x[1] / 100 * POUCE_MERCURE); }
				}
			});
			return r;
		}

		/* ============ vent et altitude ============ */

		/* composantes sur une piste : { axe (+ de face), travers (valeur absolue), cote ("L", "R" ou "") }. Vent inconnu : axe et travers null.
		 * Vent variable, ou sans direction : le pire cas pour chacune, tout arriere pour les distances et tout de travers pour la limite */
		function ventPiste(de, vent, capVrai, variable) {
			if (!nombre(vent) || !nombre(capVrai)) { return { axe: null, travers: null, cote: "" }; }
			if (vent === 0) { return { axe: 0, travers: 0, cote: "" }; }
			if (variable || !nombre(de)) { return { axe: -vent, travers: vent, cote: "" }; }
			const a = (de - capVrai) * RADIAN, t = vent * Math.sin(a);
			return { axe: vent * Math.cos(a), travers: Math.abs(t), cote: Math.abs(t) < 0.5 ? "" : t > 0 ? "R" : "L" };
		}

		/* altitude en ft et QNH en hPa, atmosphere type : 288,15 K, 6,5 K par km, 1013,25 hPa. null s'il manque une valeur */
		function altitudePression(altitude, qnh) {
			if (!nombre(altitude) || !(qnh > 0)) { return null; }
			return altitude + 288.15 / 0.0065 / METRE * (1 - Math.pow(qnh / 1013.25, 287.05287 * 0.0065 / 9.80665));
		}

		/* ============ piste sur laquelle, ou devant laquelle, se trouve l'avion ============
		 * Dans l'ordre : sur la piste, dans le sens ou il regarde ; sur la piste mais en travers, le seuil le plus proche ; au point d'attente, nez vers la piste, le
		 * seuil le plus proche ; avant le seuil et dans l'axe (alignement ou finale). Sinon null.
		 * enVol, facultatif : true ne garde que l'axe (survoler une piste en travers n'est pas y etre), false ne garde l'axe qu'aux abords du seuil */
		function pisteDuMoment(terrain, lat, lon, capVrai, enVol) {
			if (!terrain || !terrain.pistes || !nombre(lat) || !nombre(lon) || !nombre(capVrai)) { return null; }
			let choix = null, note = Infinity;
			const retenir = (p, n) => { if (n < note) { note = n; choix = p; } };
			terrain.pistes.forEach(p => {
				const a = surAxe(p, lat, lon), l = p.longueur * METRE, demi = Math.max(15, p.largeur * METRE / 2 + 5), loin = Math.abs(a.droite), recul = -a.long;
				const tourne = (capVrai - p.capVrai) * RADIAN, face = Math.cos(tourne);
				if (enVol !== true && recul <= 100 && a.long <= l + 100) {
					if (loin <= demi) {
						if (face >= 0.5) { retenir(p, 1 - face); } else if (face > -0.5) { retenir(p, 10 + a.long / 1000); }
					/* le nez doit pointer vers l'axe, a 30 degres au moins de la parallele. Les deux sens d'une piste ont le meme ecart : le seuil le plus proche l'emporte */
					} else if (loin <= ATTENTE && Math.sin(tourne) * (a.droite > 0 ? -1 : 1) >= 0.5) { retenir(p, 100 + loin + a.long / 100); }
				}
				/* dans l'axe a 30 degres pres, avec une tolerance laterale de 5 % de la distance ; en vol, l'avion peut deja etre au-dessus de la piste */
				if (face >= 0.86 && recul <= (enVol === false ? 150 : FINALE) && (enVol === true ? a.long <= l : recul > 0) && loin <= demi + 0.05 * Math.max(0, recul)) { retenir(p, 1000 + loin); }
			});
			return choix;
		}

		/* ============ decollage ou atterrissage sur une piste ============
		 * C : { sens ("decollage" ou "atterrissage"), masse (lb), alt (altitude-pression, ft), temp (deg C), axe (kt, + de face), travers (kt), piste (indice dans PISTES),
		 *       separateur, longueur (ft, celle qui sert : piste.longueur au decollage, piste.longueurAtterrissage a l'atterrissage), pente (%) }
		 * rend { refus ("" ou la raison ; alors aucun chiffre), vr, v50, roulage, d50, couple, vz (decollage), vapp, vtoucher, vs (atterrissage), longueur,
		 *        margeRoulage, marge (longueur - d50), margePourcent (marge en % de d50), etat ("bon", "juste", "non" ; "" si la longueur de piste manque),
		 *        limites (ce qui empeche d'etre "bon"), graves (les premieres de ces limites, qui font "non" : piste trop courte, trop froid pour decoller ; les autres sont des reserves),
		 *        notes (ce qui n'est pas compte, ou compte au plus prudent), pente }. null pour ce qui manque.
		 * vz : montee initiale au decollage, remise des gaz a l'atterrissage, a la vitesse iasRemise. Tout vient de performances(), donc des tableaux 5.6.1, 5.9, 5.10.1, 5.10.10 et 5.14 */
		function calculPiste(C) {
			const decolle = C.sens !== "atterrissage", longueur = C.longueur > 0 ? C.longueur : null, pente = nombre(C.pente) ? C.pente : null;
			const r = {
				refus: "", vr: null, v50: null, roulage: null, d50: null, couple: null, vz: null, iasRemise: null, vapp: null, vtoucher: null, vs: null,
				longueur: longueur, margeRoulage: null, marge: null, margePourcent: null, etat: "non", limites: [], graves: 0, notes: [], pente: pente
			};
			const travers = nombre(C.travers) ? Math.abs(C.travers) : 0, graves = [], reserves = [], juger = () => { r.limites = graves.concat(reserves); r.graves = graves.length; };
			if (decolle && C.temp < FROID_DECOLLAGE) { graves.push("Below " + FROID_DECOLLAGE + " \u00b0C: takeoff not allowed"); }
			if (travers > TRAVERS_DEMONTRE + 0.05) { reserves.push("Crosswind " + travers.toFixed(travers < TRAVERS_DEMONTRE + 1 ? 1 : 0) + " kt, above the " + TRAVERS_DEMONTRE + " kt demonstrated"); }
			if (C.axe < -VENT_ARRIERE_TRACE - 0.05) { reserves.push("Tailwind above " + VENT_ARRIERE_TRACE + " kt: beyond the manual chart"); }
			juger();

			r.refus = !(C.masse > 0) ? "Weight missing" : !nombre(C.alt) ? "Pressure altitude missing" : !nombre(C.temp) ? "Temperature missing" : !nombre(C.axe) ? "Wind missing" :
				!PISTES[C.piste] ? "No figure in the manual for this surface" : "";
			if (r.refus) { return r; }

			const separateur = !!C.separateur, face = Math.min(C.axe, VENT_FACE_MAXI);
			const P = performances({ masse: C.masse, alt: C.alt, temp: C.temp, vent: face, piste: C.piste, separateur: separateur }), t = decolle ? P.decollage : P.atterrissage;
			if (t.refus) { r.refus = t.refus; return r; }
			r.roulage = t.roulage;
			r.d50 = t.d50;
			const montee = [];      /* remarques sur la montee : apres celles qui touchent la distance */
			if (decolle) {
				r.vr = t.vr;
				r.v50 = t.v50;
				r.couple = t.trq;
				if (!P.montee.refus) { r.vz = P.montee.vz; if (P.montee.garde.length) { montee.push("Climb: figures for " + P.montee.garde.join(", ")); } }
				else { montee.push(separateur ? "No climb rate in the manual with INERT SEP on" : "Climb rate: outside the manual table"); }
			} else {
				if (!P.remise.refus) { r.vz = P.remise.vz; r.iasRemise = P.remise.ias; if (P.remise.garde.length) { montee.push("Go-around: figures for " + P.remise.garde.join(", ")); } }
				else { montee.push(separateur ? "No go-around climb in the manual with INERT SEP on" : "Go-around climb: outside the manual table"); }
				r.vapp = t.vapp;
				r.vtoucher = t.vtoucher;
				r.vs = t.vs;
			}

			/* sous le bas des tableaux, performances() garde leur premiere ligne : c'est plus prudent, et c'est dit */
			const T = (decolle ? MANUEL.decollage : MANUEL.atterrissage)[0];
			if (C.masse < T.lb - 0.5) { r.notes.push("Below " + masse(T.lb) + ": figures for " + masse(T.lb)); }
			if (C.alt < T.alt[0] - 0.5) { r.notes.push("Below sea level: figures for sea level"); }
			if (P.ecartIsa < T.isa[0] - 0.05) { r.notes.push("Colder than ISA " + T.isa[0] + ": figures for ISA " + T.isa[0]); }
			if (C.axe > face) { r.notes.push("Headwind counted up to " + face + " kt only"); }
			if (pente !== null && Math.abs(pente) >= 0.05) { r.notes.push("Slope " + (pente > 0 ? "+" : "-") + Math.abs(pente).toFixed(1) + "% not counted: no figure in the manual"); }
			if (!separateur && HERBES.indexOf(C.piste) >= 0) { r.notes.push("Grass: the manual calls for INERT SEP on"); }      /* [O 4.5.27] */
			r.notes = r.notes.concat(montee);

			if (longueur === null) { r.etat = graves.length ? "non" : ""; return r; }
			r.margeRoulage = longueur - r.roulage;
			r.marge = longueur - r.d50;
			r.margePourcent = r.marge / r.d50 * 100;
			if (r.marge < 0) { graves.unshift("Runway too short by " + distance(-r.marge)); }
			else if (r.marge < MARGE_MINI * r.d50) { reserves.unshift("Margin " + Math.floor(r.margePourcent) + "%, below " + Math.round(MARGE_MINI * 100) + "%"); }
			juger();
			r.etat = graves.length ? "non" : reserves.length ? "juste" : "bon";
			return r;
		}

		return { Terrains: Terrains, pisteDuMoment: pisteDuMoment, lireMetar: lireMetar, ventPiste: ventPiste, altitudePression: altitudePression, calculPiste: calculPiste };
	})();
	const Terrains = PistesOutils.Terrains, pisteDuMoment = PistesOutils.pisteDuMoment, lireMetar = PistesOutils.lireMetar, ventPiste = PistesOutils.ventPiste,
		altitudePression = PistesOutils.altitudePression, calculPiste = PistesOutils.calculPiste;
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
	/* ============================== 9 quinquies. Saisie et dessins communs a plusieurs pages ============================== */

	/* boutons cote a cote, un seul choisi */
	class Choix {
		constructor(parent, x, y, l, h, nom, textes, action, taille) {
			const n = textes.length, k = Math.floor((l - 8 * (n - 1)) / n);
			this.b = textes.map((t, i) => new Bouton(parent, x + i * (k + 8), y, k, h, nom + "-" + (i + 1), t, () => action(i), "", taille || "t26"));
		}
		/* gris(i), facultatif : vrai si ce choix n'a pas encore de donnees */
		mettre(n, gris) { this.b.forEach((b, i) => b.etat.mettre(i === n ? "choisi" : gris && gris(i) ? "gris" : "")); }
	}

	/* une valeur a regler : moins, le nom et la valeur (un appui ouvre le clavier), plus. Sans pas : la case seule */
	class Saisie {
		constructor(parent, x, y, l, h, nom, titre, pas, ouvrir) {
			const m = pas ? 72 : 0, k = l - 2 * m;
			if (pas) { new Bouton(parent, x, y, 64, h, nom + "-moins", "-", () => pas(-1)); new Bouton(parent, x + l - 64, y, 64, h, nom + "-plus", "+", () => pas(1)); }
			const e = boite(parent, "btn champ", x + m, y, k, h);
			e.setAttribute("nom", nom);
			this.etat = new Etat(e);
			this.titre = new Texte(e, "t24 leg c", 0, Math.round(h / 2) - 32, k - 4, 28, titre);
			this.v = new Texte(e, "t28 gras c", 0, Math.round(h / 2) - 7, k - 4, 32);
			toucher(e, ouvrir);
		}
	}

	/* clavier dessine, par-dessus la page : une tablette n'en a pas d'autre. Une seule saisie a la fois ; rien ne change avant OK.
	 * ouvrir({ titre, unite, texte (valeur du moment), aide, code (lettres et chiffres), signe, point, longueur, autre: [texte, action], valider(texte) }) ; valider rend "" ou la raison du refus */
	class Clavier {
		constructor(racine) {
			this.voile = boite(racine, "voile clavier", 196, 72, 1268, 912);
			this.vu = new Vu(this.voile, false);
			this.formes = {};
			this.ouvert = false;
		}
		dessiner(code) {
			const l = code ? 1188 : 640, h = code ? 660 : 780, c = boite(this.voile, "question", Math.round((1268 - l) / 2), Math.round((912 - h) / 2), l, h), v = new Vu(c, false), xv = code ? 334 : 40, lv = code ? 520 : 560;
			const f = { vu: v, titre: new Texte(c, "t32 gras c", 20, 16, l - 44, 44) }, cadre = boite(c, "afficheur", xv, 70, lv, 84);
			f.valeur = new Texte(cadre, "t48 gras c", 60, 8, lv - 124, 64);
			f.unite = new Texte(cadre, "t28 leg d", lv - 104, 22, 80, 40);
			f.aide = new Texte(c, "t24 c", 20, 162, l - 44, 34);
			const touche = (x, y, lt, ht, nom, texte, action, classe) => new Bouton(c, x, y, lt, ht, "clavier-" + nom, texte, action, classe, "t32"), chiffre = t => () => this.taper(t);
			if (code) {
				["1234567890", "QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"].forEach((r, j) => r.split("").forEach((t, i) => touche(29 + i * 113, 206 + j * 88, 105, 80, t, t, chiffre(t))));
				touche(29 + 9 * 113, 206 + 2 * 88, 105, 80, "retour", "Del", () => this.retour());
				touche(29 + 7 * 113, 206 + 3 * 88, 331, 80, "tout", "Clear", () => this.vider());
				touche(29, 566, 557, 72, "annuler", "Cancel", () => this.fermer());
				touche(602, 566, 557, 72, "ok", "OK", () => this.valider(), "danger");
			} else {
				["123", "456", "789"].forEach((r, j) => r.split("").forEach((t, i) => touche(40 + i * 190, 204 + j * 92, 180, 84, t, t, chiffre(t))));
				touche(230, 204 + 3 * 92, 180, 84, "0", "0", chiffre("0"));
				f.signe = touche(40, 204 + 3 * 92, 180, 84, "signe", "+/-", () => this.inverser());
				f.point = touche(40, 204 + 3 * 92, 180, 84, "point", ".", () => this.taper("."));
				touche(420, 204 + 3 * 92, 180, 84, "retour", "Del", () => this.retour());
				f.autre = new Bouton(c, 40, 204 + 4 * 92, 560, 68, "clavier-autre", "", () => { const a = this.o.autre; this.fermer(CHANGE); a[1](); }, "", "t26");
				touche(40, 688, 275, 72, "annuler", "Cancel", () => this.fermer());
				touche(325, 688, 275, 72, "ok", "OK", () => this.valider(), "danger");
				f.toutVu = new Vu(touche(40, 204 + 3 * 92, 180, 84, "tout", "Clear", () => this.vider()).e, false);
				f.signeVu = new Vu(f.signe.e, false); f.pointVu = new Vu(f.point.e, false); f.autreVu = new Vu(f.autre.e, false);
			}
			return f;
		}
		ouvrir(o) {
			const g = o.code ? "code" : "nombre";
			if (!this.formes[g]) { this.formes[g] = this.dessiner(!!o.code); }
			for (const k in this.formes) { this.formes[k].vu.mettre(k === g); }
			const f = this.f = this.formes[g];
			this.o = o;
			this.texte = o.texte || "";
			this.neuf = true;                      /* la premiere touche remplace la valeur affichee */
			f.titre.mettre(o.titre);
			f.unite.mettre(o.unite || "");
			f.aide.mettre(o.aide || "", "leg");
			if (!o.code) { f.signeVu.mettre(!!o.signe); f.pointVu.mettre(!!o.point && !o.signe); f.toutVu.mettre(!o.signe && !o.point); f.autreVu.mettre(!!o.autre); if (o.autre) { f.autre.mettre(o.autre[0]); } }
			this.ouvert = true;
			ecranChange();
			this.montrer();
			this.vu.mettre(true);
		}
		fermer(duree) { if (this.ouvert) { ecranChange(duree || CHANGE_LONG); } this.ouvert = false; this.vu.mettre(false); for (const k in this.formes) { this.formes[k].vu.mettre(false); } }
		montrer() { this.f.valeur.mettre(this.texte || "-", this.neuf || !this.texte ? "gris" : "blanc"); }
		taper(t) {
			if (this.neuf) { this.texte = ""; this.neuf = false; this.f.aide.mettre(this.o.aide || "", "leg"); }
			if (t === "." && (!this.texte || this.texte.indexOf(".") >= 0)) { return; }
			if (this.texte.replace(/[-.]/g, "").length < (this.o.longueur || 6)) { this.texte = (!this.o.code && this.texte === "0" && t !== "." ? "" : this.texte) + t; }
			this.montrer();
		}
		inverser() { this.neuf = false; this.texte = this.texte.charAt(0) === "-" ? this.texte.slice(1) : this.texte && Number(this.texte) !== 0 ? "-" + this.texte : this.texte; this.montrer(); }
		retour() { this.texte = this.neuf ? "" : this.texte.slice(0, -1); if (this.texte === "-") { this.texte = ""; } this.neuf = false; this.montrer(); }
		vider() { this.texte = ""; this.neuf = false; this.montrer(); }
		valider() {
			const r = this.texte ? this.o.valider(this.texte) : "Nothing entered";
			if (r) { this.f.aide.mettre(r, "ambre"); this.neuf = true; this.montrer(); } else { this.fermer(); }
		}
	}

	/* saisie d'un nombre decrit par SAISIES ou CHAMPS ; fini recoit la valeur dans l'unite interne, toujours dans les limites */
	function saisirNombre(T, d, valeur, fini, plus) {
		const k = d.k(), a = Math.ceil(d.min * k - 1e-6), b = Math.round(d.max * k), u = d.unite(), nom = milliers(a) + " to " + milliers(b) + (u && u !== "\u00b0" ? " " : "") + u;
		T.clavier.ouvrir(Object.assign({
			titre: d.nom, unite: u, texte: connu(valeur) ? String(Math.round(valeur * k)) : "", aide: nom, signe: d.signe, longueur: String(b).length,
			valider: t => { const x = Number(t); if (!isFinite(x) || x < a || x > b) { return "Outside " + nom; } fini(borner(x / k, d.min, d.max)); return ""; }
		}, plus || {}));
	}

	/* domaine de centrage du manuel, dessine dans une carte ; grand = avec les graduations */
	class Enveloppe {
		constructor(g, GX, GY, GL, GH, l, h, grand) {
			const M0 = 4400, M1 = 7800, C0 = 12, C1 = 38;
			this.px = v => GX + GL * (borner(v, C0, C1) - C0) / (C1 - C0);
			this.py = m => GY + GH * (M1 - borner(m, M0, M1)) / (M1 - M0);
			const px = this.px, py = this.py, d = this.d = dessin(g, 0, 0, l, h);
			for (let v = 14; v <= 36; v += 4) { trait(d, px(v), GY, px(v), GY + GH, "s-grille", 2); if (grand) { etiquette(g, "t24 leg c", px(v) - 40, GY + GH + 6, 80, 30, String(v)); } }
			(kg() ? [2000, 2500, 3000, 3500] : [4500, 5500, 6500, 7500]).forEach(v => { const m = kg() ? v / KILO : v; if (m > M1) { return; } trait(d, GX, py(m), GX + GL, py(m), "s-grille", 2); if (grand) { etiquette(g, "t24 leg d", 0, py(m) - 16, GX - 10, 32, milliers(v)); } });
			const pts = t => t.map(q => px(q[1]).toFixed(1) + " " + py(q[0]).toFixed(1));
			forme(d, "path", "enveloppe", { d: "M" + pts([[M0, 14]].concat(CENTRAGE_AVANT)).concat(pts(CENTRAGE_ARRIERE.slice().reverse().concat([[M0, 35.5]]))).join("L") + "Z" });
			/* les trois masses limites */
			[[MASSES.decollage, "MTOW"], [MASSES.atterrissage, "MLW"], [MASSES.sansCarburant, "MZFW"]].forEach(q => { trait(d, GX, py(q[0]), GX + GL, py(q[0]), "s-limite", 2); if (grand) { etiquette(g, "t24 leg g", GX + 8, py(q[0]) + 2, 90, 30, q[1]); } });
			this.t = new Attribut(forme(d, "path", "trajet", { d: "M0 0" }), "d");
		}
		/* point a poser plus tard avec placer() */
		point(classe, r) { const e = forme(this.d, "circle", classe, { cx: 0, cy: 0, r: r }); return { a: new Attribut(e, "transform"), etat: new Etat(e) }; }
		placer(p, cg, m) { p.a.mettre("translate(" + this.px(cg).toFixed(1) + " " + this.py(m).toFixed(1) + ")"); }
		trajet(l) { this.t.mettre("M" + l.map(q => this.px(q[0]).toFixed(1) + " " + this.py(q[1]).toFixed(1)).join("L")); }
	}
	/* ============================== 10. Pages : zone de 1220 x 864 points ============================== */

	const ETATS_FADEC = ["NOT POWERED", "BUILT-IN TEST", "READY, ENGINE OFF", "ENGINE START", "ENGINE RUNNING", "START ABORTED", "ENGINE SHUTDOWN", "MANUAL DRY MOTORING"];
	const COULEURS_FADEC = ["gris", "cyan", "blanc", "cyan", "vert", "ambre", "blanc", "cyan"];
	const CAUSES = ["none", "no light-up within 13 s", "Ng not increasing", "ITT above 945 \u00b0C", "aborted by the pilot", "starter over 80 s"];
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
			legende("tParc", "Ground power unit", 62, "g");
			legende("tCoffre", "FWD baggage", 124, "g", 139, px(-66), py(212));
			legende("tPilote", "Pilot door", 186, "g", 103, px(-66), py(318));
			legende("tCabine", "Cabin door", 400, "g", 114, px(-70), py(554));
			legende("tTrain", "Landing gear", 470, "g");
			legende("tCapots", "Engine cowls", 62, "d", 135, px(56), py(48));
			legende("tCales", "Wheel chocks", 124, "d");
			legende("tFrein", "Parking brake", 186, "d");
			legende("tIssue", "Emergency exit", 400, "d", 159, px(70), py(470));
			legende("tVolets", "Flaps", 470, "d");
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
			this.tCarburant = tuile(0, "Usable fuel");
			this.tAutonomie = tuile(1, "Endurance");
			this.tMasse = tuile(2, "Weight");
			this.tHuile = tuile(3, "Oil");

			const a = carte(r, 776, 0, 444, 556, "Alerts and messages");
			this.alarmesVide = new Texte(a, "t28 gras c", 0, 236, 442, 40, "No alerts");
			this.lignes = [0, 1, 2, 3, 4, 5].map(i => {
				const e = boite(a, "alarme", 14, 54 + i * 82, 414, 76), l = { e: e, etat: new Etat(e), vu: new Vu(e, false) };
				l.t = new Texte(e, "t28 gras g", 18, 4, 390, 36);
				l.s = new Texte(e, "t24 g", 18, 38, 392, 32);
				return l;
			});

			const b = carte(r, 776, 572, 444, 292, "Shortcuts");
			const bouton = (i, cle) => {
				const g = AU_SOL[cle];
				return { g: g, b: new Bouton(b, 12 + (i % 2) * 211, 54 + Math.floor(i / 2) * 76, 205, 68, "accueil-" + cle, "", () => T.commander(cle), "", "t26") };
			};
			this.boutons = [bouton(0, "cabine"), bouton(1, "pilote"), bouton(2, "cales"), bouton(3, "parc")];
			new Bouton(b, 12, 54 + 2 * 76, 205, 68, "accueil-moteur", "Engine", () => T.ouvrir(PAGE.moteur), "", "t26");
			new Bouton(b, 223, 54 + 2 * 76, 205, 68, "accueil-perfs", "Performance", () => T.ouvrir(PAGE.perfs), "", "t26");
		}
		maj(V, n) {
			if (n % 2) { return; }
			const vol = V.sol < 0.5, e = etatFadec(V);
			this.situation.mettre(vol ? "IN FLIGHT" : V.vsol > 0.5 ? "ON GROUND, TAXIING" : "ON GROUND, STOPPED", vol ? "cyan" : "blanc");
			this.moteur.mettre(V.feu > 0.5 ? (e === 3 ? "ENGINE START" : "ENGINE RUNNING") : "ENGINE OFF", V.feu > 0.5 ? (e === 3 ? "cyan" : "vert") : vol ? "rouge" : "blanc");
			this.helice.mettre(moteurTourne(V) ? "tourne" : "arret");
			this.ouvertures.forEach(o => {
				const x = AU_SOL[o.cle].pos(V), l = 5 + x * o.saillie;
				o.l.mettre(l.toFixed(0));
				o.x.mettre((o.cote < 0 ? o.bord - l : o.bord).toFixed(0));
				o.etat.mettre(x > 0.01 ? "ouvert" : "ferme");
			});
			const po = (t, cle) => { const g = AU_SOL[cle], x = g.pos(V); t.mettre(x > 0.995 ? g.mots[1] : x < 0.005 ? g.mots[0] : Math.round(100 * x) + "%", x > 0.005 ? "ambre" : "blanc"); };
			po(this.tCabine, "cabine"); po(this.tPilote, "pilote"); po(this.tCoffre, "coffre"); po(this.tIssue, "issue");
			const g = AU_SOL.capotG.pos(V), d = AU_SOL.capotD.pos(V);
			this.tCapots.mettre(g > 0.01 && d > 0.01 ? "OPEN" : g > 0.01 ? "LEFT OPEN" : d > 0.01 ? "RIGHT OPEN" : "CLOSED", g > 0.01 || d > 0.01 ? "ambre" : "blanc");
			const cales = V.cales > 0.5 && !vol;
			this.tCales.mettre(cales ? "IN PLACE" : "REMOVED", cales ? "ambre" : "blanc");
			this.tFrein.mettre(V.freinParc > 0.5 ? "SET" : "RELEASED", V.freinParc > 0.5 ? "cyan" : "blanc");
			const ap = part(V.gpuApproche), ca = part(V.gpuCable), sous = V.parc > 0.5;
			this.tParc.mettre(sous ? "POWER ON" : ca > 0.995 ? "CONNECTED" : ap > 0.005 ? (V.gpuDemande > 0.5 ? "ARRIVING" : "LEAVING") : "NOT CONNECTED", sous ? "cyan" : ap > 0.005 ? "ambre" : "blanc");
			this.chariotVu.mettre(ap > 0.005);
			this.chariotPlace.mettre("translate(" + Math.round(-36 * (1 - ap)) + " 0)");
			this.cableVu.mettre(ca > 0.5);
			this.roues.forEach(q => { const x = part(V[q.cle]); q.vu.mettre(x > 0.01); q.etat.mettre(x > 0.99 ? "sorti" : "transit"); q.cale.forEach(k => k.mettre(cales)); });
			const sorti = V.trainAv > 0.99 && V.trainG > 0.99 && V.trainD > 0.99, rentre = V.trainAv < 0.01 && V.trainG < 0.01 && V.trainD < 0.01;
			this.tTrain.mettre(sorti ? "DOWN" : rentre ? "UP" : "IN TRANSIT", sorti ? "vert" : rentre ? "blanc" : "ambre");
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
			this.tCarburant[0].mettre(volume(total), ecartFort || Math.min(V.gauche, V.droite) <= CARBURANT_BAS ? "ambre" : "blanc");
			this.tCarburant[1].mettre("L/R diff. " + volume(Math.abs(V.gauche - V.droite)));
			this.tAutonomie[0].mettre(heures(a), a >= 0 && a < 0.75 ? "ambre" : "blanc");
			this.tAutonomie[1].mettre(a >= 0 ? milliers(nVolume(V.debit)) + (litres() ? " L/h" : " GPH") : "engine off");
			const maxi = V.sol > 0.5 ? MASSES.roulage : MASSES.decollage;      /* meme limite que la page Masse */
			this.tMasse[0].mettre(masse(V.masse), V.masse > maxi ? "ambre" : "blanc");
			this.tMasse[1].mettre("max " + masse(maxi));
			this.tHuile[0].mettre(V.uHuile <= 1.05 ? "OK" : "-" + huile(V.uHuile), V.uHuile > 3 ? "rouge" : V.uHuile > 1.05 ? "ambre" : "vert");
			this.tHuile[1].mettre(V.uHuile <= 1.05 ? "level normal" : "add oil");

			const L = this.T.alarmes, trop = L.length > 6;
			this.lignes.forEach((l, k) => {
				const x = L[k];
				l.vu.mettre(!!x);
				if (!x) { return; }
				if (trop && k === 5) { l.etat.mettre("1"); l.t.mettre("AND " + (L.length - 5) + " MORE"); const al = L.slice(5).filter(a => a.n >= 2).length, me = L.length - 5 - al; l.s.mettre((al ? al + (al > 1 ? " alerts" : " alert") : "") + (al && me ? " and " : "") + (me ? me + (me > 1 ? " messages" : " message") : "")); return; }
				l.etat.mettre(String(x.n)); l.t.mettre(x.t); l.s.mettre(x.s);
			});
			this.alarmesVide.mettre(L.length ? "" : "No alerts", "vert");
			const court = g => g === AU_SOL.cales ? "chocks" : g === AU_SOL.parc ? "GPU" : g.nom.toLowerCase();
			this.boutons.forEach(q => { const oui = this.T.ouvert(q.g), refus = q.g.refus(V, !oui); q.b.mettre((oui ? q.g.fermer : q.g.ouvrir) + " " + court(q.g), refus ? "gris" : ""); });
		}
	}
	PageAccueil.cles = ["b0", "b1", "b2", "b3", "debit", "masse", "p4", "freinParc", "gpuDemande", "gpuApproche", "gpuCable", "capotGPos", "capotDPos", "bouchon", "volets", "voletsAngle", "trainAv", "trainG", "trainD"];

	/* ---------- 3. Moteur et FADEC ---------- */
	/* couleur de chaque valeur, avec les durees admises, comptees par les systemes [O 2.4 et 2.8] */
	let rougeCouple = false;        /* une fois rouge, une valeur le reste jusqu'a son retour dans la plage normale [O 2.8] */
	function couleursMoteur(V) {
		const tourne = V.feu > 0.5 && V.ng > 50, q = {};
		rougeCouple = V.couple > 118 || V.trq103 >= 20 || (rougeCouple && V.couple > 103);
		q.couple = rougeCouple ? "rouge" : V.couple > 103 ? "ambre" : V.couple > 1 ? "vert" : "blanc";
		q.itt = V.casItt > 2.5 ? "rouge" : V.itt > 850 ? "ambre" : V.itt >= 400 ? "vert" : "blanc";
		q.ng = V.casNg > 2.5 ? "rouge" : V.ng > 104 ? "ambre" : V.ng >= 90 ? "vert" : "blanc";
		q.regime = V.casProp > 2.5 ? "rouge" : V.regime > 2030 ? "ambre" : V.regime >= 1905 && V.regime <= 1955 ? "vert" : "blanc";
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
				couple: jauge(0, 0, 293, 190, "Torque", "%", JAUGES.couple, true), itt: jauge(309, 0, 293, 190, "ITT", "\u00b0C", JAUGES.itt, true),
				ng: jauge(618, 0, 293, 190, "Ng", "%", JAUGES.ng, true), regime: jauge(927, 0, 293, 190, "Np", "RPM", JAUGES.helice, true),
				huileP: jauge(0, 206, 293, 154, "Oil pressure", "psi", JAUGES.huileP), huileT: jauge(309, 206, 293, 154, "Oil temperature", "\u00b0C", JAUGES.huileT), debit: jauge(618, 206, 293, 154, "Fuel flow", "", JAUGES.debit)
			};
			this.debitUnite = new Texte(this.j.debit.v.e.parentNode, "t26 leg d", 20, 10, 251, 36);
			const p = carte(r, 927, 206, 293, 154, "Protections");
			this.prot = [["protTrq", "Torque"], ["protNg", "Ng"], ["protNp", "Np"], ["protPas", "Reverse"]].map((q, i) => ({ cle: q[0], e: new Etat(etiquette(p, "puce t24 gras c", 16 + (i % 2) * 132, 50 + Math.floor(i / 2) * 48, 126, 42, q[1])) }));

			const f = carte(r, 0, 376, 748, 488, "FADEC");
			this.etat = new Texte(f, "t40 gras g", 20, 48, 700, 52);
			this.voie = new Texte(f, "t26 gras d", 380, 10, 346, 36);
			this.passe = new Texte(f, "t24 leg g", 20, 102, 300, 30);
			/* chronologie : quatre etapes et le trait qui avance */
			this.rail = boite(f, "rail", 96, 148, 552, 6);
			this.fil = boite(this.rail, "plein rougeRay", 0, 0, 552, 6);
			this.filT = "";
			this.etapes = ["Starter", "Light-up", "Unfeathering", "Idle"].map((nom, i) => {
				const x = 96 + i * 184, e = boite(f, "etape", x - 15, 136, 30, 30);
				etiquette(f, "t24 c leg", x - 98, 176, 196, 32, nom);
				const t = new Texte(f, "t32 gras c", x - 80, 208, 160, 42);
				etiquette(f, "t24 c leg", x - 98, 250, 196, 30, i ? "typical " + REPERES_DEMARRAGE[i] + " s" : "start");
				return { e: new Etat(e), t: t };
			});
			boite(f, "filet", 20, 296, 706, 2);
			const ligne = (i, nom) => { etiquette(f, "t26 leg g", 20, 306 + i * 44, 360, 44, nom); return new Texte(f, "t28 gras d", 330, 306 + i * 44, 396, 44); };
			this.sequences = ligne(0, "Consecutive start attempts");
			this.attente = ligne(1, "Next start");
			this.cause = ligne(2, "Last abort");
			this.ventil = ligne(3, "Dry motoring");

			const d = carte(r, 764, 376, 456, 488, "Exceedances");
			this.nb = new Texte(d, "t26 gras d", 240, 10, 194, 36);
			etiquette(d, "t24 leg d", 150, 50, 170, 30, "peak");
			etiquette(d, "t24 leg d", 324, 50, 110, 30, "duration");
			this.dep = [["Torque", "depTrq", v => dec(v, 0) + "%"], ["Ng", "depNg", v => dec(v, 1) + "%"], ["ITT", "depItt", v => milliers(v) + " \u00b0C"], ["Np", "depNp", v => milliers(v) + " RPM"], ["Airspeed", "depVmo", v => dec(v, 0) + " KIAS"]].map((q, i) => {
				const y = 86 + i * 62;
				boite(d, "filet", 20, y, 414, 2);
				etiquette(d, "t28 g", 20, y + 6, 140, 52, q[0]);
				return { cle: q[1], f: q[2], m: new Texte(d, "t28 gras d", 130, y + 6, 190, 52), s: new Texte(d, "t28 gras d", 324, y + 6, 110, 52) };
			});
			new Bouton(d, 16, 408, 420, 64, "moteur-entretien", "Go to Service page", () => T.ouvrir(PAGE.entretien));
		}
		maj(V, n) {
			const q = couleursMoteur(V), j = this.j, S = this.T;
			j.couple.v.mettre(dec(V.couple, 0), q.couple); j.couple.r.maj(V.couple);
			j.itt.v.mettre(milliers(V.itt), q.itt); j.itt.r.maj(V.itt);
			j.ng.v.mettre(dec(V.ng, 1), q.ng); j.ng.r.maj(V.ng);
			j.regime.v.mettre(milliers(5 * Math.round(V.regime / 5)), q.regime); j.regime.r.maj(V.regime);
			/* moteur arrete : les temps sont ceux du dernier demarrage, en gris, et rien n'est allume */
			const D = S.demarrage, e = etatFadec(V), tourne = D.actif, ancien = !tourne && V.feu < 0.5;
			if (tourne || n % 5 === 0) {
				const faits = ancien ? 0 : D.t.filter(x => x !== null).length;
				this.passe.mettre(ancien && D.t[0] !== null ? "Last start" : "");
				this.etapes.forEach((k, i) => {
					const t = D.t[i];
					k.e.mettre(t !== null && !ancien ? "fait" : tourne && i === faits ? "encours" : "attend");
					k.t.mettre(t === null ? (tourne && i === faits ? dec(V.demT, 0) + " s" : "-") : dec(t, 1) + " s", t !== null ? (ancien ? "gris" : "blanc") : tourne && i === faits ? "cyan" : "gris");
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
			this.debitUnite.mettre(litres() ? "L/h" : "GPH");
			this.prot.forEach(k => k.e.mettre(V[k.cle] > 0.5 ? "actif" : "repos"));
			this.etat.mettre(ETATS_FADEC[e], COULEURS_FADEC[e]);
			this.voie.mettre(e === 0 ? "" : V.voie > 1.5 ? "Channel B in control" : "Channel A in control", "blanc");
			this.sequences.mettre(Math.round(V.demNb) + "", V.demNb >= 3 ? "ambre" : "blanc");
			const enMarche = V.feu > 0.5;
			this.attente.mettre(enMarche ? "engine running" : V.attente > 0.5 ? "wait " + chrono(V.attente) : e === 0 ? "not powered" : "allowed", enMarche || e === 0 ? "blanc" : V.attente > 0.5 ? "ambre" : "vert");
			const c = borner(Math.round(V.cause), 0, 5);
			this.cause.mettre(CAUSES[c], c ? "ambre" : "blanc");
			this.ventil.mettre(V.ventil > 0.5 ? Math.ceil(V.ventil) + " s left" : "off", V.ventil > 0.5 ? "cyan" : "blanc");
			const nb = Math.round(V.depNb);
			this.nb.mettre(nb ? nb + " recorded" : "none", nb ? "ambre" : "vert");
			this.dep.forEach(k => { const m = V[k.cle + "Max"], s = V[k.cle + "S"], oui = m > 0; k.m.mettre(oui ? k.f(m) : "-", oui ? "ambre" : "gris"); k.s.mettre(oui ? (s < 100 ? dec(s, 0) + " s" : chrono(s)) : "-", oui ? "ambre" : "gris"); });
		}
	}
	PageMoteur.cles = ["couple", "huileP", "huileT", "debit", "voie", "cause", "demNb", "ventil", "protNg", "protTrq", "protNp", "protPas", "trq103", "itt850", "itt900", "ng104", "np2030", "depNb", "depTrqMax", "depTrqS", "depNgMax", "depNgS", "depIttMax", "depIttS", "depNpMax", "depNpS", "depVmoMax", "depVmoS"];

	/* ---------- 4. Carburant et masse ---------- */
	class PageMasse {
		constructor(r, T) {
			this.T = T;
			this.choix = 0;
			/* carburant */
			const c = carte(r, 0, 0, 560, 250, "Usable fuel");
			this.cuves = [["Left", 20], ["Right", 384]].map(q => {
				etiquette(c, "t24 leg c", q[1], 46, 154, 30, q[0]);
				const e = boite(c, "cuve", q[1], 78, 154, 100), p = boite(e, "plein", 0, 0, 150, 96);
				return { p: p, etat: new Etat(p), t: "", v: new Texte(e, "t36 gras c ombre", 0, 26, 150, 44) };
			});
			this.total = new Texte(c, "t48 gras c", 176, 74, 206, 56);
			this.ecart = new Texte(c, "t26 c", 176, 132, 206, 34);
			this.bas = [0, 1].map(i => { etiquette(c, "t26 leg g", 20 + i * 280, 194, 140, 40, ["Endurance", "Fuel flow"][i]); return new Texte(c, "t28 gras d", 110 + i * 280, 194, 148, 40); });

			/* chargement : sieges et soutes */
			const s = carte(r, 0, 266, 560, 598, "");
			/* titre, ou la raison pour laquelle rien ne se charge ; les boutons sont gris au meme moment */
			this.chargeTitre = new Texte(s, "t26 g", 20, 10, 270, 36);
			this.actions = [new Bouton(s, 296, 6, 244, 60, "masse-repartir", "Smart loading", () => T.charger("avion", TOUT), "", "t26")];
			this.ordre = [7, 0, 1, 2, 3, 4, 5, 6];
			this.places = {};
			this.ordre.forEach(i => {
				const p = POSTES[i], rangee = i === 7 ? 0 : i === 6 ? 4 : 1 + Math.floor(i / 2), large = i >= 6;
				const e = boite(s, "place", large ? 20 : i % 2 ? 288 : 20, 74 + rangee * 67, large ? 520 : 252, 60);
				e.setAttribute("nom", "masse-poste-" + p.n);
				etiquette(e, "t24 leg g", 14, 0, 190, 56, p.nom);
				this.places[i] = { e: new Etat(e), v: new Texte(e, "t28 gras d", large ? 334 : 100, 0, large ? 166 : 136, 56) };
				toucher(e, () => { this.choix = i; this.peindre(); });
			});
			const b = (x, y, l, nom, texte, f) => { const q = new Bouton(s, x, y, l, 68, "masse-" + nom, texte, f); this.actions.push(q); return q; };
			b(20, 420, 120, "moins", "-", () => this.ajouter(-1));
			this.valeur = new Texte(s, "t40 gras c", 146, 420, 268, 68);
			b(420, 420, 120, "plus", "+", () => this.ajouter(1));
			b(20, 504, 168, "vide", "Empty", () => this.fixer(0));
			this.adulte = b(196, 504, 168, "adulte", "", () => this.fixer(this.type()));
			b(372, 504, 168, "maxi", "Max", () => this.fixer(POSTES[this.choix].max));

			/* enveloppe du manuel */
			this.env = new Enveloppe(carte(r, 576, 0, 644, 560, "C.G. envelope, % MAC"), 92, 56, 528, 440, 642, 558, true);
			this.pSans = this.env.point("point-vide", 9);
			this.pTotal = this.env.point("point", 12);

			const t = carte(r, 576, 576, 644, 288);
			/* masses sur une ligne, centrages sur l'autre ; une seule phrase, en grand, quand elle suffit */
			const cadre = boite(t, "verdict", 16, 14, 610, 80);
			this.verdictEtat = new Etat(cadre);
			this.verdict = new Texte(cadre, "t32 gras c", 0, 0, 610, 80);
			this.verdicts = [0, 1].map(i => new Texte(cadre, "t26 gras c", 0, 4 + i * 36, 610, 36));
			const lig = (i, nom) => { const x = 20 + (i % 2) * 314, y = 100 + Math.floor(i / 2) * 45; etiquette(t, "t26 leg g", x, y, 180, 45, nom); return new Texte(t, "t28 gras d", x + 124, y, 168, 45); };
			this.lignes = [lig(0, "Empty weight"), lig(1, "Gross weight"), lig(2, "Payload"), lig(3, "C.G."), lig(6, "Fuel"), lig(7, "Margin"), lig(4, "Zero fuel weight"), lig(5, "Zero fuel C.G.")];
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
			if (lb > p.max + toleranceMasse()) { this.T.dire(p.nom + ": " + masse(p.max) + " max.", "refus"); }
		}
		/* pas de 10 lb ou de 5 kg, sur des valeurs rondes ; 0,05 pas : 99,8 kg, le maximum de la soute arriere, est deja 100 kg, et l'appui suivant le dit */
		ajouter(sens) {
			const p = POSTES[this.choix], u = kg() ? KILO : 1, a = kg() ? 5 : 10, x = this.T.V["s" + p.n] * u;
			this.fixer((sens > 0 ? (Math.floor(x / a + 0.05) + 1) * a : (Math.ceil(x / a - 0.05) - 1) * a) / u);
		}
		peindre() {
			const V = this.T.V;
			this.ordre.forEach(i => { const w = V["s" + (i + 1)], q = this.places[i]; q.e.mettre(i === this.choix ? "choisi" : w > 0.5 ? "charge" : "vide"); q.v.mettre(w > 0.5 ? masse(w) : "empty", w > 0.5 ? "blanc" : "gris"); });
			this.valeur.mettre(masse(V["s" + (this.choix + 1)]), "blanc");
			this.adulte.mettre(this.choix < 6 ? "1 adult" : masse(this.type()));
		}
		maj(V, n) {
			if (n % 2) { return; }
			const C = chargement(V), sol = V.sol > 0.5, E = ecartsLimites(C, sol), ecartG = Math.abs(V.gauche - V.droite), a = autonomie(V), refus = motSol(V);
			this.chargeTitre.mettre(refus || "Payload", refus ? "ambre" : "leg");
			this.actions.forEach(q => q.etat.mettre(refus ? "gris" : ""));
			[V.gauche, V.droite].forEach((q, i) => {
				const c = this.cuves[i], h = Math.round(96 * borner(q / RESERVOIR, 0, 1)), t = "translate3d(0," + (96 - h) + "px,0)";
				if (t !== c.t) { c.t = t; c.p.style.transform = t; }
				c.etat.mettre(q <= CARBURANT_BAS ? "ambre" : "bleu");
				c.v.mettre(volume(q), "blanc");
			});
			this.total.mettre(volume(V.gauche + V.droite), "blanc");
			this.ecart.mettre("L/R diff. " + volume(ecartG), ecartG > ECART_MAX ? "ambre" : "leg");
			this.bas[0].mettre(heures(a), a >= 0 && a < 0.75 ? "ambre" : "blanc");
			this.bas[1].mettre(milliers(nVolume(V.debit)) + (litres() ? " L/h" : " GPH"), "blanc");
			this.peindre();
			this.env.placer(this.pTotal, C.cg, C.total);
			this.env.placer(this.pSans, C.cgSans, C.sans);
			this.env.trajet([[C.cg, C.total], [C.cgSans, C.sans]]);
			const lourd = E.total ? "Overweight by " + masseHaut(E.total) + (E.sans ? ", MZFW by " + masseHaut(E.sans) : "") : E.sans ? "Over max zero fuel weight by " + masseHaut(E.sans) : "";
			const centre = E.cg ? E.cg + (E.cgSans ? E.cgSans.replace("Zero fuel C.G.", ", zero fuel") : "") : E.cgSans, deuxLignes = lourd && centre, hors = lourd || centre;
			this.pTotal.etat.mettre(hors ? "hors" : "bon");
			this.verdictEtat.mettre(hors ? "rouge" : "vert");
			this.verdict.mettre(deuxLignes ? "" : hors || "Within manual limits", hors ? "blanc" : "vert");
			this.verdicts[0].mettre(deuxLignes ? lourd : "", "blanc"); this.verdicts[1].mettre(deuxLignes ? centre : "", "blanc");
			const q = this.lignes, marge = (sol ? MASSES.roulage : MASSES.decollage) - C.total, ton = x => x ? "rouge" : "blanc";      /* meme limite que le verdict */
			q[0].mettre(masse(VIDE.masse), "blanc"); q[1].mettre(masse(C.total), ton(E.total));
			q[2].mettre(masse(C.charge), "blanc"); q[3].mettre(dec(C.cg, 1) + "%", ton(E.cg));
			q[4].mettre(masse(C.carburant), "blanc"); q[5].mettre(E.total ? "-" + masseHaut(E.total) : masse(Math.max(0, marge)), ton(E.total));
			q[6].mettre(masse(C.sans), ton(E.sans)); q[7].mettre(dec(C.cgSans, 1) + "%", ton(E.cgSans));
		}
	}
	PageMasse.cles = ["debit", "masse", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8"];

	/* ---------- 5. Au sol ---------- */
	class PageSol {
		constructor(r, T) {
			this.T = T;
			const b = boite(r, "carte", 0, 0, 1220, 76);
			this.bandeau = new Texte(b, "t28 gras g", 24, 0, 880, 72);
			new Bouton(b, 954, 6, 254, 60, "sol-fermer", "Close all", () => this.toutFermer());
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
				if (r) { refus = g.nom + ": " + r.charAt(0).toLowerCase() + r.slice(1); return; }
				this.T.agir(cle, false);
				n++;
			});
			this.T.dire(refus || (n ? "Closing requested." : "Everything is already closed."), refus ? "refus" : "bon");
		}
		maj(V, n) {
			if (n % 2) { return; }
			const r = refusSol(V) || refusHelice(V);
			this.bandeau.mettre(r || "On the ground, engine off: all controls available.", r ? "ambre" : "vert");
			this.liste.forEach(q => {
				const g = q.g, x = g.pos(V), oui = this.T.ouvert(g), refus = g.refus(V, !oui);
				let mot = x > 0.995 ? g.mots[1] : x < 0.005 ? g.mots[0] : "MOVING  " + Math.round(100 * x) + "%", c = x > 0.995 ? "ambre" : x < 0.005 ? "blanc" : "cyan", aide = "";
				if (q.cle === "parc") {
					const ap = part(V.gpuApproche);
					if (V.parc > 0.5) { mot = "POWER ON"; c = "cyan"; }
					else if (x > 0.005 && x < 0.995) { mot = !oui ? "GPU LEAVING" : ap < 1 ? "GPU ARRIVING" : "CONNECTING"; }
				}
				q.etat.mettre(mot, c);
				q.barre.maj(100 * x, c === "blanc" ? "gris" : c);
				if (refus) { aide = V.sol < 0.5 ? "Not available in flight" : V.vsol > 0.5 ? "Airplane moving" : V.feu > 0.5 ? "Engine running" : demarreur(V) ? "Starter engaged" : V.np > 10 ? "Propeller still turning" : q.cle === "capotG" ? "Refit the oil cap first" : "Simulator GPU connected"; }
				q.raison.mettre(aide, "ambre");
				q.b.mettre(oui ? g.fermer : g.ouvrir, refus ? "gris" : "");
			});
		}
	}
	PageSol.cles = ["b0", "b1", "b2", "b3", "p4", "gpuDemande", "gpuApproche", "gpuCable", "capotGPos", "capotDPos", "bouchon", "oxygene", "oxygenePos"];

	/* ---------- 6. Entretien ---------- */
	class PageEntretien {
		constructor(r, T) {
			this.T = T;
			const c = carte(r, 0, 0, 760, 864, "Component wear");
			this.refus = new Texte(c, "t26 d", 330, 10, 412, 36);      /* pourquoi les boutons sont gris */
			this.lignes = PIECES.map((p, i) => {
				const y = 54 + i * 73;
				if (i) { boite(c, "filet", 20, y - 3, 718, 2); }
				etiquette(c, "t26 g", 20, y, 300, 67, p.nom);
				const k = p.u ? 1 : p.cles.length, l = (148 - (k - 1) * 8) / k;
				return {
					p: p, barres: Array.apply(null, Array(k)).map((x, j) => new Barre(c, 322 + j * (l + 8), y + 28, l, 12)), v: new Texte(c, "t26 gras d", 472, y, 136, 67),
					b: new Bouton(c, 616, y + 4, 128, 60, "entretien-" + p.n, p.bouton, () => T.demander(p.n))
				};
			});
			this.freins = new Texte(c, "t24 leg d", 160, 54 + 2 * 73, 150, 67);
			const h = carte(r, 776, 0, 444, 262, "Hours and cycles");
			this.h = ["Flight hours", "Engine hours", "Engine starts", "Landings", "Hard landings"].map((nom, i) => { etiquette(h, "t26 leg g", 20, 48 + i * 41, 250, 41, nom); return new Texte(h, "t28 gras d", 230, 48 + i * 41, 192, 41); });

			const v = carte(r, 776, 278, 444, 150, "Next due");
			this.nombre = new Texte(v, "t26 gras d", 160, 10, 262, 36);
			this.prevoir = [0, 1].map(i => ({ n: new Texte(v, "t26 g", 20, 48 + i * 46, 300, 46), v: new Texte(v, "t26 gras d", 262, 48 + i * 46, 160, 46) }));

			const u = carte(r, 776, 444, 444, 166, "Wear");
			this.actif = new Bouton(u, 226, 10, 202, 60, "entretien-actif", "", () => { const x = T.V.usure > 0.5 ? 0 : 1; T.ecrireTab("U_ACTIF", "usure", x); });
			this.vit = [1, 5, 20, 100].map((x, i) => ({ x: x, b: new Bouton(u, 16 + i * 104, 86, 100, 62, "entretien-vitesse-" + x, "\u00d7" + x, () => { T.ecrireTab("U_VITESSE", "vitesse", x); }) }));

			const z = carte(r, 776, 626, 444, 238);
			/* le refus vient avant la question : inutile de faire confirmer ce qui sera refuse */
			const gros = (y, nom, texte, n, titre, detail) => new Bouton(z, 16, y, 410, 64, "entretien-" + nom, texte, () => { const refus = T.refusTravail(); if (refus) { T.dire(refus, "refus"); return; } T.confirmer(titre, detail, () => T.demander(n)); });
			this.gros = [gros(14, "12", "Clear exceedances", 12, "Clear exceedances?", "Recorded values will be lost.\nDo this after the engine inspection."),
			gros(86, "13", "Restore airplane to new", 13, "Restore airplane to new?", "All components return to new condition.\nHours and cycles are kept."),
			gros(158, "99", "Reset everything", 99, "Reset everything?", "Components, hours, cycles and exceedances\nall restart from zero.")];
		}
		maj(V, n) {
			if (n % 5) { return; }
			const attend = this.T.travail > 0, refus = this.T.refusTravail(), L = [];
			this.refus.mettre(attend ? "" : motSol(V) || (refus ? (V.feu > 0.5 ? "Engine running" : "Starter engaged") : ""), "ambre");
			this.gros.forEach(b => b.etat.mettre(refus ? "gris" : ""));
			this.lignes.forEach(q => {
				const p = q.p, u = usureDe(p, V), vals = p.u ? [u] : p.cles.map(c => V[c]);
				q.barres.forEach((b, i) => b.maj(vals[i], couleurUsure(vals[i])));
				q.v.mettre(p.d ? p.d(V) : Math.round(u) + "%", couleurUsure(u));
				q.b.etat.mettre(attend && this.T.travail !== p.n ? "gris" : attend ? "choisi" : refus ? "gris" : u >= USURE_PREVOIR ? "appel" : "");
				L.push({ nom: p.nom.replace(/ {2}.*$/, "").replace(", 100 h", ""), u: u, d: p.d ? p.d(V) : Math.round(u) + "%" });
			});
			L.sort((a, b) => b.u - a.u);
			const nb = L.filter(x => x.u >= USURE_PREVOIR).length;
			this.nombre.mettre(nb ? nb + (nb > 1 ? " items" : " item") : "nothing urgent", nb ? couleurUsure(L[0].u) : "vert");
			this.freins.mettre(Math.round(V.freinG) + " / " + Math.round(V.freinD) + " \u00b0C");
			this.prevoir.forEach((q, i) => { q.n.mettre(L[i].nom, "blanc"); q.v.mettre(L[i].d, couleurUsure(L[i].u)); });
			this.h[0].mettre(compteur(V.hCell), "blanc"); this.h[1].mettre(compteur(V.hMot), "blanc");
			this.h[2].mettre(milliers(V.departs), "blanc"); this.h[3].mettre(milliers(V.atter), "blanc"); this.h[4].mettre(milliers(V.durs), V.durs > 0.5 ? "ambre" : "blanc");
			const actif = V.usure > 0.5, vit = V.vitesse > 0.5 ? Math.round(V.vitesse) : 1;
			this.actif.mettre(actif ? "ON" : "OFF", actif ? "choisi" : "");
			this.vit.forEach(q => q.b.etat.mettre(q.x === vit ? "choisi" : actif ? "" : "gris"));
		}
	}
	PageEntretien.cles = ["usure", "vitesse", "hCell", "hMot", "departs", "atter", "durs", "uPneuN", "uPneuG", "uPneuD", "uFreinG", "uFreinD", "uBatt", "uDemar", "uBougies", "uFiltre", "uHydrau", "uCompr", "uChaud", "uHelice", "freinG", "freinD"];

	/* ---------- 7. Vibrations et efforts ---------- */
	class PageVibrations {
		constructor(r, T) {
			this.T = T;
			const a = carte(r, 0, 0, 396, 330, "Cockpit vibration level");
			this.niveau = new Texte(a, "t96 gras c", 0, 62, 394, 108);
			this.mot = new Texte(a, "t32 gras c", 0, 176, 394, 44);
			this.barre = new Barre(a, 24, 238, 344, 16);
			etiquette(a, "t24 leg g", 24, 262, 100, 30, "0"); etiquette(a, "t24 leg d", 268, 262, 100, 30, "100");

			const b = carte(r, 412, 0, 396, 330, "Sources");
			this.parts = [["Propeller", "vibHelice"], ["Blades", "vibPales"], ["Resonance", "vibReson"], ["Stall buffet", "vibDecro"], ["Ground roll", "vibSol"]].map((q, i) => {
				const y = 54 + i * 53;
				etiquette(b, "t26 g", 20, y, 150, 48, q[0]);
				return { cle: q[1], b: new Barre(b, 172, y + 18, 138, 12), v: new Texte(b, "t28 gras d", 316, y, 58, 48) };
			});

			const c = carte(r, 824, 0, 396, 330, "Control forces");
			this.efforts = [["Elevator", "effProf", 60, "push", "pull"], ["Aileron", "effGauch", 40, "left", "right"], ["Rudder", "effDir", 150, "left", "right"]].map((q, i) => {
				const y = 50 + i * 92;
				etiquette(c, "t26 g", 20, y, 200, 36, q[0]);
				const f = boite(c, "rail", 20, y + 42, 352, 14), p = boite(f, "plein", 176, 0, 176, 14);
				boite(c, "repere", 195, y + 36, 2, 26);
				return { cle: q[1], max: q[2], mots: [q[3], q[4]], p: p, t: "", v: new Texte(c, "t28 gras d", 170, y, 202, 36) };
			});

			const g = carte(r, 0, 346, 1220, 300, "Last 60 seconds"), GX = 70, GY = 52, GL = 1126, GH = 200;
			const d = dessin(g, 0, 0, 1218, 298);
			[0, 50, 100].forEach(v => { const y = GY + GH * (1 - v / 100); trait(d, GX, y, GX + GL, y, "s-grille", 2); etiquette(g, "t24 leg d", 0, y - 16, GX - 12, 32, String(v)); });
			["-60 s", "-45 s", "-30 s", "-15 s", "now"].forEach((t, i) => etiquette(g, "t24 leg " + (i === 0 ? "g" : i === 4 ? "d" : "c"), i === 0 ? GX : i === 4 ? GX + GL - 160 : GX + GL * i / 4 - 80, GY + GH + 6, 160, 32, t));
			this.aire = new Attribut(forme(d, "path", "aire", { d: "M0 0" }), "d");
			this.courbe = new Attribut(forme(d, "path", "courbe", { d: "M0 0" }), "d");
			this.g = { x: GX, y: GY, l: GL, h: GH };
			this.version = -1;

			const m = carte(r, 0, 662, 1220, 202, "Propeller RPM");
			const col = (i, nom) => { etiquette(m, "t24 leg c", 20 + i * 296, 54, 280, 30, nom); return new Texte(m, "t36 gras c", 20 + i * 296, 84, 280, 46); };
			this.regime = col(0, "Current RPM");
			this.hz = col(1, "Main frequency");
			this.plage = col(2, "Resonance range");
			this.conseil = col(3, "Recommended RPM");
			this.phrase = new Texte(m, "t26 c", 20, 142, 1178, 44);
		}
		maj(V, n) {
			const H = this.T.vibrations, v = borner(V.vib, 0, 100);
			if (n % 2 === 0) {
				const c = v >= 60 ? "rouge" : v >= 30 ? "ambre" : "vert";
				this.niveau.mettre(String(Math.round(v)), c === "vert" ? "blanc" : c);
				this.mot.mettre(v >= 60 ? "HIGH" : v >= 30 ? "NOTICEABLE" : v >= 1 ? "NORMAL" : "NONE", c);
				this.barre.maj(v, c);
				this.parts.forEach(q => { const x = V[q.cle]; q.b.maj(x, x >= 60 ? "rouge" : x >= 30 ? "ambre" : "blanc"); q.v.mettre(String(Math.round(x)), x >= 1 ? "blanc" : "gris"); });
			}
			this.efforts.forEach(q => {
				const x = V[q.cle], f = Math.round(100 * borner(x / q.max, -1, 1)) / 100, t = f < 0 ? "translate3d(" + (176 * f).toFixed(0) + "px,0,0) scale(" + -f + ",1)" : "scale(" + f + ",1)";
				if (t !== q.t) { q.t = t; q.p.style.transform = t; }
				if (n % 2 === 0) { const w = Math.round(nMasse(Math.abs(x))); q.v.mettre(w ? q.mots[x < 0 ? 0 : 1] + "  " + w + " " + uniteMasse() : "none", w ? "blanc" : "gris"); }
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
			this.regime.mettre(tourne ? milliers(5 * Math.round(tr / 5)) + " RPM" : "stopped", dedans ? "ambre" : "blanc");
			this.hz.mettre(V.vibHz > 0.05 ? dec(V.vibHz, 1) + " Hz" : "-", "blanc");
			this.plage.mettre(P ? milliers(P.a) + " to " + milliers(P.b) : "none", P ? "ambre" : "blanc");
			/* en vol, le FADEC tient 1 925 tr/min : plage verte de 1 905 a 1 955 [O 2.8.7] */
			this.conseil.mettre(vol ? "1,905 to 1,955" : P ? (dedans && tr < (P.a + P.b) / 2 ? "below " + milliers(P.a) : "above " + milliers(P.b)) : "any", "vert");
			this.phrase.mettre(dedans ? "The engine mount resonates at this RPM: do not dwell here." : vol ? "In flight, the FADEC holds the propeller at 1,925 RPM." : P ? "Pass through the resonance range without pausing." : tourne ? "No resonance found since the tablet was turned on." : "Propeller stopped.", dedans ? "ambre" : "leg");
		}
	}
	PageVibrations.cles = ["vibHelice", "vibPales", "vibDecro", "vibSol", "vibHz", "effProf", "effGauch", "effDir"];
	/* ---------- 2. Plan de vol ---------- */

	const RIEN = "-";
	const masseOu = lb => lb === null ? RIEN : masse(lb), trois = n => (n < 10 ? "00" : n < 100 ? "0" : "") + n;
	const niveauTexte = ft => ft === null ? RIEN : ft >= 10000 ? "FL" + trois(Math.round(ft / 100)) : milliers(ft) + " ft";
	const LIGNES_ROUTE = 12;
	const SIGNES_ROUTE = 120;                          /* route : ce qui tient sur deux lignes */
	const MASSE_LIBRE = CENTRAGE_AVANT[CENTRAGE_AVANT.length - 2][0];      /* 7394 lb : au-dessus, la masse admise au decollage depend du centrage [O 2.5] */

	class PageVol {
		constructor(r, T) {
			this.T = T;
			this.cle = "";
			this.choix = new Choix(r, 0, 0, 600, 64, "vol-onglet", ["Summary", "Nav log", "Weather"], i => { if (!T.vol.plan) { T.dire("Import a flight plan first.", "refus"); return; } T.vol.onglet = i; this.maj(T.V, 0); });
			this.effacer = new Bouton(r, 640, 0, 190, 64, "vol-effacer", "Clear plan", () => { if (!T.vol.plan) { T.dire("No flight plan to clear.", "refus"); return; } T.confirmer("Clear this flight plan?", "It is removed from the tablet only.\nYou can import it again from SimBrief.", () => T.vol.effacer()); }, "", "t26");
			this.importer = new Bouton(r, 840, 0, 380, 64, "vol-importer", "", () => this.demander(), "", "t26");

			/* sans plan */
			const v = boite(r, "carte", 0, 76, 1220, 788);
			this.videTitre = new Texte(v, "t40 gras c", 20, 270, 1176, 56);
			this.videTexte = new Texte(v, "t28 leg c multi", 110, 346, 996, 90);
			/* plus bas que les boutons d'une question (y 570 a 648 de l'ecran) : un double appui sur Confirm ne lance rien */
			this.grand = new Bouton(v, 418, 500, 380, 84, "vol-grand", "", () => { if (this.versReglages()) { T.ouvrirTiers(); } else { this.demander(); } }, "danger");

			/* resume */
			const s = boite(r, "", 0, 76, 1220, 788), a = carte(s, 0, 0, 1220, 60);
			this.nom = new Texte(a, "t36 gras g", 20, 4, 300, 48);
			this.immat = new Texte(a, "t28 g", 330, 8, 200, 40);
			this.type = new Texte(a, "t26 gras g", 540, 8, 400, 40);
			this.age = new Texte(a, "t26 d", 940, 8, 258, 40);
			this.terrains = ["Departure", "Arrival", "Alternate"].map((nom, i) => {
				const c = carte(s, i * 412, 70, 396, 142);
				etiquette(c, "t24 leg g", 20, 6, 180, 30, nom);
				return { oaci: new Texte(c, "t48 gras g", 20, 36, 210, 58), piste: new Texte(c, "t28 gras d", 200, 46, 172, 40), nom: new Texte(c, "t24 g", 20, 98, 356, 32) };
			});
			const q = carte(s, 0, 222, 1220, 96);
			this.route = new Texte(q, "t24 g libre", 20, 10, 1030, 72);
			this.routeVu = new Vu(new Bouton(q, 1066, 14, 136, 60, "vol-route-suite", "More", () => { T.vol.troncon++; T.vol.version++; this.maj(T.V, 0); }, "", "t26").e, false);
			this.tuiles = ["Cruise", "Distance", "Flight time", "Block time", "Average wind", "Temperature"].map((nom, i) => { const t = boite(s, "tuile", i * 204, 328, 200, 84); etiquette(t, "t24 leg c", 0, 6, 200, 28, nom); return new Texte(t, "t32 gras c", 0, 36, 200, 42); });
			const m = carte(s, 0, 422, 808, 282, "Weights");
			["Plan", "Manual limit", "Margin"].forEach((t, i) => etiquette(m, "t24 leg d", [230, 400, 610][i], 12, [160, 200, 174][i], 32, t));
			this.masses = ["Zero fuel weight", "Takeoff weight", "Landing weight", "Block fuel"].map((nom, i) => {
				const y = 50 + i * 46;
				boite(m, "filet", 20, y, 764, 2);
				etiquette(m, "t26 g", 20, y + 2, 230, 44, nom);
				return [new Texte(m, "t28 gras d", 230, y + 2, 160, 44), new Texte(m, "t28 d leg", 400, y + 2, 200, 44), new Texte(m, "t28 gras d", 610, y + 2, 174, 44)];
			});
			this.detail = new Texte(m, "t24 leg g", 20, 238, 764, 34);
			const c = carte(s, 824, 422, 396, 282, "Payload");
			this.chargeRefus = new Texte(c, "t24 d", 130, 10, 244, 36);
			this.charge = ["Passengers", "Baggage", "Freight", "Total in plan"].map((nom, i) => { const y = 50 + i * 46; boite(c, "filet", 20, y, 352, 2); etiquette(c, "t26 g", 20, y + 2, 170, 44, nom); return new Texte(c, "t28 gras d", 170, y + 2, 204, 44); });
			const b = (x, l, nom, texte, f) => new Bouton(s, x, 714, l, 74, "vol-" + nom, texte, f, "", "t26");
			this.chargeurs = [b(0, 200, "charge", "Load payload", () => T.charger("plan", CHARGE)), b(210, 170, "carburant", "Load fuel", () => T.charger("plan", CARBURANT)), b(390, 170, "tout", "Load all", () => T.charger("plan", TOUT))];
			b(580, 315, "decollage", "Takeoff performance", () => { T.perfs.depuisPlan("decollage", T.vol.plan); T.ouvrir(PAGE.perfs); });
			b(905, 315, "atterrissage", "Landing performance", () => { T.perfs.depuisPlan("atterrissage", T.vol.plan); T.ouvrir(PAGE.perfs); });

			/* journal de navigation : [titre, x, largeur, cote] */
			const g = boite(r, "", 0, 76, 1220, 788), h = carte(g, 0, 0, 1220, 704), COL = [["Point", 20, 170, "g"], ["Airway", 200, 150, "g"], ["Altitude", 350, 150, "d"], ["Leg", 520, 120, "d"], ["HDG mag", 660, 130, "d"], ["Wind, true", 800, 180, "d"], ["Time", 990, 90, "d"], ["Fuel left", 1080, 118, "d"]];
			COL.forEach(k => etiquette(h, "t24 leg " + k[3], k[1], 12, k[2], 32, k[0]));
			this.points = [];
			for (let i = 0; i < LIGNES_ROUTE; i++) { const y = 50 + i * 54; boite(h, "filet", 20, y, 1178, 2); this.points.push(COL.map((k, j) => new Texte(h, (j ? "t26 " : "t28 gras ") + k[3], k[1], y + 2, k[2], 52))); }
			const defile = (x, nom, texte, s2) => new Bouton(g, x, 714, 240, 74, "vol-" + nom, texte, () => { const F = T.vol, n = F.plan ? F.plan.points.length : 0, d = F.debut + s2 * LIGNES_ROUTE; if (d >= 0 && d < n) { F.debut = d; this.maj(T.V, 0); } });
			this.avant = defile(0, "avant", "Previous", -1);
			this.apres = defile(980, "apres", "Next", 1);
			this.compte = new Texte(g, "t28 c", 260, 714, 700, 74);

			/* meteo du plan */
			const w = boite(r, "", 0, 76, 1220, 788);
			this.stations = new Choix(w, 0, 0, 1220, 64, "vol-station", ["", "", ""], i => { const p = T.vol.plan; if (i === 2 && p && !p.degagement) { T.dire("No alternate in this plan.", "refus"); return; } T.vol.station = i; this.maj(T.V, 0); });
			const mt = carte(w, 0, 76, 1220, 250, "METAR"), tf = carte(w, 0, 338, 1220, 450, "TAF");
			etiquette(mt, "t24 leg d", 500, 12, 696, 32, "real weather when the plan was made");
			this.metar = new Texte(mt, "t28 g libre", 20, 52, 1176, 110);
			this.clair = new Texte(mt, "t26 gras g", 20, 196, 1176, 40);
			this.taf = new Texte(tf, "t26 g libre", 20, 52, 1176, 380);

			this.couches = [new Vu(s, false), new Vu(g, false), new Vu(w, false)];
			this.vide = new Vu(v, false);
		}
		/* vrai si le grand bouton ouvre les reglages : pas d'identifiant, ou SimBrief ne le connait pas */
		versReglages() { const F = this.T.vol; return !F.occupe && (!(this.T.V.simbrief > 0) || /Pilot ID/.test(F.erreur)); }
		demander() {
			const T = this.T, F = T.vol;
			if (F.occupe) { if (F.annuler) { F.annuler(); } return; }
			if (!(T.V.simbrief > 0)) { T.dire("No SimBrief ID: enter it in Settings.", "refus"); return; }
			F.telecharger(T.V.simbrief, true, r => T.dire(r.erreur ? r.erreur + "." : "Flight plan imported.", r.erreur ? "refus" : "bon"));
			this.maj(T.V, 0);
		}
		maj(V, n) {
			if (n % 2) { return; }
			const F = this.T.vol, p = F.plan, id = V.simbrief > 0, maintenant = Date.now() / 1000, refus = motSol(V), cle = [F.version, F.occupe, id, F.onglet, F.debut, F.station, Math.floor(maintenant / 60), refus].join("/");
			if (cle === this.cle) { return; }
			this.cle = cle;
			this.importer.mettre(F.occupe ? "Downloading... Cancel" : p ? "Import again" : "Import from SimBrief", F.occupe ? "appel" : "");
			this.effacer.etat.mettre(p ? "" : "gris");
			this.choix.mettre(p ? F.onglet : -1, () => !p);
			this.vide.mettre(!p);
			this.couches.forEach((c, i) => c.mettre(!!p && i === F.onglet));
			this.chargeurs.forEach(b => b.etat.mettre(refus ? "gris" : ""));
			this.chargeRefus.mettre(!refus ? "" : V.sol < 0.5 ? "no loading in flight" : "no loading: moving", "ambre");
			if (!p) {
				this.videTitre.mettre(F.occupe ? "Downloading from SimBrief..." : F.erreur ? F.erreur : id ? "No flight plan" : "No SimBrief ID", F.erreur && !F.occupe ? "ambre" : "blanc");
				this.videTexte.mettre(F.occupe ? "This takes up to 25 seconds." : !id ? "Enter your SimBrief ID once:\nSettings, 3rd Party Programs, SimBrief ID." : aideImport(F.erreur));
				this.grand.mettre(F.occupe ? "Cancel" : this.versReglages() ? "Open settings" : "Import from SimBrief");
				return;
			}
			[this.resume, this.journal, this.meteo][F.onglet].call(this, p, maintenant);
		}
		resume(p, maintenant) {
			const a = agePlan(p.date, maintenant), avis = autreAvion(p.type), g = p.carburant;
			this.nom.mettre(couper(p.vol || "No callsign", 15));
			this.immat.mettre(couper(p.immat || "", 12));
			this.type.mettre(avis || p.type, avis ? "ambre" : "vert");
			this.age.mettre(a[0], a[1]);
			this.terrains.forEach((t, i) => {
				const x = [p.depart, p.arrivee, p.degagement][i];
				t.oaci.mettre(x ? x.icao : RIEN, x ? "blanc" : "gris");
				t.piste.mettre(x && x.piste ? "Runway " + x.piste : "");
				t.nom.mettre(x ? couper(x.nom || "", 26) : "No alternate in this plan", x ? "blanc" : "leg");
			});
			const R = troncons(p.route || "none in this plan", SIGNES_ROUTE), k = this.T.vol.troncon % R.length;
			this.route.mettre("Route" + (R.length > 1 ? " " + (k + 1) + " of " + R.length : "") + "  " + R[k]);
			this.routeVu.mettre(R.length > 1);
			[niveauTexte(p.niveau), p.distance === null ? RIEN : milliers(p.distance) + " NM", p.duree === null ? RIEN : heures(p.duree / 3600), p.bloc === null ? RIEN : heures(p.bloc / 3600),
				p.ventMoyen === null ? RIEN : Math.round(p.ventMoyen) === 0 ? "calm" : Math.abs(Math.round(p.ventMoyen)) + " kt " + (p.ventMoyen > 0 ? "head" : "tail"), p.ecartIsa === null ? RIEN : "ISA " + (p.ecartIsa < 0 ? "-" : "+") + Math.abs(Math.round(p.ecartIsa))].forEach((t, i) => this.tuiles[i].mettre(t));
			[[p.masses.sans, MASSES.sansCarburant], [p.masses.decollage, MASSES.decollage], [p.masses.atterrissage, MASSES.atterrissage], [g.bloc, 2 * RESERVOIR * DENSITE]].forEach((q, i) => {
				const l = this.masses[i], reste = q[0] === null ? null : q[1] - q[0], trop = reste !== null && reste < -0.5, selon = i === 1 && !trop && q[0] > MASSE_LIBRE + 0.5;
				l[0].mettre(masseOu(q[0]), trop ? "rouge" : "blanc");
				/* entre 7394 et 7615 lb, la masse admise depend du centrage : le panneau de chargement le calcule */
				l[1].mettre(selon ? milliers(nMasse(MASSE_LIBRE)) + " to " + milliers(nMasse(q[1])) : masse(q[1]), selon ? "ambre" : "leg");
				l[2].mettre(reste === null ? RIEN : trop ? masseHaut(-reste) + " over" : selon ? "check C.G." : masse(reste), reste === null ? "gris" : trop ? "rouge" : selon ? "ambre" : "vert");
			});
			/* toutes les parts du bloc ; "other" : ce que le plan compte sans le nommer, pour que la somme tombe juste */
			const d = [["taxi", g.roulage], ["trip", g.etape], ["cont", g.imprevu], ["altn", g.degagement], ["reserve", g.reserve], ["extra", g.extra]].filter(q => q[1] >= 0.5), autre = d.length && g.bloc !== null ? d.reduce((x, q) => x - q[1], g.bloc) : 0;
			if (autre >= 1) { d.push(["other", autre]); }
			const t = d.map(q => q[0] + " " + milliers(nMasse(q[1]))).join(", ");
			this.detail.mettre(t ? t.charAt(0).toUpperCase() + t.slice(1) + " " + uniteMasse() : "");
			this.charge[0].mettre(p.passagers === null ? RIEN : p.passagers + (p.passagers && p.massePassager !== null ? " \u00d7 " + masse(p.massePassager) : ""));
			this.charge[1].mettre(masseOu(p.bagages)); this.charge[2].mettre(masseOu(p.fret)); this.charge[3].mettre(masseOu(p.charge));
		}
		journal(p) {
			const F = this.T.vol, n = p.points.length, fin = Math.min(n, F.debut + LIGNES_ROUTE), total = p.pointsAnnonces || n;
			this.points.forEach((l, i) => {
				const q = p.points[F.debut + i];
				(q ? [couper(q.nom || RIEN, 10), couper(q.voie || "", 9), niveauTexte(q.niveau), q.distance === null ? RIEN : milliers(q.distance) + " NM", q.cap === null ? RIEN : trois(Math.round(q.cap)) + "\u00b0", q.ventDe === null || q.vent === null ? RIEN : trois(Math.round(q.ventDe)) + "\u00b0 " + Math.round(q.vent) + " kt",
					q.temps === null ? RIEN : heures(q.temps / 3600), masseOu(q.carburant)] : ["", "", "", "", "", "", "", ""]).forEach((t, j) => l[j].mettre(t));
			});
			this.compte.mettre(n ? "Points " + (F.debut + 1) + " to " + fin + " of " + n + (total > n ? " (plan has " + total + ")" : "") : "No nav log in this plan");
			this.avant.etat.mettre(F.debut > 0 ? "" : "gris");
			this.apres.etat.mettre(fin < n ? "" : "gris");
		}
		meteo(p) {
			const F = this.T.vol, L = [p.depart, p.arrivee, p.degagement], x = L[F.station] || p.depart, m = x.metar ? lireMetar(x.metar) : null, d = [];
			["departure", "arrival", "alternate"].forEach((t, i) => this.stations.b[i].mettre((L[i] ? L[i].icao : "No") + " " + t));
			this.stations.mettre(F.station, i => !L[i]);
			this.metar.mettre(x.metar ? couper(x.metar, 240) : "No METAR in this plan.", x.metar ? "blanc" : "leg");
			if (m) {
				if (m.vent !== null) { d.push(m.vent === 0 ? "wind calm" : "wind " + (m.variable || m.de === null ? "variable " : trois(m.de) + "\u00b0 true ") + Math.round(m.vent) + " kt" + (m.rafales !== null ? " gusting " + Math.round(m.rafales) : "")); }
				if (m.temperature !== null) { d.push("temperature " + m.temperature + " \u00b0C"); }
				if (m.qnh !== null) { d.push("QNH " + Math.round(m.qnh) + " hPa"); }
				if (m.visibilite !== null) { d.push("visibility " + (m.visibilite >= 10000 ? "10 km or more" : m.visibilite >= 5000 ? Math.round(m.visibilite / 1000) + " km" : milliers(m.visibilite) + " m")); }
			}
			const t = d.join(", ");
			this.clair.mettre(t.charAt(0).toUpperCase() + t.slice(1), "cyan");
			this.taf.mettre(x.taf ? couper(x.taf, 820) : "No TAF in this plan.", x.taf ? "blanc" : "leg");
		}
	}
	PageVol.cles = ["simbrief", "masse", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8"];

	/* ---------- Panneau de chargement : ouvert depuis le plan de vol ou depuis la page Weight ---------- */
	const LIGNES_AVIS = 7;

	class PanneauCharge {
		constructor(r, T) {
			this.T = T;
			this.cle = "";
			this.verifie = false;      /* ecriture faite, relecture attendue */
			this.ecarts = [];          /* ce que le jeu n'a pas pris */
			this.debut = 0;
			this.jeton = 0;
			this.titre = new Texte(r, "t32 gras g", 8, 0, 520, 64);
			this.modes = new Choix(r, 540, 0, 680, 64, "charge-mode", ["Payload", "Fuel", "Payload and fuel"], i => { T.charge.mode = i; this.ecarts = []; this.maj(T.V, 0); });

			const c = carte(r, 0, 76, 376, 508, "To load");
			this.s = {};
			/* un champ gris ne sera pas ecrit : il le dit, au lieu de changer sans effet */
			const permis = cle => { if (this.actif(cle)) { return true; } T.dire(cle === "gallons" ? "Fuel is kept: choose Fuel to change it." : "Payload is kept: choose Payload to change it.", "refus"); return false; };
			Object.keys(SAISIES).forEach((cle, i) => {
				this.s[cle] = new Saisie(c, 10, 46 + i * 65, 352, 61, "charge-" + cle, SAISIES[cle].nom, s => { if (!permis(cle)) { return; } T.charge.pas(cle, s); this.ecarts = []; this.maj(T.V, 0); },
					() => { if (!permis(cle)) { return; } saisirNombre(T, SAISIES[cle], T.charge.v[cle], x => { T.charge.v[cle] = x; this.ecarts = []; this.maj(T.V, 0); }); });
			});

			/* ce que l'avion a, et ce qui sera ecrit */
			const p = carte(r, 388, 76, 352, 508, "Airplane");
			etiquette(p, "t24 leg d", 130, 12, 100, 32, "now"); etiquette(p, "t24 leg d", 236, 12, 98, 32, "new");
			this.postes = POSTES.map(q => q.nom).concat(["Left tank", "Right tank"]).map((nom, i) => {
				const y = 50 + i * 45;
				boite(p, "filet", 14, y, 320, 2);
				etiquette(p, "t24 g", 14, y + 2, 140, 43, nom);
				return { a: new Texte(p, "t26 d", 140, y + 2, 90, 43), b: new Texte(p, "t26 gras d", 236, y + 2, 98, 43) };
			});

			/* masses et centrages */
			const m = carte(r, 752, 76, 468, 508), X = [124, 208, 290, 376], L = [80, 80, 80, 76];
			this.unite = new Texte(m, "t26 leg g", 16, 8, 130, 36);
			this.avantTitre = new Texte(m, "t24 leg d", X[0], 10, L[0], 32);
			["New", "Limit", "C.G. %"].forEach((t, i) => etiquette(m, "t24 leg d", X[i + 1], 10, L[i + 1], 32, t));
			this.lignes = [["Ramp", "", MASSES.roulage], ["Takeoff", "p-decollage", MASSES.decollage], ["Landing", "p-atterrissage", MASSES.atterrissage], ["Zero fuel", "p-sans", MASSES.sansCarburant]].map((q, i) => {
				const y = 46 + i * 40;
				boite(m, "filet", 14, y, 438, 2);
				if (q[1]) { boite(m, "pastille " + q[1], 14, y + 13, 16, 16); }
				etiquette(m, "t24 g", 38, y + 2, 110, 38, q[0]);
				const t = X.map((x, k) => new Texte(m, (k === 1 ? "t26 gras" : "t26") + " d", x, y + 2, L[k], 38));
				return { max: q[2], t: t };
			});
			this.env = new Enveloppe(m, 16, 218, 434, 276, 464, 504, false);
			this.pSans = this.env.point("point-vide", 8); this.pAtt = this.env.point("point-att", 9); this.pDec = this.env.point("point", 10);

			this.avis = [];
			for (let i = 0; i < LIGNES_AVIS; i++) { this.avis.push(new Texte(r, "t24 g", 8, 592 + i * 28, 1070, 28)); }
			this.suite = new Bouton(r, 1084, 720, 136, 60, "charge-suite", "More", () => { this.debut += LIGNES_AVIS; this.cle = ""; this.maj(T.V, 0); }, "", "t26");
			this.suiteVu = new Vu(this.suite.e, false);
			/* a droite de x = 576 : la page Weight, dessous, n'y a aucun bouton ; un double appui sur Cancel ne vide pas un siege */
			this.etat = new Texte(r, "t28 gras c", 0, 792, 574, 72);
			this.bAnnuler = new Bouton(r, 584, 792, 226, 72, "charge-annuler", "Cancel", () => T.fermerPanneau());
			this.bConfirmer = new Bouton(r, 820, 792, 400, 72, "charge-confirmer", "Confirm", () => this.confirmer(), "danger");
		}
		ouvrir() { this.jeton++; this.cle = ""; this.debut = 0; this.ecarts = []; this.verifie = false; this.maj(this.T.V, 0); }
		actif(cle) { const m = this.T.charge.mode; return cle === "etape" || (cle === "gallons" ? m !== CHARGE : m !== CARBURANT); }
		/* accord : le pilote a deja dit oui a la question */
		confirmer(accord) {
			const T = this.T, C = T.charge, r = refusSol(T.V) || C.manque();
			if (this.verifie) { return; }
			if (r) { T.dire(r, "refus"); return; }
			if (moteurTourne(T.V) && accord !== true) { T.confirmer("Engine running: load anyway?", "The propeller is turning.\nShut the engine down first if you can.", () => this.confirmer(true)); return; }
			const P = C.proposer(T.V), postes = C.mode === CARBURANT ? null : P.postes, gallons = C.mode === CHARGE ? null : P.gallons;
			/* le panneau peut etre ferme, ou rouvert, avant la reponse : le resultat est dit quand meme */
			const jeton = this.jeton;
			this.verifie = true;
			this.cle = "";
			T.ecrireCharge(postes, gallons, ecarts => {
				if (jeton !== this.jeton || !T.panneauOuvert) { T.dire(ecarts.length ? "The simulator did not take every value." : "Loaded and checked.", ecarts.length ? "refus" : "bon"); return; }
				this.verifie = false;
				this.ecarts = ecarts;
				this.debut = 0;
				this.cle = "";
				if (ecarts.length) { T.dire("The simulator did not take every value.", "refus"); return; }
				T.dire(["Payload loaded and checked.", "Fuel loaded and checked.", "Payload and fuel loaded and checked."][C.mode], "bon");
				T.fermerPanneau();
			});
			this.maj(T.V, 0);
		}
		maj(V, n) {
			if (n % 2) { return; }
			const T = this.T, C = T.charge, v = C.v, refus = refusSol(V), tourne = moteurTourne(V), manque = C.manque(), ecartG = C.mode === CHARGE ? Math.abs(V.gauche - V.droite) : 0;      /* le carburant deja a bord reste comme il est */
			const cle = [C.source, C.mode, JSON.stringify(v), [1, 2, 3, 4, 5, 6, 7, 8].map(i => Math.round(V["s" + i])).join(), Math.round(V.gauche), Math.round(V.droite), Math.round(V.masse / 5), refus, tourne, this.verifie, this.ecarts.length, this.debut].join("/");
			if (cle === this.cle) { return; }
			this.cle = cle;
			const plan = C.source === "plan", P = C.proposer(V), R = P.R, ici = chargement(V);
			this.titre.mettre(plan ? "Load from SimBrief plan" : "Smart loading");
			this.modes.mettre(C.mode);
			for (const k in SAISIES) {
				const d = SAISIES[k], u = d.unite(), actif = this.actif(k);
				this.s[k].v.mettre(v[k] === null ? "not given" : k === "copilote" && !v[k] ? "none" : milliers(v[k] * d.k()) + (u ? " " + u : ""), !actif ? "gris" : v[k] === null ? "ambre" : "blanc");
				this.s[k].etat.mettre(actif ? "" : "gris");
			}
			P.postes.concat(P.gallons.map(g => Math.max(0, g - INUTILISABLE))).forEach((x, i) => {
				const l = this.postes[i], a = i < 8 ? V["s" + (i + 1)] : i === 8 ? V.gauche : V.droite, f = i < 8 ? w => w < 0.5 ? "0" : masse(w) : volume, ecrit = i < 8 ? C.mode !== CARBURANT : C.mode !== CHARGE;
				l.a.mettre(f(a), "leg");
				l.b.mettre(ecrit ? f(x) : "kept", !ecrit ? "gris" : f(a) !== f(x) ? "cyan" : "blanc");
			});
			this.unite.mettre("Weight, " + uniteMasse());
			this.avantTitre.mettre(plan ? "Plan" : "Now");
			const p = C.plan, avant = plan ? [p.masses.sans !== null && p.carburant.bloc !== null ? p.masses.sans + p.carburant.bloc : null, p.masses.decollage, p.masses.atterrissage, p.masses.sans] : [ici.total, null, null, ici.sans];
			/* hors : le centrage peut sortir du domaine en vol seulement, entre deux des quatre lignes */
			let depasse = R.hors || ecartG > ECART_MAX;
			[R.roulage, R.decollage, R.atterrissage, R.sans].forEach((q, i) => {
				const l = this.lignes[i], w = i === 0 && q.total > 7394 ? q.total - 35 : q.total, hors = q.cg < interpoler(CENTRAGE_AVANT, w) - 1e-6 || q.cg > interpoler(CENTRAGE_ARRIERE, w) + 1e-6;
				depasse = depasse || hors || q.total > l.max + 1e-6;
				l.t[0].mettre(avant[i] === null ? RIEN : milliers(nMasse(avant[i])), "leg");
				l.t[1].mettre(milliers(nMasse(q.total)), q.total > l.max + 1e-6 ? "rouge" : "blanc");
				l.t[2].mettre(milliers(nMasse(l.max)), "leg");
				l.t[3].mettre(dec(q.cg, 1), hors ? "rouge" : "blanc");
			});
			this.env.placer(this.pDec, R.decollage.cg, R.decollage.total); this.env.placer(this.pAtt, R.atterrissage.cg, R.atterrissage.total); this.env.placer(this.pSans, R.sans.cg, R.sans.total);
			this.env.trajet([[R.decollage.cg, R.decollage.total], [R.atterrissage.cg, R.atterrissage.total], [R.sans.cg, R.sans.total]]);
			this.pDec.etat.mettre(depasse ? "hors" : "bon");

			/* refus et moteur d'abord, puis ce qui ne va pas, puis ce qui a ete fait ; rien n'est coupe : le bouton More montre la suite */
			const A = [];
			if (refus) { A.push([refus, "rouge"]); }
			this.ecarts.forEach(t => A.push(["Not taken by the simulator: " + t, "rouge"]));
			if (manque) { A.push([manque, "ambre"]); }
			if (tourne) { A.push(["Engine running: loading not recommended", "ambre"]); }
			if (ecartG > ECART_MAX) { A.push(["Fuel imbalance: " + volume(ecartG) + " between tanks, " + volume(ECART_MAX) + " at most", "ambre"]); }
			R.alertes.forEach(t => A.push([t, "ambre"]));
			if (!R.alertes.length && !depasse && !manque) { A.push(["Within all manual limits.", "vert"]); }
			if (plan && autreAvion(p.type)) { A.push([autreAvion(p.type) + ": check every figure", "ambre"]); }
			if (plan && C.mode !== CARBURANT && !(P.postes[1] > 0)) { A.push(["Copilot seat left free: SimBrief counts passengers only", "leg"]); }
			if (plan && C.mode !== CARBURANT && C.compte) { A.push(["The plan counts " + p.passagers + " people: the pilot is one of them", "leg"]); }
			if (C.sansPilote && C.mode !== CARBURANT && v.pilote === PILOTE_DEFAUT) { A.push(["Pilot seat empty now: " + masse(PILOTE_DEFAUT) + " proposed", "leg"]); }
			if (C.moyenne && C.mode !== CARBURANT && v.massePassager === C.moyenne) { A.push(["Seat weights differ: average used, same total", "leg"]); }
			if (plan && C.mode !== CARBURANT && C.fret && v.bagages === C.bagagesPlan) { A.push(["Baggage includes " + masse(C.fret) + " of freight", "leg"]); }
			R.notes.filter(t => C.mode !== CHARGE || !/^Fuel: /.test(t)).forEach(t => A.push([t, "leg"]));
			if (this.debut >= A.length) { this.debut = 0; }
			this.avis.forEach((l, i) => { const x = A[this.debut + i]; l.mettre(x ? x[0] : "", x ? x[1] : ""); });
			this.suiteVu.mettre(A.length > LIGNES_AVIS);
			this.etat.mettre(this.verifie ? "Checking..." : manque ? "Values missing" : depasse ? "Outside manual limits" : "", this.verifie ? "cyan" : "ambre");
			this.bConfirmer.etat.mettre(refus || manque || this.verifie ? "gris" : "");
		}
	}
	/* ---------- 8. Performances ---------- */

	const SOURCES = { main: 0, sim: 1, plan: 2 };
	const PISTES_PAR_ECRAN = 14;
	const ECART_PLAN = 50;                             /* lb [E] : au-dela, l'avion n'est plus charge comme le plan */
	const HPA_PAR_POUCE = 33.863886;                   /* hectopascals par pouce de mercure */

	/* tout suit chaque saisie : pas de bouton "calculer". Les valeurs et les calculs sont dans T.perfs (Fiches) ; ici, seulement l'affichage */
	class PagePerfs {
		constructor(r, T) {
			this.T = T;
			this.cle = "";
			this.debut = 0;
			const P = T.perfs, z = boite(r, "", 0, 0, 1220, 864), v = boite(r, "", 0, 0, 1220, 864);
			this.principal = new Vu(z); this.liste = new Vu(v, false);
			this.listeOuverte = false;
			this.sens = new Choix(z, 0, 0, 396, 64, "perfs-sens", ["Takeoff", "Landing"], i => { P.sens = i ? "atterrissage" : "decollage"; P.version++; P.completer(T.vol.plan); this.maj(T.V, 0); }, "t28");
			this.bandeau = new Texte(z, "t30 gras c verdict", 412, 0, 808, 64);

			const plan = () => T.vol.plan, touche = f => () => { f(); this.maj(T.V, 0); };
			const bloc = (i, titre, cle, sources) => {
				const c = carte(z, i * 412, 76, 396, 410);
				etiquette(c, "t28 gras g", 16, 4, 360, 36, titre);
				return { c: c, dit: new Texte(c, "t24 g", 16, 40, 366, 30), choix: new Choix(c, 10, 74, 372, 60, "perfs-" + cle + "-source", ["Manual", "Simulator", "SimBrief"], k => { sources[k](); this.maj(T.V, 0); }, "t24") };
			};
			const saisie = (b, x, y, l, cle, nom, pas) => new Saisie(b.c, x, y, l, 62, "perfs-" + cle, nom, pas ? s => { P.pas(cle, s); this.maj(T.V, 0); } : null, () => this.saisir(cle));

			const p = this.piste = bloc(0, "Runway", "piste", [() => P.manuel("piste"), () => P.pisteSim(), () => P.pistePlan(plan())]);
			this.sTerrain = new Saisie(p.c, 10, 142, 182, 62, "perfs-terrain", "Airport", null, () => T.clavier.ouvrir({ code: true, titre: "Airport ICAO code", texte: P.ici.piste.icao, aide: "Runways come from the simulator", longueur: 8, valider: t => { if (!/^[A-Z0-9]{2,8}$/.test(t)) { return "2 to 8 letters or digits"; } P.pisteCode(t); return ""; } }));
			this.sPiste = new Saisie(p.c, 200, 142, 182, 62, "perfs-nom", "Runway", null, () => {
				const q = P.ici.piste;
				if (q.attend) { T.dire("Airport loading: wait a moment.", "attente"); return; }
				if (!q.terrain) { T.dire("Choose an airport first.", "refus"); return; }
				this.debut = 0; this.ouvrirListe(true);
			});
			this.sLongueur = saisie(p, 10, 208, 372, "longueur", "Length", true);
			this.sEtat = new Saisie(p.c, 10, 274, 372, 62, "perfs-etat", "Condition", touche2 => { P.etatPiste(touche2); this.maj(T.V, 0); }, touche(() => P.etatPiste(1)));
			this.sCap = saisie(p, 10, 340, 182, "cap", "Heading, true", false);
			this.sAltitude = saisie(p, 200, 340, 182, "altitude", "Elevation", false);

			/* deux saisies possibles pour le vent et pour la pression : la meme place, une seule visible */
			const a = this.air = bloc(1, "Wind and weather", "air", [() => P.manuel("air"), () => P.airSim(), () => P.airPlan(plan())]);
			const double = (y, k1, n1, k2, n2) => {
				const c1 = boite(a.c, "", 0, y, 392, 62), c2 = boite(a.c, "", 0, y, 392, 62);
				return [new Vu(c1), new Vu(c2, false), saisie({ c: c1 }, 10, 0, 372, k1, n1, true), saisie({ c: c2 }, 10, 0, 372, k2, n2, true)];
			};
			this.dDe = double(142, "de", "Wind from, true", "axe", "Headwind");
			this.dVent = double(208, "vent", "Wind speed", "travers", "Crosswind");
			this.sTemp = saisie(a, 10, 274, 372, "temp", "Temperature", true);
			this.dQnh = double(340, "qnh", "QNH", "altP", "Pressure altitude");

			const v2 = this.avion = bloc(2, "Airplane", "avion", [() => P.manuel("avion"), () => P.avionSim(), () => P.avionPlan(plan())]);
			this.sMasse = saisie(v2, 10, 142, 372, "masse", "Weight", true);
			this.sSep = new Saisie(v2.c, 10, 208, 372, 62, "perfs-separateur", "INERT SEP", null, touche(() => P.separateur()));
			boite(v2.c, "filet", 16, 280, 360, 2);
			/* montee initiale au decollage, remise des gaz a l'atterrissage : la premiere ligne le dit */
			this.monteeNom = new Texte(v2.c, "t24 leg g", 16, 284, 200, 40);
			this.montee = ["", "Rate of climb", "Time per 1,000 ft"].map((t, i) => { if (t) { etiquette(v2.c, "t24 leg g", 16, 284 + i * 40, 200, 40, t); } return new Texte(v2.c, "t26 gras d", 190, 284 + i * 40, 190, 40); });

			/* piste a l'echelle : roulage, distance jusqu'a 50 ft, longueur */
			const d = carte(z, 0, 498, 640, 172);
			this.legendes = [["p-roulage", "Ground roll"], ["p-air", "To 50 ft"], ["p-piste", "Runway"]].map((q, i) => { boite(d, "pastille " + q[0], 18 + i * 206, 14, 16, 16); return { nom: q[1], t: new Texte(d, "t24 g", 40 + i * 206, 6, 180, 32) }; });
			const s = dessin(d, 0, 0, 636, 168);
			this.g = { x: 18, l: 600 };
			this.dPiste = new Attribut(forme(s, "path", "piste", { d: "M0 0" }), "d");
			this.dAxe = new Attribut(forme(s, "path", "piste-axe", { d: "M0 0" }), "d");
			this.dRoulage = new Attribut(forme(s, "path", "b-roulage", { d: "M0 0" }), "d");
			this.dAir = new Attribut(forme(s, "path", "b-air", { d: "M0 0" }), "d");
			this.dHors = new Attribut(forme(s, "path", "b-hors", { d: "M0 0" }), "d");
			this.seuil = new Texte(d, "t26 gras g", 40, 52, 120, 44);
			this.echelle = new Texte(d, "t24 leg c", 18, 134, 600, 30);

			const nt = carte(z, 656, 498, 564, 172);
			this.notes = [0, 1, 2, 3, 4].map(i => new Texte(nt, "t24 g", 16, 8 + i * 31, 530, 30));

			this.tuiles = [0, 1, 2, 3, 4, 5, 6, 7].map(i => { const t = boite(z, "tuile", i * 153, 682, 149, 112); return { n: new Texte(t, "t24 leg c", 0, 6, 149, 28), v: new Texte(t, "t36 gras c", 0, 36, 149, 42), s: new Texte(t, "t24 leg c", 0, 78, 149, 28) }; });
			const f = boite(z, "carte", 0, 804, 1220, 60);
			this.source = new Texte(f, "t24 leg c", 10, 0, 1196, 56);

			/* choix de la piste parmi celles du terrain */
			this.listeTitre = new Texte(v, "t32 gras g", 8, 0, 1200, 64);
			this.choix = [];
			for (let i = 0; i < PISTES_PAR_ECRAN; i++) {
				const b = new Bouton(v, (i % 2) * 614, 76 + Math.floor(i / 2) * 98, 606, 90, "perfs-choix-" + (i + 1), "", () => {
					/* la piste ecrite sur ce bouton, pas celle qui a pris son rang ; si le terrain a change, la liste se ferme */
					const q = this.choix[i].p;
					if (q && P.ici.piste.terrain === this.terrainListe) { P.choisirPiste(q); }
					this.ouvrirListe(false);
				});
				this.choix.push({ p: null, vu: new Vu(b.e, false), etat: b.etat, nom: new Texte(b.e, "t40 gras g", 24, 0, 110, 86), l1: new Texte(b.e, "t26 gras g", 140, 8, 450, 34), l2: new Texte(b.e, "t24 g", 140, 44, 450, 32) });
			}
			new Bouton(v, 0, 782, 300, 76, "perfs-liste-retour", "Back", () => this.ouvrirListe(false));
			this.plus = new Bouton(v, 920, 782, 300, 76, "perfs-liste-suite", "More", () => { const t = P.ici.piste.terrain; if (!t || t !== this.terrainListe) { this.ouvrirListe(false); return; } const n = t.pistes.length; this.debut = this.debut + PISTES_PAR_ECRAN < n ? this.debut + PISTES_PAR_ECRAN : 0; this.peindreListe(); });
			this.plusVu = new Vu(this.plus.e, false);
		}
		/* premiere ouverture au sol : l'avion, l'air autour de lui et la piste devant lui ; ensuite l'air est relu a chaque ouverture, tant que le pilote n'a rien change */
		demarrer() {
			const P = this.T.perfs, V = this.T.V;
			this.cle = "";
			this.ouvrirListe(false);
			if (!P.ouverte) { P.ouverte = true; P.sens = V.sol > 0.5 ? "decollage" : "atterrissage"; if (V.sol > 0.5) { P.airSim(); P.pisteSim(); } }
			else if (P.ici.air.source === "sim" && P.ici.air.autour && V.sol > 0.5) { P.airSim(); }
		}
		saisir(cle) {
			const T = this.T, P = T.perfs, d = CHAMPS[cle], fini = x => { P.fixer(cle, x); this.maj(T.V, 0); }, passer = (texte, vers) => [texte, () => { if (vers) { vers(); } }];
			const plus = {};
			if (cle === "de" || cle === "vent") { plus.autre = passer("Enter headwind and crosswind instead", () => { P.composantes(true); this.saisir("axe"); }); }
			if (cle === "axe" || cle === "travers") { plus.autre = passer("Enter direction and speed instead", () => { P.composantes(false); this.saisir("de"); }); }
			if (cle === "altP") { plus.autre = passer("Enter QNH instead", () => this.saisir("qnh")); }
			if (cle === "qnh") {
				/* hectopascals, ou pouces de mercure : les deux plages ne se touchent pas */
				plus.autre = passer("Enter pressure altitude instead", () => this.saisir("altP"));
				const bas = Math.ceil(d.min / HPA_PAR_POUCE * 100 - 1e-6) / 100, haut = Math.floor(d.max / HPA_PAR_POUCE * 100 + 1e-6) / 100, plage = milliers(d.min) + " to " + milliers(d.max) + " hPa, or " + bas.toFixed(2) + " to " + haut.toFixed(2) + " inHg";
				plus.point = true; plus.longueur = 5; plus.aide = plage;
				plus.valider = t => { const x = Number(t), h = x < 100 ? x * HPA_PAR_POUCE : x; if (!(h >= d.min && h <= d.max)) { return "Outside " + plage; } fini(h); return ""; };
			}
			saisirNombre(T, d, P.lire(cle), fini, plus);
		}
		ouvrirListe(oui) { if (oui !== this.listeOuverte) { ecranChange(); } this.listeOuverte = oui; this.principal.mettre(!oui); this.liste.mettre(oui); if (oui) { this.peindreListe(); } else { this.choix.forEach(c => c.vu.mettre(false)); this.plusVu.mettre(false); this.cle = ""; this.maj(this.T.V, 0); } }
		peindreListe() {
			const P = this.T.perfs, F = P.ici, t = this.terrainListe = F.piste.terrain, a = F.air;
			this.listeTitre.mettre(t.icao + "  " + couper(t.nom, 40) + ": choose a runway");
			this.choix.forEach((c, i) => {
				const p = c.p = t.pistes[this.debut + i] || null;
				c.vu.mettre(!!p);
				if (!p) { return; }
				const w = a.composantes || !connu(a.vent) ? null : ventPiste(a.de, a.vent, p.capVrai, a.variable), x = w ? Math.round(w.axe) : 0, y = w ? Math.round(w.travers) : 0;
				c.etat.mettre(p.nom === F.piste.nom ? "choisi" : "");
				c.nom.mettre(p.nom);
				c.l1.mettre(distance(P.longueurDe(p, F.sens)) + ", " + p.surface.toLowerCase() + (p.piste === null ? ": not in manual" : ""));
				c.l2.mettre(!w ? "Wind not set" : a.vent === 0 ? "Wind calm" : (x < 0 ? "Tailwind " : "Headwind ") + Math.abs(x) + " kt, crosswind " + y + " kt" + (w.cote === "L" ? " from left" : w.cote === "R" ? " from right" : ""));
			});
			this.plusVu.mettre(t.pistes.length > PISTES_PAR_ECRAN);
		}
		maj(V, n) {
			if (n % 2) { return; }
			const P = this.T.perfs, F = P.ici, b = F.piste, a = F.air, v = F.avion, plan = this.T.vol.plan, sol = V.sol > 0.5, maintenant = Date.now() / 1000;
			/* le terrain a change sous la liste : ses pistes ne sont plus celles de la fiche */
			if (this.listeOuverte) { if (b.terrain !== this.terrainListe) { this.ouvrirListe(false); } return; }
			/* recalcul seulement si une donnee a change de facon visible : l'avion, suivi en direct, est arrondi, et l'age du plan compte en heures */
			const m = P.avion(F), cle = [P.version, P.sens, Math.round(m.masse / 5), Math.round(V.masse / 20), sol, m.separateur, U.code, !!plan, Math.floor(maintenant / 3600)].join("/");
			if (cle === this.cle) { return; }
			this.cle = cle;
			const X = P.resultat(), R = X.R, decolle = F.sens === "decollage", ou = (x, f) => connu(x) ? f(x) : RIEN, bon = R && !R.refus;
			this.sens.mettre(decolle ? 0 : 1);
			const peindreBloc = (q, x, secours) => { q.dit.mettre(x.dit || secours, x.attend ? "cyan" : x.ton); q.choix.mettre(x.attend || SOURCES[x.source] === undefined ? -1 : SOURCES[x.source], k => k === 2 && !this.T.vol.plan); };
			peindreBloc(this.piste, b, "No runway chosen"); peindreBloc(this.air, a, "No weather yet"); peindreBloc(this.avion, v, "Live from the airplane");

			this.sTerrain.v.mettre(b.icao || RIEN, b.icao ? "blanc" : "gris");
			this.sPiste.v.mettre(b.nom || RIEN, b.nom ? "blanc" : "gris");
			this.sLongueur.v.mettre(ou(b.longueur, x => milliers(nLongueur(x)) + " " + uniteLongueur()), connu(b.longueur) ? "blanc" : "ambre");
			this.sEtat.v.mettre(b.etat === null ? couper(b.surface || "Unknown", 12) + ": no data" : PISTES[b.etat][0], b.etat === null ? "ambre" : b.etatMain ? "cyan" : "blanc");
			this.sCap.v.mettre(ou(b.cap, x => trois(Math.round(x) || 360) + "\u00b0"), "blanc");
			this.sAltitude.v.mettre(ou(b.altitude, x => milliers(x) + " ft"), "blanc");

			const variable = a.variable && !a.composantes;
			this.dDe[0].mettre(!a.composantes); this.dDe[1].mettre(a.composantes); this.dVent[0].mettre(!a.composantes); this.dVent[1].mettre(a.composantes);
			this.dDe[2].v.mettre(variable ? "variable" : connu(a.de) ? trois(Math.round(a.de) || 360) + "\u00b0" : a.vent === 0 ? "calm" : RIEN, variable || connu(a.de) || a.vent === 0 ? "blanc" : "ambre");
			this.dVent[2].v.mettre(ou(a.vent, x => Math.round(x) + " kt" + (a.rafales ? ", gusts " + Math.round(a.rafales) : "")), connu(a.vent) ? "blanc" : "ambre");
			this.dDe[3].v.mettre(ou(a.axe, x => Math.round(x) + " kt" + (x < 0 ? ", tail" : "")), !connu(a.axe) || a.axe < 0 ? "ambre" : "blanc");
			this.dVent[3].v.mettre(ou(a.travers, x => Math.round(x) + " kt"), connu(a.travers) ? "blanc" : "ambre");
			this.sTemp.v.mettre(ou(a.temp, x => { const e = X.alt === null ? null : Math.round(x - isa(X.alt)); return Math.round(x) + " \u00b0C" + (e === null ? "" : ", ISA " + (e < 0 ? "-" : "+") + Math.abs(e)); }), connu(a.temp) ? "blanc" : "ambre");
			/* altitude-pression donnee par l'avion ou tapee : c'est elle qui sert, et le QNH n'est qu'un rappel */
			const directe = P.directe(F), altitudeSeule = directe && (!connu(a.qnh) || a.source === "main"), pa = X.alt === null ? "" : milliers(10 * Math.round(X.alt / 10)) + " ft";
			this.dQnh[0].mettre(!altitudeSeule); this.dQnh[1].mettre(altitudeSeule);
			this.dQnh[2].titre.mettre(pa ? "QNH (PA " + pa + ")" : "QNH"); this.dQnh[2].v.mettre(ou(a.qnh, x => Math.round(x) + " hPa"), connu(a.qnh) ? "blanc" : "ambre");
			this.dQnh[3].v.mettre(pa || RIEN, "blanc");

			this.sMasse.v.mettre(masse(X.masse), X.rampe ? "ambre" : "blanc");
			this.sSep.v.mettre(X.separateur ? "ON" : "OFF", X.separateur ? "cyan" : "blanc");

			/* montee initiale [O 5.10.1] ou remise des gaz, train sorti et volets LDG [O 5.10.10] : meme masse, meme altitude, meme temperature */
			const pf = X.alt !== null && connu(a.temp) ? performances({ masse: X.calcul, alt: X.alt, temp: a.temp, vent: 0, piste: 0, separateur: X.separateur }) : null, mt = pf && (decolle ? pf.montee : pf.remise), vz = mt && !mt.refus ? mt.vz : null;
			this.monteeNom.mettre(decolle ? "Climb speed" : "Go-around speed");
			this.montee[0].mettre(decolle ? "124 KIAS" : vz === null ? RIEN : mt.ias + " KIAS", "blanc");
			this.montee[1].mettre(!mt ? RIEN : vz === null ? "no table" : milliers(10 * Math.round(vz / 10)) + " ft/min", mt && vz === null ? "ambre" : "blanc");
			this.montee[2].mettre(vz === null ? RIEN : chrono(Math.round(60000 / vz)) + " min", "blanc");

			/* bandeau : une phrase, qui nomme la limite. Rouge : interdit ou trop court. Ambre : marge faible, ou piste assez longue avec une reserve, ecrite a cote */
			const manque = X.manque.concat(connu(b.longueur) || !bon ? [] : ["runway length"]), A = bon ? R.limites.map((t, i) => [t, i < R.graves ? "rouge" : "ambre"]).filter(q => !/^Margin /.test(q[0])) : [];
			/* la marge affichee est la difference des deux nombres affiches : le pilote peut la refaire. Le verdict, lui, garde les valeurs exactes */
			const pas = metres() ? 5 : 10, vu50 = bon ? pas * Math.ceil(nLongueur(R.d50) / pas - 1e-6) : 0, juge = !bon || R.marge === null ? "" : R.marge < 0 ? "court" : R.marge < 0.15 * R.d50 ? "juste" : "bon",
				ecart = juge ? Math.round(nLongueur(R.longueur)) - vu50 : 0, marge = juge === "court" ? Math.min(-1, ecart) : Math.max(0, ecart), brut = Math.floor(marge / vu50 * 100), pourcent = juge === "bon" ? Math.max(15, brut) : juge === "juste" ? Math.min(14, brut) : brut;
			let mot = "", ton = "";
			if (X.manque.length || (bon && R.etat === "")) { mot = "Missing: " + manque.join(", "); ton = "leg"; }
			else if (R.refus) { mot = R.refus; ton = "rouge"; }
			else if (R.etat === "non") { mot = A.shift()[0]; ton = "rouge"; if (juge === "court") { mot = "Runway too short by " + milliers(-marge) + " " + uniteLongueur(); } }
			else if (juge === "juste") { mot = "Short margin: " + milliers(marge) + " " + uniteLongueur() + " (+" + pourcent + "%), below 15%"; ton = "ambre"; }
			else { mot = "Runway OK, margin " + milliers(marge) + " " + uniteLongueur() + " (+" + pourcent + "%)"; ton = R.etat === "bon" ? "vert" : "ambre"; }
			this.bandeau.mettre(mot, ton);

			/* ce qui demande une decision (A), puis ce que le calcul ne compte pas, ou compte au plus prudent (G) */
			const G = [];
			if (a.source !== "main" && a.icao && b.icao && a.icao !== b.icao) { A.push(["Weather is for " + a.icao + ", runway at " + b.icao, "ambre"]); }
			if (X.rampe) { A.push(["Ramp weight: burn " + masseHaut(X.rampe) + " before takeoff", "ambre"]); }
			if (decolle && v.source === "plan" && plan && sol && V.masse > 2000 && Math.abs(V.masse - v.masse - (plan.carburant.roulage || 0)) > ECART_PLAN) { A.push(["Airplane now " + masse(V.masse) + ": tap Simulator", "ambre"]); }
			if (a.source === "plan" && plan) { const age = agePlan(plan.date, maintenant); if (!connu(plan.date) || age[1] === "ambre") { A.push(["Weather from a plan " + (connu(plan.date) ? age[0] : "without a date"), "ambre"]); } }
			if (a.rafales && !a.composantes) { A.push(["Gusts are not counted: no figure in the manual", "ambre"]); }
			if (!variable && !a.composantes && a.vent > 0 && !connu(a.de)) { A.push(["No wind direction: counted as full tailwind", "ambre"]); }
			if (a.composantes && connu(a.axe) && !connu(a.travers)) { A.push(["Crosswind not entered: not checked", "ambre"]); }
			if (juge === "juste") { G.push(["The 15% margin is not in the manual: your call", "leg"]); }
			if (X.manque.length && b.icao && !b.terrain) { G.push(["Enter the runway length, heading and elevation", "leg"]); }
			if (!decolle && v.source === "sim" && sol) { G.push(["Current weight: trip fuel not deducted", "leg"]); }
			if (variable) { G.push(["Variable wind: counted as full tailwind", "leg"]); }
			if (bon) { R.notes.forEach(t => G.push([t, "leg"])); } else if (vz !== null && mt.garde.length) { G.push([(decolle ? "Climb" : "Go-around") + ": figures for " + mt.garde.join(", "), "leg"]); }
			const N = A.concat(G);
			if (b.etat !== null && !b.etatMain && connu(b.longueur)) { N.push(["Runway counted as " + (b.etat === 0 ? "dry" : PISTES[b.etat][0].toLowerCase()) + ": check it yourself", "leg"]); }
			if (N.length > 5) { const k = N.length - 4; N.length = 4; N.push(["and " + k + " more remarks", "leg"]); }
			this.notes.forEach((l, i) => l.mettre(N[i] ? N[i][0] : "", N[i] ? N[i][1] : ""));

			/* resultats : distances arrondies vers le haut */
			const u = uniteLongueur(), nue = x => distance(x).replace(" " + u, ""), w = X.w, axe = w.axe === null ? null : Math.round(w.axe);
			const T = (decolle ? [["Rotation, VR", bon ? R.vr : null, "KIAS"], ["At 50 ft", bon ? R.v50 : null, "KIAS"]] : [["Approach", bon ? R.vapp : null, "KIAS"], ["Touchdown", bon ? R.vtoucher : null, "KIAS"]]).concat([
				["Ground roll", bon ? nue(R.roulage) : null, u], ["Over 50 ft", bon ? nue(R.d50) : null, u],
				["Margin", juge ? milliers(marge) : null, juge ? u + ", " + (marge < 0 ? "" : "+") + pourcent + "%" : u, { bon: "vert", juste: "ambre", court: "rouge" }[juge] || "blanc"],
				[axe < 0 ? "Tailwind" : "Headwind", axe === null ? null : Math.abs(axe), "kt", axe < 0 ? "ambre" : "blanc"], ["Crosswind", w.travers === null ? null : Math.round(w.travers), "kt" + (w.cote === "L" ? ", from left" : w.cote === "R" ? ", from right" : ""), w.travers > 20.05 ? "ambre" : "blanc"],
				decolle ? ["Torque", bon ? Math.round(R.couple) : null, "%, brakes off"] : ["Stall, LDG", bon ? R.vs : null, "KIAS"]]);
			this.tuiles.forEach((t, i) => { const q = T[i], vide = q[1] === null; t.n.mettre(q[0]); t.v.mettre(vide ? RIEN : String(q[1]), vide ? "gris" : q[3] || "blanc"); t.s.mettre(vide ? "" : q[2]); });
			this.dessiner(bon ? R : null, b, decolle);
			this.source.mettre(decolle ? "Manual tables 5.9 and 5.10.1: flaps TO, short takeoff procedure, level runway. For simulation use only." : "Manual tables 5.14 and 5.10.10: flaps LDG, maximum braking without reverse, level runway. For simulation use only.");
		}
		/* de gauche a droite, dans le sens du mouvement. Au decollage : roulage puis montee a 50 ft ; a l'atterrissage : descente depuis 50 ft puis roulage */
		dessiner(R, b, decolle) {
			const g = this.g, L = connu(b.longueur) ? b.longueur : 0, d50 = R ? R.d50 : 0, k = g.l / Math.max(L, d50, 1), px = x => (g.x + x * k).toFixed(1), rect = (x0, x1, y0, y1) => x1 > x0 ? "M" + px(x0) + " " + y0 + "H" + px(x1) + "V" + y1 + "H" + px(x0) + "Z" : "M0 0";
			this.dPiste.mettre(rect(0, L, 52, 96));
			this.dAxe.mettre(L ? "M" + (g.x + 70) + " 74H" + Math.max(g.x + 70, g.x + L * k - 14).toFixed(1) : "M0 0");
			const r = R ? R.roulage : 0;
			this.dRoulage.mettre(R ? decolle ? rect(0, r, 106, 122) : rect(d50 - r, d50, 106, 122) : "M0 0");
			this.dAir.mettre(R ? decolle ? rect(r, d50, 106, 122) : rect(0, d50 - r, 106, 122) : "M0 0");
			this.dHors.mettre(R && L && d50 > L ? rect(L, d50, 100, 104) : "M0 0");
			this.seuil.mettre(L ? b.nom : "");
			this.legendes[0].t.mettre("Roll " + (R ? distance(R.roulage) : RIEN)); this.legendes[1].t.mettre("50 ft " + (R ? distance(R.d50) : RIEN)); this.legendes[2].t.mettre("Rwy " + (L ? milliers(nLongueur(L)) + " " + uniteLongueur() : RIEN));
			this.echelle.mettre(!R ? "" : decolle ? "Brake release on the left" : "Threshold on the left, crossed at 50 ft");
		}
	}
	PagePerfs.cles = ["masse", "altP", "air", "vent", "ventDe", "capVrai", "separateur", "qnh", "lat", "lon"];
	/* ---------- 9. Reglages ---------- */

	/* identifiant masque, sauf les deux derniers chiffres */
	const masquer = t => t.replace(/\d(?=\d\d)/g, "*");
	const CHIFFRES_ID = 9;

	class PageReglages {
		constructor(r, T) {
			this.T = T;
			this.tiers = false;
			this.onglets = new Choix(r, 0, 0, 640, 64, "reglages-onglet", ["General", "3rd Party Programs"], i => this.montrer(i === 1));
			const g = boite(r, "", 0, 76, 1220, 788), t = boite(r, "", 0, 76, 1220, 788);
			this.vues = [new Vu(g), new Vu(t, false)];

			const c = carte(g, 0, 0, 1220, 208, "Brightness");
			this.lum = new Texte(c, "t40 gras c", 500, 10, 220, 52);
			new Bouton(c, 20, 78, 130, 108, "reglages-lum-moins", "-", () => this.regler(this.valeur() - 10));
			new Bouton(c, 1066, 78, 130, 108, "reglages-lum-plus", "+", () => this.regler(this.valeur() + 10));
			this.crans = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((i, k) => { const e = boite(c, "cran", 168 + k * 88, 78, 80, 108); e.setAttribute("nom", "reglages-lum-" + i * 10); toucher(e, () => this.regler(i * 10)); return new Etat(e); });

			const u = carte(g, 0, 220, 1220, 250, "Units");
			this.u = [["Weights and forces", 1, "Pounds (lb)", "Kilograms (kg)"], ["Fuel", 2, "Gallons (gal)", "Liters (L)"], ["Distances", 4, "Feet (ft)", "Meters (m)"]].map((q, i) => {
				const x = 20 + i * 400;
				etiquette(u, "t26 leg c", x, 48, 376, 36, q[0]);
				return { bit: q[1], b: [0, 1].map(k => new Bouton(u, x, 88 + k * 76, 376, 68, "reglages-unite-" + q[1] + "-" + k, q[2 + k], () => T.unites(q[1], k))) };
			});

			const a = carte(g, 0, 482, 602, 158, "Tablet");
			new Bouton(a, 20, 56, 274, 80, "reglages-ranger", "Stow", () => T.ranger());
			new Bouton(a, 306, 56, 274, 80, "reglages-eteindre", "Turn screen off", () => T.allumer(false));
			const s = carte(g, 618, 482, 602, 158, "Link to airplane");
			this.liaison = new Texte(s, "t32 gras c", 20, 52, 560, 44);
			this.detail = new Texte(s, "t24 leg c", 20, 98, 560, 36);
			const b = carte(g, 0, 652, 1220, 136);
			etiquette(b, "t28 gras c", 20, 12, 1178, 40, "Raystudio tablet for TBM 960");
			etiquette(b, "t24 leg c", 20, 54, 1178, 32, "When off, tap the screen to turn it back on. When stowed, it sits in its slot in the instrument panel.");
			etiquette(b, "t24 leg c", 20, 88, 1178, 32, "For simulation use only.");

			/* autres programmes : SimBrief */
			const d = carte(t, 0, 0, 602, 788);
			etiquette(d, "t32 gras g", 20, 12, 540, 48, "SimBrief ID");
			etiquette(d, "t26 leg g libre", 20, 64, 556, 76, "Your Pilot ID: digits only. It is shown on simbrief.com, in Account Settings.");
			const e = boite(d, "afficheur", 20, 152, 558, 92);
			this.id = new Texte(e, "t48 gras c", 10, 10, 534, 70);
			const bt = (x, l, nom, texte, f) => new Bouton(d, x, 256, l, 72, "reglages-id-" + nom, texte, f, "", "t26");
			this.voir = bt(20, 178, "voir", "Show", () => { if (!(T.V.simbrief > 0) && !this.texte) { T.dire("No SimBrief ID to show.", "refus"); return; } this.clair = !this.clair; this.peindre(); });
			this.verifier = bt(210, 178, "verifier", "Check", () => this.controler());
			this.supprimer = bt(400, 178, "supprimer", "Delete", () => { if (!(T.V.simbrief > 0)) { T.dire("No SimBrief ID to delete.", "refus"); return; } T.confirmer("Delete your SimBrief ID?", "Flight plan import will stop working\nuntil you enter it again.", () => { this.oublier(); T.ecrireTab("SIMBRIEF_ID", "simbrief", 0); this.peindre(); }); });
			this.verdict = [0, 1, 2, 3].map(i => new Texte(d, i ? "t26 g" : "t30 gras g", 20, 356 + (i ? 10 : 0) + i * 42, 556, 42));
			etiquette(d, "t24 leg g libre", 20, 640, 556, 130, "Kept in the simulator for your next flights. Sent to simbrief.com only, and only when you press Check or Import from SimBrief.");

			const k = carte(t, 618, 0, 602, 788, "Enter your SimBrief ID"), f = boite(k, "afficheur", 20, 56, 558, 92);
			this.tape = new Texte(f, "t48 gras c", 10, 10, 534, 70);
			this.texte = "";
			this.clair = false;
			const touche = (i, j, nom, texte, action) => new Bouton(k, 20 + i * 190, 164 + j * 108, 178, 98, "reglages-id-" + nom, texte, action, "", "t40");
			["123", "456", "789"].forEach((l, j) => l.split("").forEach((x, i) => touche(i, j, x, x, () => this.taper(x))));
			touche(0, 3, "effacer", "Clear", () => { this.texte = ""; this.peindre(); });
			touche(1, 3, "0", "0", () => this.taper("0"));
			touche(2, 3, "retour", "Del", () => { this.texte = this.texte.slice(0, -1); this.peindre(); });
			this.enregistrer = new Bouton(k, 20, 604, 558, 96, "reglages-id-enregistrer", "Save", () => this.garder(), "danger", "t32");
			this.regle = new Texte(k, "t24 leg c", 20, 716, 556, 40);
		}
		montrer(tiers) { this.tiers = tiers; this.vues[0].mettre(!tiers); this.vues[1].mettre(tiers); this.onglets.mettre(tiers ? 1 : 0); this.peindre(); this.maj(this.T.V, 0); }
		demarrer() { this.texte = ""; this.clair = false; this.montrer(false); }

		/* ---- identifiant SimBrief ---- */
		taper(x) { if (this.texte.length < CHIFFRES_ID && !(x === "0" && !this.texte)) { this.texte += x; } this.peindre(); }
		oublier() { const F = this.T.vol; F.verdict = null; F.erreur = ""; F.version++; this.texte = ""; this.clair = false; }
		garder() {
			const T = this.T;
			if (!SimBrief.adresse(this.texte)) { T.dire("Type your Pilot ID first.", "refus"); return; }
			const x = Number(this.texte);
			this.oublier();
			T.ecrireTab("SIMBRIEF_ID", "simbrief", x);
			T.dire("SimBrief ID saved.", "bon");
			this.peindre();
		}
		/* une demande, et ce qu'elle a donne ; le plan deja importe n'est pas remplace */
		controler() {
			const T = this.T, F = T.vol;
			if (F.occupe) { if (F.annuler) { F.annuler(); } return; }
			if (!(T.V.simbrief > 0)) { T.dire("Save your Pilot ID first.", "refus"); return; }
			F.verdict = [["Asking SimBrief...", "cyan"]];
			F.telecharger(T.V.simbrief, false, r => {
				const p = r.plan, avis = p ? autreAvion(p.type) : "";
				F.verdict = p ? [["SimBrief ID works", "vert"], ["Latest plan: " + couper(p.vol || "no callsign", 14) + ", " + p.depart.icao + " to " + p.arrivee.icao, "blanc"], [avis || p.type, avis ? "ambre" : "blanc"], [agePlan(p.date, Date.now() / 1000)[0].replace(/^./, c => c.toUpperCase()) + ", not imported yet", "leg"]]
					: troncons(r.erreur, 36).map(t => [t, "ambre"]).concat(troncons(/Pilot ID/.test(r.erreur) ? "Check the digits, then save them again." : aideImport(r.erreur), 42).map(t => [t, "blanc"]));
			});
		}
		peindre() {
			const T = this.T, F = T.vol, x = T.V.simbrief, s = x > 0 ? String(Math.round(x)) : "";
			this.id.mettre(s ? (this.clair ? s : masquer(s)) : "not set", s ? "blanc" : "gris");
			this.voir.mettre(this.clair ? "Hide" : "Show", s || this.texte ? "" : "gris");
			this.supprimer.etat.mettre(s ? "" : "gris");
			this.verifier.mettre(F.occupe ? "Cancel" : "Check", F.occupe ? "appel" : s ? "" : "gris");
			this.tape.mettre(this.texte ? (this.clair ? this.texte : masquer(this.texte)) : "-", this.texte ? "blanc" : "gris");
			this.regle.mettre(this.texte.length >= CHIFFRES_ID ? CHIFFRES_ID + " digits at most" : "Digits only");
			this.enregistrer.etat.mettre(this.texte ? "" : "gris");
			this.verdict.forEach((l, i) => { const q = F.verdict && F.verdict[i]; l.mettre(q ? q[0] : "", q ? q[1] : ""); });
		}

		valeur() { const x = this.T.V.lum; return x >= 10 ? 10 * Math.round(Math.min(x, 100) / 10) : REGLAGES.luminosite; }
		regler(x) { x = borner(x, 10, 100); this.T.ecrireTab("TAB_LUM", "lum", x); this.T.eclairer(); this.maj(this.T.V, 0); }
		maj(V, n) {
			if (n % 2) { return; }
			if (this.tiers) { this.peindre(); return; }
			const x = this.valeur(), relie = this.T.relie;
			this.lum.mettre(x + "%", "blanc");
			this.crans.forEach((e, k) => e.mettre(10 * (k + 1) <= x ? "plein" : "vide"));
			this.u.forEach(q => { const k = (U.code & q.bit) > 0 ? 1 : 0; q.b[0].etat.mettre(k ? "" : "choisi"); q.b[1].etat.mettre(k ? "choisi" : ""); });
			this.liaison.mettre(relie ? "SYSTEMS CONNECTED" : "NO DATA", relie ? "vert" : "ambre");
			this.detail.mettre(relie ? "Receiving FADEC, wear and vibration data" : "Airplane systems are not responding");
		}
	}
	PageReglages.cles = ["simbrief"];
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
	/* Etat du moteur, notre indicateur [E], pas une donnee du constructeur : 100 - usure de la piece la plus usee, car une seule piece finie suffit a clouer l'avion.
	 * Ambre a 40 % ou moins, rouge a 15 % ou moins : les seuils de la page Service (usure de 60 et 85 %).
	 * Arrondi vers le haut : l'usure de 59,6 donne 41 % en vert, jamais 40 % en vert ; chiffre, barre et couleur disent toujours la meme chose.
	 * Le resultat est rendu dans un objet garde, sans rien allouer. */
	const ETAT_MOTEUR = { valeur: 100, piece: PIECES_MOTEUR[0], usure: 0, couleur: "vert" };
	function etatMoteur(V) {
		let pire = -1;
		for (let i = 0; i < PIECES_MOTEUR.length; i++) { const u = borner(usureDe(PIECES_MOTEUR[i], V), 0, 100); if (u > pire) { pire = u; ETAT_MOTEUR.piece = PIECES_MOTEUR[i]; } }
		ETAT_MOTEUR.usure = pire;
		ETAT_MOTEUR.valeur = Math.ceil(100 - pire);
		ETAT_MOTEUR.couleur = couleurUsure(pire);
		return ETAT_MOTEUR;
	}

	/* calage montre par notre modele 3D (TBM960_HELICE.xml) : celui du simulateur, ou celui de l'automatisme de drapeau s'il est plus grand */
	const calagePales = V => V.calage > 11 ? Math.max(V.calageSim, V.calage) : V.calageSim;
	const motCalage = a => a > 80 ? "FEATHER" : a < 0 ? "REVERSE" : a < 19.5 ? "BETA" : "FLIGHT";      /* 19,5 : petit pas en vol [O 1.3.1] */

	/* tension : meme regle que l'instrument de secours du cockpit, la barre quand la batterie y est reliee, sinon la batterie seule */
	const tensionBatterie = V => V.batInter > 0.5 && V.barreVolts > 1 ? V.barreVolts : V.batVolts > 1 ? V.batVolts : NaN;
	/* charge en %, NaN si le jeu ne la donne pas ; un zero n'est cru que si une charge a deja ete lue : une variable muette vaut 0 elle aussi */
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

		oublier() { for (let i = 0; i < this.releves.length; i++) { this.releves[i] = NaN; } this.sens = 0; }
		/* sens reel du courant, lu sur la charge elle-meme en huit secondes : 1 monte, -1 descend, 0 inconnu */
		tendance(charge, t) {
			const R = this.releves, n = R.length;
			if (t - this.releveT > 3000) { this.oublier(); }
			if (t - this.releveT < 990) { return this.sens; }
			this.releveT = t; R[this.rang] = charge; this.rang = (this.rang + 1) % n;
			const ecart = charge - R[this.rang];
			this.sens = ecart > 0.004 ? 1 : ecart < -0.004 ? -1 : 0;
			return this.sens;
		}
		majBatterie(V) {
			/* une source branchee ou retiree : la tendance d'avant ne vaut plus */
			const sources = (V.batInter > 0.5) + 2 * (V.parc > 0.5) + 4 * (V.lanceur > 0.5) + 8 * !!this.gen;
			if (sources !== this.sources) { this.sources = sources; this.oublier(); }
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
	/* ============================== 11. Instrument ============================== */

	const PAGES = [
		{ nom: "Home", titre: "Airplane status", classe: PageAccueil, i: "M22 3L26 14L42 23V27L26 23L25 35L31 39V42L22 40L13 42V39L19 35L18 23L2 27V23L18 14Z" },
		{ nom: "Flight", titre: "Flight plan", classe: PageVol, i: "M5 35a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M31 9a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M13 35H27A7 7 0 0 0 27 21H17A6 6 0 0 1 17 9H31" },
		{ nom: "Engine", titre: "Engine and FADEC", classe: PageMoteurs, i: "M7 34A18 18 0 1 1 37 34M22 25L32 13M20 25a2 2 0 1 0 4 0a2 2 0 1 0 -4 0" },
		{ nom: "Weight", titre: "Fuel and weight", classe: PageMasse, i: "M22 4C30 16 36 21 36 28A14 14 0 0 1 8 28C8 21 14 16 22 4ZM15 29A7 7 0 0 0 22 36" },
		{ nom: "Ground", titre: "Ground handling", classe: PageSol, i: "M4 40H40M10 40V5H34V40M28 21V26" },
		{ nom: "Service", titre: "Wear and maintenance", classe: PageEntretien, i: "M31 5A11 11 0 0 0 19 19L5 33A4 4 0 0 0 11 39L25 25A11 11 0 0 0 39 13L32 20L25 18L24 12Z" },
		{ nom: "Vibration", titre: "Vibration and control forces", classe: PageVibrations, i: "M2 22H9L14 8L20 36L26 12L31 28L34 22H42" },
		{ nom: "Performance", titre: "Performance tables", classe: PagePerfs, i: "M4 40H40M6 31L36 11M25 11H36V22" },
		{ nom: "Settings", titre: "Settings", classe: PageReglages, i: "M5 11H12M20 11H39M5 22H24M32 22H39M5 33H10M18 33H39M12 11a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M24 22a4 4 0 1 0 8 0a4 4 0 1 0 -8 0M10 33a4 4 0 1 0 8 0a4 4 0 1 0 -8 0" }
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
			/* gardes quand les pages sont refaites */
			this.vol = new Vol();
			this.charge = new Charge();
			this.differes = [];
		}
		get templateID() { return "TBM960_TABLETTE"; }
		get isInteractive() { return true; }

		connectedCallback() {
			super.connectedCallback();
			const adresse = String(this.getAttribute("url") || this.getAttribute("Url") || window.location.search || ""), q = /[?&]page=([1-9])/i.exec(adresse);
			this.pageAdresse = q ? Number(q[1]) : 0;
			this.racine = this.querySelector("#Tablette");
			this.noir = this.querySelector("#Noir");
			toucher(this.noir, () => this.allumer(true));
			this.lecteur = new Lecteur();
			this.V = this.lecteur.v;
			this.perfs = new Fiches(this.V);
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
			/* onglets de la page Engine ; caches pendant un message, qui passe a la meme place */
			this.onglets = ONGLETS_MOTEUR.map((nom, i) => { const b = new Bouton(h, 518 + i * 86, 5, i ? 100 : 78, 60, "moteur-onglet-" + (i + 1), nom, () => { this.pages[PAGE.moteur - 1].p.choisir(i); this.majOnglets(); }, "", "t24"); return { b: b, vu: new Vu(b.e, false) }; });
			this.puce = new Bouton(h, 866, 5, 270, 60, "alarmes", "", () => this.ouvrir(1), "puceAlarme", "t24");
			this.loupe = new Bouton(h, 1146, 5, 146, 60, "zoom", "Zoom", () => this.agrandir());
			new Bouton(h, 1302, 5, 146, 60, "ranger", "Stow", () => this.ranger(), "ranger");
			/* menu */
			const m = boite(r, "menu", 0, 72, 196, 912);
			this.menu = PAGES.map((p, i) => {
				const e = boite(m, "entree", 0, i * 101, 196, 101), s = dessin(e, 76, 11, 44, 44);
				e.setAttribute("nom", "menu-" + (i + 1));
				forme(s, "path", "icone", { d: p.i });
				etiquette(e, "t24 c", 0, 59, 196, 32, p.nom);
				boite(e, "marqueur", 0, 0, 8, 101);
				toucher(e, () => this.ouvrir(i + 1));
				return new Etat(e);
			});
			this.zone = boite(r, "zone", 220, 96, 1220, 864);
			/* panneau de chargement, a la place de la page ; fait au premier usage */
			this.couche = boite(r, "couche", 220, 96, 1220, 864);
			this.coucheVue = new Vu(this.couche, false);
			this.panneau = null;
			this.panneauOuvert = false;
			/* message passager, a la place du titre et de l'heure : il ne cache aucun bouton ; puis question */
			this.message = boite(r, "message", 252, 6, 602, 60);
			this.messageTexte = new Texte(this.message, "t24 gras c messageTexte", 14, 0, 570, 28);
			this.messageEtat = new Etat(this.message);
			this.messageVu = new Vu(this.message, false);
			this.clavier = new Clavier(r);
			this.voile = boite(r, "voile", 196, 72, 1268, 912);
			this.voileVu = new Vu(this.voile, false);
			const q = boite(this.voile, "question", 184, 270, 900, 340);
			this.qTitre = new Texte(q, "t40 gras c", 20, 40, 856, 56);
			this.qDetail = new Texte(q, "t28 c multi", 60, 116, 776, 80);
			new Bouton(q, 40, 228, 396, 78, "question-annuler", "Cancel", () => this.repondre(false));
			new Bouton(q, 460, 228, 396, 78, "question-confirmer", "Confirm", () => this.repondre(true), "danger");
		}

		/* ---- navigation ---- */
		ouvrir(n) {
			n = borner(Math.round(n) || 1, 1, PAGES.length);
			ecranChange();
			/* un message de la page d'avant ne suit pas, sauf s'il vient d'etre dit avec ce changement de page */
			if (n !== this.page && this.messageDebut !== this.horloge) { this.messageFin = 0; this.messageVu.mettre(false); }
			this.voileVu.mettre(false);
			this.suite = null;
			this.clavier.fermer();
			this.panneauOuvert = false;
			this.coucheVue.mettre(false);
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
			this.majOnglets();
		}
		majOnglets() { const oui = this.page === PAGE.moteur && !this.messageVu.v; this.onglets.forEach((o, i) => { o.vu.mettre(oui); o.b.etat.mettre(i === ongletMoteur ? "choisi" : ""); }); }

		/* reglages ouverts sur l'identifiant SimBrief */
		ouvrirTiers() { this.ouvrir(PAGE.reglages); this.pages[PAGE.reglages - 1].p.montrer(true); }

		/* ---- chargement : montrer, faire confirmer, ecrire, relire ---- */
		/* source : "plan" ou "avion" ; mode : CHARGE, CARBURANT ou TOUT */
		charger(source, mode) {
			const r = refusSol(this.V);
			if (r) { this.dire(r, "refus"); return; }
			if (source === "plan") { this.charge.depuisPlan(this.vol.plan, this.V, mode); } else { this.charge.depuisAvion(this.V, mode); }
			if (!this.panneau) { this.panneau = new PanneauCharge(this.couche, this); }
			ecranChange(CHANGE_LONG);
			this.pages[this.page - 1].vu.mettre(false);
			this.panneauOuvert = true;
			this.coucheVue.mettre(true);
			this.panneau.ouvrir();
		}
		fermerPanneau() { ecranChange(CHANGE_LONG); this.panneauOuvert = false; this.coucheVue.mettre(false); this.pages[this.page - 1].vu.mettre(true); this.pages[this.page - 1].p.maj(this.V, 0); }
		/* postes et gallons : valeurs a ecrire, ou null. fini(ecarts) une seconde apres, avec ce que le jeu a vraiment garde */
		ecrireCharge(postes, gallons, fini) {
			if (postes) { postes.forEach((w, i) => { ecrire("PAYLOAD STATION WEIGHT:" + (i + 1), "pounds", w); this.lecteur.poser("s" + (i + 1), w); }); }
			if (gallons) { gallons.forEach((g, i) => { ecrire("FUELSYSTEM TANK QUANTITY:" + (i + 1), "gallons", g); this.lecteur.poser(i ? "droite" : "gauche", Math.max(0, g - INUTILISABLE)); }); }
			this.plusTard(1000, () => { ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "gauche", "droite", "masse"].forEach(c => this.lecteur.relire(c)); fini(ecartsCharge(this.V, postes, gallons)); });
		}
		/* a l'heure de la tablette, qui s'arrete avec elle */
		plusTard(ms, f) { this.differes.push({ t: this.horloge + ms, f: f }); }

		/* ---- commandes de la tablette ---- */
		ecrireTab(nom, cle, valeur) { ecrire(PRE + nom, "number", valeur); this.lecteur.poser(cle, valeur); }
		ranger() { if (this.enGrand()) { this.agrandir(); } this.ecrireTab("TAB_VISIBLE", "visible", 0); }
		/* la vue rapprochee de la tablette est la septieme vue d'instrument de cameras.cfg : type 2, rang 6 */
		enGrand() { return Math.round(this.V.vueType) === 2 && Math.round(this.V.vueRang) === 6; }
		agrandir() {
			const grand = this.enGrand();
			if (!grand) { this.vueAvant = this.V.vueType > 0 ? [Math.round(this.V.vueType), Math.round(this.V.vueRang)] : [1, 1]; }
			const v = grand ? this.vueAvant || [1, 1] : [2, 6];
			ecrire("CAMERA VIEW TYPE AND INDEX:0", "number", v[0]);
			window.setTimeout(() => ecrire("CAMERA VIEW TYPE AND INDEX:1", "number", v[1]), 120);
		}
		allumer(oui) { ecranChange(CHANGE_LONG); this.ecrireTab("TAB_ALLUMEE", "allumee", oui ? 1 : 0); this.montrer(); }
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
		/* "" si un travail peut commencer */
		refusTravail() { const V = this.V; return this.travail ? "A job is already in progress." : refusSol(V) || (V.feu > 0.5 ? "Engine running: shut it down first." : demarreur(V) ? "Starter engaged: wait for it to stop." : ""); }
		demander(n) {
			const r = this.refusTravail();
			if (r) { this.dire(r, "refus"); return; }
			ecrire(PRE + "ENTRETIEN_ORDRE", "number", n);
			this.travail = n;
			this.travailFin = this.horloge + REGLAGES.reponseDuree;
			this.dire("Work requested...", "attente");
		}
		suivreTravail() {
			const x = Math.round(this.V.reponse);
			if (x === 0) { this.reponseLue = 0; }
			else if (x !== this.reponseLue) {
				this.reponseLue = x;
				if (x === -1) { this.dire("Refused: airplane in flight or moving.", "refus"); }
				else if (x === -2) { this.dire("Refused: engine running.", "refus"); }
				else { this.dire(TRAVAUX[x] ? TRAVAUX[x] + "." : "Job " + x + " done.", "bon"); }
				this.travail = 0;
				ecrire(PRE + "ENTRETIEN_REPONSE", "number", 0);
				this.lecteur.lire(true);
			}
			if (this.travail && this.horloge > this.travailFin) {
				this.travail = 0;
				ecrire(PRE + "ENTRETIEN_ORDRE", "number", 0);
				this.dire("Airplane systems not responding: job canceled.", "refus");
			}
		}

		/* ---- messages ---- */
		dire(texte, sorte) {
			/* trop long pour une ligne : coupe apres les deux-points */
			this.messageTexte.mettre(texte.length > 44 ? texte.replace(": ", ":\n") : texte);
			this.messageEtat.mettre(sorte);
			this.messageVu.mettre(true);
			this.majOnglets();
			this.messageDebut = this.horloge;
			this.messageFin = this.horloge + REGLAGES.messageDuree;
		}
		confirmer(titre, detail, suite) { this.qTitre.mettre(titre); this.qDetail.mettre(detail); this.suite = suite; ecranChange(CHANGE_LONG); this.voileVu.mettre(true); }
		repondre(oui) { const f = this.suite; this.suite = null; ecranChange(CHANGE_LONG); this.voileVu.mettre(false); if (oui && f) { f(); } }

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
				this.mouvement();
			} catch (e) {
				/* une panne ne doit ni figer les autres ecrans ni remplir le journal */
				const m = String(e);
				if (!this.defauts[m]) { this.defauts[m] = true; console.error("TBM960_Tablette: " + m + "\n" + (e.stack || "")); }
			}
		}
		/* schema anime : seulement tablette allumee et sortie, page Engine, onglet Live, sans question ni panneau par-dessus */
		mouvement() { if (this.affiche && this.page === PAGE.moteur && ongletMoteur === 0 && !this.panneauOuvert && !this.voileVu.v) { this.pages[PAGE.moteur - 1].p.animer(montre()); } }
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
			if (this.differes.length) { const prets = this.differes.filter(d => t >= d.t); this.differes = this.differes.filter(d => t < d.t); prets.forEach(d => d.f()); }
			if (n % 10 === 0) { this.vol.restaurer(); }
			/* deux secondes apres l'ouverture, tablette allumee ou non : le jeu met deux secondes a se brancher, elles ne seront plus prises sur la premiere recherche de terrain */
			if (n === 20) { Terrains.preparer(); }
			if (this.vol.plan !== this.planVu) { this.planVu = this.vol.plan; this.perfs.planChange(this.planVu); }
			if (n % 2 === 0) { this.montrer(); }
			if (!this.affiche) { return; }
			if (n % 3 === 0) { const g = this.enGrand(); this.loupe.mettre(g ? "Back" : "Zoom", g ? "choisi" : ""); }
			if (n % 5 === 0) {
				this.eclairer();
				/* une valeur hors de 0 a 7 est d'abord ramenee dans la plage, sinon elle ne serait jamais egale et l'ecran serait refait deux fois par seconde */
				const u = borner(Math.round(V.unites), 0, 7);
				if (u !== U.code) { this.changerUnites(u); }
				this.alarmes = alarmes(V);
				this.relie = V.fadec > 0.5 || V.itt !== 0 || V.ng > 0.1;
				const L = this.alarmes, grave = L.length ? L[0].n : 0, nb = L.filter(a => a.n >= 2).length;
				/* un message blanc n'est pas une alerte, mais "No alerts" en vert ferait croire qu'il n'y a rien a lire */
				this.puce.mettre(nb ? (nb > 1 ? nb + " alerts" : L[0].t) : !this.relie ? "No system data" : L.length > 1 ? L.length + " messages" : L.length ? L[0].t : "No alerts", nb ? String(grave) : !this.relie ? "2" : L.length ? "1" : "0");
				const s = Math.floor(V.zulu / 60);
				this.heure.mettre(V.zulu > 0 ? deux(Math.floor(s / 60) % 24) + ":" + deux(s % 60) + "Z" : "");
			}
			if (this.messageFin && t > this.messageFin) { this.messageFin = 0; this.messageVu.mettre(false); this.majOnglets(); }
			if (this.panneauOuvert) { this.panneau.maj(V, n); } else { this.pages[this.page - 1].p.maj(V, n); }
		}
	}

	/* acces aux calculs pour la page d'essai */
	Tbm960Tablette.outils = {
		PRE: PRE, LECTURES: LECTURES, COMMUN: COMMUN, PAGES: PAGES, AU_SOL: AU_SOL, TRAVAUX: TRAVAUX, POSTES: POSTES, MANUEL: MANUEL, U: U, performances: performances, chargement: chargement, limites: limites, alarmes: alarmes, interpoler: interpoler,
		PAGE: PAGE, PISTES: PISTES, SAISIES: SAISIES, CHAMPS: CHAMPS, SimBrief: SimBrief, Terrains: Terrains, Vol: Vol, Charge: Charge, Fiches: Fiches, Memoire: Memoire, reduirePlan: reduirePlan, relirePlan: relirePlan, trierPlan: trierPlan,
		autreAvion: autreAvion, agePlan: agePlan, masquer: masquer, ecartsCharge: ecartsCharge, utilisable: utilisable, lireMetar: lireMetar, ventPiste: ventPiste, altitudePression: altitudePression, calculPiste: calculPiste, cran: cran, couper: couper,
		ecartsLimites: ecartsLimites, masseHaut: masseHaut, heures: heures, autonomie: autonomie, TABLE_VR: TABLE_VR, PIECES: PIECES, etatMoteur: etatMoteur, chargeBatterie: chargeBatterie, calagePales: calagePales, aideImport: aideImport, troncons: troncons
	};

	registerInstrument("tbm960-tablette", Tbm960Tablette);
})();
