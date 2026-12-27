/*
 * TBM 960 : ecran de la tablette Raystudio (1464 x 984 points), reliee aux systemes de l'avion.
 *
 * Adresse dans panel.cfg :
 *   Rays/TBM960/Tablette/TBM960_Tablette.html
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

