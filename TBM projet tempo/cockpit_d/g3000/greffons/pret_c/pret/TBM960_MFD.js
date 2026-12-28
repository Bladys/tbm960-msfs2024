/* TBM960_MFD.js : greffon du TBM 960 pour le G3000 v2 du jeu. Assemble par outils/assemble.py : ne pas modifier ici, mais dans greffons/src. */
(function (sdk, garmin, common, mfd) {
"use strict";
const G = { VERSION: "28.12 10:02 bbf5" };
G.ADRESSE = ((document.currentScript && document.currentScript.src) || "coui://html_ui/Pages/VCockpit/Instruments/Rays/TBM960C/G3000/").replace(/[^\/]*$/, "");

/* ================ 00_base ================ */
/* 00_base.js : outils communs de nos pages (dessin, textes, jauges). Module assemble par outils/assemble.py dans une
   seule fonction ; G est l'objet commun a tous les modules. JavaScript ES2017 au plus, aucune dependance.
   Coordonnees : celles de la capture du vrai ecran (1 920 x 1 200), reduites par G.K = 2/3 pour les 1 280 x 800 de la page. */
G.VERSION = G.VERSION || "?";      /* posee par assemble.py : heure et empreinte des modules */
G.K = 2 / 3;
G.NS = "http://www.w3.org/2000/svg";
/* couleurs mesurees sur la capture du vrai ecran */
G.C = { vert: "#00ff00", jaune: "#ffff00", rouge: "#e11414", cyan: "#00ffff", magenta: "#ff00ff", blanc: "#ffffff", gris: "#808080", cadre: "#555555", noir: "#000000", bleu: "#0000ff" };

/* ---------- elements ---------- */
G.el = function (nom, att, parent) {
	const e = document.createElementNS(G.NS, nom);
	for (const k in att) { e.setAttribute(k, att[k]); }
	if (parent) { parent.appendChild(e); }
	return e;
};
G.div = function (parent, classe, style) {
	const e = document.createElement("div");
	if (classe) { e.className = classe; }
	for (const k in style) { e.style[k] = style[k]; }
	if (parent) { parent.appendChild(e); }
	return e;
};
/* un <svg> pose en absolu : zone x, y, l, h de la page d'origine, reduite par k */
G.cadre = function (parent, x, y, l, h, k) {
	const s = G.el("svg", { viewBox: x + " " + y + " " + l + " " + h, width: l * k, height: h * k }, parent);
	s.style.position = "absolute"; s.style.left = x * k + "px"; s.style.top = y * k + "px"; s.style.width = l * k + "px"; s.style.height = h * k + "px";
	return s;
};
G.rect = (p, x, y, l, h, c, att) => { const e = G.el("rect", { x: x, y: y, width: l, height: h, fill: c }, p); for (const k in att) { e.setAttribute(k, att[k]); } return e; };
G.trait = (p, x1, y1, x2, y2, c, e, att) => { const o = G.el("line", { x1: x1, y1: y1, x2: x2, y2: y2, stroke: c, "stroke-width": e }, p); for (const k in att) { o.setAttribute(k, att[k]); } return o; };
G.forme = (p, d, plein, trait, e, att) => { const o = G.el("path", { d: d, fill: plein || "none" }, p); if (trait) { o.setAttribute("stroke", trait); o.setAttribute("stroke-width", e || 1); } for (const k in att) { o.setAttribute(k, att[k]); } return o; };
G.vider = e => { while (e.firstChild) { e.removeChild(e.firstChild); } };

/* ---------- texte ----------
   x, y : plume et ligne de base ; t : taille ; o.e etirement en largeur ; o.e1 celui d'un signe seul (le zero du vrai ecran est plus large
   quand il est seul) ; o.a ancre (start, middle, end) ; o.c couleur ; o.fin trait maigre */
G.Texte = class {
	constructor(p, x, y, t, o) {
		o = o || {};
		this.x = x; this.y = y; this.e = o.e || 1; this.e1 = o.e1 || this.e; this.w = 0;
		const a = { "font-size": t, fill: o.c || G.C.blanc };
		if (o.a) { a["text-anchor"] = o.a; }
		if (o.fin) { a["class"] = "tbm-fin"; }
		this.n = G.el("text", a, p);
		this.s = null; this.c = a.fill; this.v = true;
		this.poser(this.e);
		if (o.s !== undefined) { this.mettre(o.s); }
	}
	poser(e, x) { if (x !== undefined && x !== this.x) { this.x = x; this.w = 0; } if (e !== this.w) { this.w = e; this.n.setAttribute("transform", "translate(" + this.x + " " + this.y + ") scale(" + e + " 1)"); } }
	mettre(s) { if (s !== this.s) { this.s = s; this.n.textContent = s; this.poser(s.length === 1 ? this.e1 : this.e); } return this; }
	couleur(c) { if (c !== this.c) { this.c = c; this.n.setAttribute("fill", c); } return this; }
	voir(b) { if (b !== this.v) { this.v = b; this.n.setAttribute("visibility", b ? "inherit" : "hidden"); } return this; }
};
/* textes fixes d'un coup : [texte, x, y, taille, etirement, couleur] */
G.fixes = (p, L) => { for (let i = 0; i < L.length; i++) { new G.Texte(p, L[i][1], L[i][2], L[i][3], { s: L[i][0], e: L[i][4], c: L[i][5], a: L[i][6] }); } };

/* groupe qu'on montre, cache ou deplace ; n'ecrit que si quelque chose change */
G.Groupe = class {
	constructor(p) { this.n = G.el("g", {}, p); this.v = true; this.t = ""; }
	voir(b) { if (b !== this.v) { this.v = b; this.n.setAttribute("visibility", b ? "inherit" : "hidden"); } return this; }
	place(t) { if (t !== this.t) { this.t = t; this.n.setAttribute("transform", t); } return this; }
	en(x, y) { return this.place("translate(" + Math.round(x * 4) / 4 + " " + Math.round(y * 4) / 4 + ")"); }
	tour(a, x, y) { return this.place("rotate(" + Math.round(a * 10) / 10 + " " + x + " " + y + ")"); }
};

/* ---------- calcul ---------- */
G.borner = (v, a, b) => v < a ? a : v > b ? b : v;
/* table [[entree, sortie], ...] en lignes droites, bornee aux deux bouts */
G.table = (T, v) => {
	if (v <= T[0][0]) { return T[0][1]; }
	for (let i = 1; i < T.length; i++) { if (v <= T[i][0]) { return T[i - 1][1] + (T[i][1] - T[i - 1][1]) * (v - T[i - 1][0]) / (T[i][0] - T[i - 1][0]); } }
	return T[T.length - 1][1];
};
G.pas = (v, p) => Math.round(v / p) * p;
/* secondes passees d'affilee dans un etat */
G.Duree = class { constructor() { this.t = 0; } maj(vrai, dt) { this.t = vrai ? this.t + dt : 0; return this.t; } };
G.teinte = (c, f) => { let s = "#"; for (let i = 1; i < 7; i += 2) { const h = Math.round(parseInt(c.substr(i, 2), 16) * f).toString(16); s += h.length < 2 ? "0" + h : h; } return s; };

/* ---------- formes des jauges ---------- */
/* angle en degres, 0 en haut, sens des aiguilles */
G.polaire = (cx, cy, r, a) => { const t = a * Math.PI / 180; return (cx + r * Math.sin(t)).toFixed(2) + " " + (cy - r * Math.cos(t)).toFixed(2); };
G.arc = (cx, cy, r, a, b) => "M" + G.polaire(cx, cy, r, a) + "A" + r + " " + r + " 0 " + (b - a > 180 ? 1 : 0) + " 1 " + G.polaire(cx, cy, r, b);
/* bande de couleur ombree comme un cylindre (releve sur la capture : 0,53 0,68 0,85 0,965 puis pleine couleur) */
G.OMBRE = [0.53, 0.68, 0.85, 0.965];
G.OMBRE_FINE = [0.62, 0.86, 0.96];
G.barre = function (p, x, y, l, h, c, debout) {
	const o = (debout ? l : h) < 12 ? G.OMBRE_FINE : G.OMBRE;
	G.rect(p, x, y, l, h, c);
	for (let i = 0; i < o.length; i++) {
		const t = G.teinte(c, o[i]);
		if (debout) { G.rect(p, x + i, y, 1, h, t); G.rect(p, x + l - 1 - i, y, 1, h, t); } else { G.rect(p, x, y + i, l, 1, t); G.rect(p, x, y + h - 1 - i, l, 1, t); }
	}
};
/* index en forme de flechette, pointe en (0, 0) ; sens : "d" pointe a droite, "g" a gauche, "h" en haut, "b" en bas
   L longueur, E largeur, P longueur de la pointe */
G.index = function (p, sens, L, E, P, c, lettre) {
	const g = new G.Groupe(p), e = E / 2, t = sens === "d" ? "" : sens === "g" ? "rotate(180)" : sens === "h" ? "rotate(-90)" : "rotate(90)", f = G.el("g", t ? { transform: t } : {}, g.n);
	G.forme(f, "M0 0L" + -P + " " + -e + "H" + -L + "V" + e + "H" + -P + "Z", c, G.C.noir, 2.4, { "stroke-linejoin": "miter" });
	G.forme(f, "M0 0L" + -P + " " + -e + "H" + -L + "V" + e + "H" + -P + "Z", c);
	const o = [0.66, 0.78, 0.9];
	for (let i = 0; i < 3; i++) { G.rect(f, -L, -e + i, L - P, 1, G.teinte(c, o[i])); G.rect(f, -L, e - 1 - i, L - P, 1, G.teinte(c, o[i])); }
	if (lettre) { new G.Texte(g.n, 0, sens === "b" ? -6 : 18.8, 15.7, { s: lettre, a: "middle", c: G.C.noir }); }
	return g;
};
/* nombre avec fond : 0 vert, 1 blanc, 2 ambre (noir sur jaune), 3 rouge (blanc sur rouge) ; boite x, y, l, h */
G.Valeur = class {
	constructor(p, b, x, y, t, o) { this.f = b ? G.rect(p, b[0], b[1], b[2], b[3], G.C.noir, { visibility: "hidden" }) : null; this.t = new G.Texte(p, x, y, t, o); this.e = -1; this.vif = (o && o.c) || G.C.vert; this.etat(0); }
	etat(e) {
		if (e === this.e) { return this; }
		this.e = e;
		if (this.f) { this.f.setAttribute("visibility", e > 1 ? "inherit" : "hidden"); this.f.setAttribute("fill", e === 3 ? G.C.rouge : G.C.jaune); }
		this.t.couleur(e === 1 ? G.C.blanc : e === 2 ? (this.f ? G.C.noir : G.C.jaune) : e === 3 ? (this.f ? G.C.blanc : G.C.rouge) : this.vif);
		return this;
	}
	maj(s, e) { this.t.mettre(s); return this.etat(e); }
	voir(b) { this.t.voir(b); if (this.f) { this.f.style.display = b ? "" : "none"; } return this; }
};

/* feuille de style commune : polices posees a cote du fichier (G.ADRESSE est fixee par l'enveloppe) */
G.style = function (adresse) {
	if (document.getElementById("tbm960-style")) { return; }
	const s = document.createElement("style");
	s.id = "tbm960-style";
	s.textContent = "@font-face{font-family:'TBM960 Ecran';src:url('" + adresse + "Fonts/TBM960Ecran.ttf') format('truetype')}"
		+ "@font-face{font-family:'TBM960 Ecran Fin';src:url('" + adresse + "Fonts/TBM960EcranFin.ttf') format('truetype')}"
		+ ".tbm{position:absolute;overflow:hidden;background:#000;font-family:'TBM960 Ecran'}.tbm svg{overflow:hidden}.tbm text{font-family:'TBM960 Ecran';white-space:pre}.tbm text.tbm-fin{font-family:'TBM960 Ecran Fin'}.tbm960-pa-repos .fma-master-ap.fma-master-alert{visibility:hidden!important}";
	document.head.appendChild(s);
};

/* ================ 05_lecture ================ */
/* 05_lecture.js : lit le simulateur et les variables de l'avion, remplit l'objet m que toutes nos pages dessinent.
   Contrats : systemes/CONTRAT.md (moteur, FADEC, usure), comportements/A_LIRE.md (air, degivrage, oxygene, commandes).
   Une variable absente se lit 0. G.NUM (numeros des barres et des circuits) est ecrit par outils/assemble.py depuis systems.cfg. */
G.PRE = "L:1:TBM960_";
G.defauts = {};
G.lire = function (nom, unite) {
	try { const v = Number(SimVar.GetSimVarValue(nom, unite)); return isFinite(v) ? v : 0; }
	catch (e) { if (!G.defauts[nom]) { G.defauts[nom] = 1; console.error("TBM960, lecture de " + nom + " : " + e); } return 0; }
};
G.ecrire = function (nom, unite, v) {
	try { const p = SimVar.SetSimVarValue(nom, unite, v); if (p && p.catch) { p.catch(function () { }); } }
	catch (e) { if (!G.defauts[nom]) { G.defauts[nom] = 1; console.error("TBM960, ecriture de " + nom + " : " + e); } }
};
G.L = n => G.lire(G.PRE + n, "number");
G.ecrireL = (n, v) => G.ecrire(G.PRE + n, "number", v);
G.num = (genre, nom) => { const t = G.NUM && G.NUM[genre], n = t && t[nom]; if (!n && !G.defauts[nom]) { G.defauts[nom] = 1; console.error("TBM960, numero inconnu : " + genre + " " + nom); } return n || 0; };

/* suivi d'un seuil avec retour decale : vrai sous (ou sur) a, faux de l'autre cote de b */
G.Seuil = class { constructor(a, b) { this.a = a; this.b = b; this.v = false; } maj(x) { const bas = this.a < this.b; if (this.v ? (bas ? x > this.b : x < this.b) : (bas ? x < this.a : x > this.a)) { this.v = !this.v; } return this.v; } };

/* ENGINE AIRFRAME 1 : huile, couple, helice ; ENGINE AIRFRAME 2 : Ng, debit, ITT ; FUEL GAGE 1 et 2 : jauge gauche, jauge droite */
G.MESURES = ["cMesures1", "cMesures2", "cJauge1", "cJauge2"];
G.Lecture = class {
	/* role : "MFD" ou "PFD" (tout), "GTC" (pages tactiles seulement) */
	constructor(role) {
		const m = this.m = { cas: [], casDepuis: 0, lfe: null, lfeNom: "", lfeDest: null, repere: null, vBus: [0, 0, 0, 0, 0], portes: [0, 0, 0, 0, 0], usure: {}, comRx1: 0, comRx2: 0, comTx1: 0, comTx2: 0 };
		this.v = {}; this.T = [{ p: 0, L: [], i: 0, r: 0 }, { p: 0.2, L: [], i: 0, r: 0 }, { p: 1, L: [], i: 0, r: 0 }]; this.fms = null; this.gpsVu = 0;
		const tout = role !== "GTC", a = (g, c, n, u, f) => { this.T[g].L.push([c, n, u || "number", f || 1]); this.v[c] = 0; }, L = (g, c, n) => a(g, c, G.PRE + n), e = (genre, nom) => ":" + G.num(genre, nom);
		/* moteur : valeurs du FADEC de l'avion ; celles du jeu ne servent que si nos systemes ne tournent pas (SYS_T1 = 0) */
		L(1, "sys", "SYS_T1"); L(1, "etat", "FADEC_ETAT"); L(0, "ng", "NG_PCT"); L(0, "itt", "ITT_C"); L(1, "ventilT", "VENTIL_T"); L(1, "demAttente", "DEM_ATTENTE"); L(1, "ventilManuelle", "VENTIL_MANUELLE"); L(1, "modeMoteur", "ENGINE_MODE");
		a(1, "manette", "GENERAL ENG THROTTLE LEVER POSITION:1", "percent"); a(1, "feu", "GENERAL ENG COMBUSTION:1", "bool"); a(1, "allumage", "TURB ENG IS IGNITING:1", "bool"); a(1, "starter", "GENERAL ENG STARTER:1", "bool"); a(1, "jNg", "TURB ENG N1:1", "percent");
		L(1, "selecteur", "SELECTEUR"); a(1, "pompe", "FUELSYSTEM PUMP ACTIVE:1", "bool"); a(1, "fuelPsi", "GENERAL ENG FUEL PRESSURE:1", "psi"); L(1, "lfeV", "LFE"); L(1, "lfeSource", "LFE_SOURCE"); L(1, "lfeSaisie", "LFE_SAISIE"); L(1, "cabAlt", "CAB_ALT"); L(1, "cabTaux", "CAB_VZ"); L(1, "cabDiff", "CAB_DP");
		if (!tout) {
			[["hCell", "U_H_CELL"], ["hMot", "U_H_MOT"], ["departs", "U_DEPARTS"], ["atter", "U_ATTER"], ["durs", "U_DURS"], ["huile", "U_HUILE"], ["xItt", "DEP_ITT_S"], ["xNg", "DEP_NG_S"], ["xTrq", "DEP_TRQ_S"], ["xNp", "DEP_NP_S"], ["pneuN", "U_PNEU_N"], ["pneuG", "U_PNEU_G"], ["pneuD", "U_PNEU_D"], ["freinG", "U_FREIN_G"], ["freinD", "U_FREIN_D"], ["batt", "U_BATT"], ["demar", "U_DEMAR"], ["bougies", "U_BOUGIES"], ["filtre", "U_FILTRE"], ["chaud", "U_CHAUD"], ["compr", "U_COMPR"], ["helice", "U_HELICE"]].forEach(q => L(2, "u_" + q[0], q[1]));
		} else {
			L(0, "trq", "TRQ_PCT"); L(0, "np", "NP_TR"); a(0, "jTrq", "ENG TORQUE:1", "foot pounds", 1 / 24.42); a(0, "jNp", "PROP RPM:1", "rpm"); L(1, "oilP", "HUILE_PSI"); L(1, "oilC", "HUILE_C"); a(1, "jOilP", "GENERAL ENG OIL PRESSURE:1", "psi"); a(1, "jOilC", "GENERAL ENG OIL TEMPERATURE:1", "celsius"); L(1, "demT", "DEM_T"); L(1, "trqMax", "TRQ_DISPO"); a(1, "gph", "L:1:TBM960_DEBIT_GPH", "number");
			a(1, "com1", "COM ACTIVE FREQUENCY:1", "MHz"); a(1, "com1s", "COM STANDBY FREQUENCY:1", "MHz"); a(1, "com2", "COM ACTIVE FREQUENCY:2", "MHz"); a(1, "com2s", "COM STANDBY FREQUENCY:2", "MHz"); a(1, "emet2", "COM TRANSMIT:2", "bool");
			/* QUANTITY ne compte deja pas l'inutilisable (documentation du jeu : TOTAL QUANTITY est celle qui le compte) */
			a(1, "carbG", "FUELSYSTEM TANK QUANTITY:1", "gallons"); a(1, "carbD", "FUELSYSTEM TANK QUANTITY:2", "gallons"); L(1, "auxBp", "AUX_BP"); L(1, "selMan", "FUEL_MAN"); a(2, "masse", "TOTAL WEIGHT", "pounds", 0.45359237); a(2, "utilise", "GENERAL ENG FUEL USED SINCE START:1", "pounds", 1 / 6.7);
			/* electricite */
			L(1, "genSel", "GENERATRICE"); L(1, "source", "SOURCE"); L(1, "barre", "BARRE"); L(1, "essTie", "ESS_TIE"); a(1, "g1i", "ELECTRICAL GENERATOR SWITCH:1", "bool"); a(1, "g1a", "ELECTRICAL GENERATOR ACTIVE:1", "bool"); a(1, "g1A", "ELECTRICAL GENERATOR AMPS:1", "amperes"); a(1, "g2i", "ELECTRICAL GENERATOR SWITCH:2", "bool"); a(1, "g2a", "ELECTRICAL GENERATOR ACTIVE:2", "bool"); a(1, "g2A", "ELECTRICAL GENERATOR AMPS:2", "amperes");
			a(1, "batOn", "ELECTRICAL MASTER BATTERY:1", "bool"); a(1, "batV", "ELECTRICAL BATTERY VOLTAGE:1", "volts"); a(1, "batA", "ELECTRICAL BATTERY LOAD:1", "amperes"); a(1, "gpuOn", "EXTERNAL POWER ON:1", "bool"); a(1, "gpuPrise", "EXTERNAL POWER AVAILABLE:1", "bool"); L(1, "gpuCable", "GPU_CABLE");
			["BusPrincipal", "ESS_BUS_1", "ESS_BUS_2", "BATT_BUS", "BUS_1", "BUS_2", "BUS_3", "BUS_4", "BUS_5"].forEach(n => a(1, "V_" + n, "ELECTRICAL BUS VOLTAGE" + e("bus", n), "volts"));
			/* cellule */
			for (let i = 0; i < 5; i++) { a(1, "porte" + i, "INTERACTIVE POINT OPEN EX1:" + i, "percent over 100"); }
			a(1, "volets", "TRAILING EDGE FLAPS LEFT ANGLE", "degrees"); a(1, "trimP", "ELEVATOR TRIM PCT EX2", "percent"); a(1, "trimD", "RUDDER TRIM PCT", "percent"); a(1, "trimG", "AILERON TRIM PCT", "percent"); a(1, "sol", "SIM ON GROUND", "bool"); a(1, "parc", "BRAKE PARKING POSITION", "bool"); a(1, "trainL", "GEAR HANDLE POSITION", "percent over 100");
			a(1, "train0", "GEAR CENTER POSITION", "percent over 100"); a(1, "train1", "GEAR LEFT POSITION", "percent over 100"); a(1, "train2", "GEAR RIGHT POSITION", "percent over 100"); a(1, "ap", "AUTOPILOT MASTER", "bool"); a(1, "yd", "AUTOPILOT YAW DAMPER", "bool"); a(1, "alt", "PRESSURE ALTITUDE", "feet"); a(1, "ias", "AIRSPEED INDICATED", "knots");
			/* air, degivrage, oxygene : variables de la zone comportements, copiees sous le nom que lisent les pages */
			[["cpcs", "CPCS"], ["bleed", "BLEED"], ["bleedAir", "BLEED_AIR"], ["dump", "DUMP"], ["ramAir", "RAM_AIR"], ["fan", "FAN"], ["cabineCtrl", "CABINE_CTRL"], ["desembuage", "DESEMBUAGE"], ["cabTemp", "CAB_TEMP"], ["tempVoulue", "TEMP_VOULUE"], ["degivMan", "DEGIV_MAN"], ["sep", "SEPARATEUR"], ["sepPos", "SEPARATEUR_POS"], ["boudins", "BOUDINS"], ["boudinsT", "BOUDINS_T"], ["helDegiv", "HELICE_DEGIV"], ["helDegivT", "HELICE_DEGIV_T"], ["pareBrise", "PAREBRISE"], ["pareBriseT", "PAREBRISE_T"], ["oxy", "OXY_PSI"], ["oxygene", "OXYGENE"], ["oxyPass", "OXY_PASSAGERS"], ["masques", "MASQUES_SORTIS"],
				["casPressu", "CAS_PRESSU_OFF"], ["casCabAlt", "CAS_CAB_ALT"], ["casCabDp", "CAS_CAB_DP"], ["casSecours", "CAS_PRESSU_BACKUP"], ["casEcs", "CAS_ECS"], ["casOxy", "CAS_USE_OXY"], ["casGivre", "CAS_GIVRE"], ["casGivrePanne", "CAS_GIVRE_PANNE"], ["casSep", "CAS_SEPARATEUR"], ["casBoudins", "CAS_BOUDINS"], ["casHelice", "CAS_HELICE_DEGIV"], ["casHeliceSol", "CAS_HELICE_SOL"], ["casPitotFroid", "CAS_PITOT_FROID"], ["casPitotChaud", "CAS_PITOT_CHAUD"], ["casPalette", "CAS_PALETTE_FROIDE"], ["casPaletteChaude", "CAS_PALETTE_CHAUDE"], ["casVide", "CAS_VIDE"], ["casHomesafe", "CAS_HOMESAFE"],
				["casItt", "CAS_ITT"], ["casNg", "CAS_NG"], ["casProp", "CAS_PROP"], ["casHuileP", "CAS_HUILE_P"], ["casHuileT", "CAS_HUILE_T"], ["casExceed", "CAS_EXCEED"], ["casEngprot", "CAS_ENGPROT"], ["casAbort", "CAS_ABORT"], ["casDrapeau", "CAS_FEATHER_MISM"], ["casDrapeauOk", "CAS_FEATHER_SEC"], ["casNp2000", "CAS_NP2000"], ["casFadec", "CAS_FADEC"], ["casChip", "CAS_CHIP"], ["casFiltre", "CAS_FILTRE"], ["casTrain", "ALARME_TRAIN"], ["casO2", "CAS_O2_CYL"]].forEach(q => L(1, q[0], q[1]));
			[["cPitotG", "Circuit_PITOT_L"], ["cPitotD", "Circuit_PITOT_R_STALL"], ["cMesures1", "Circuit_ENGINE_AIRFRAME_1"], ["cMesures2", "Circuit_ENGINE_AIRFRAME_2"], ["cJauge1", "Circuit_FUEL_GAGE_1"], ["cJauge2", "Circuit_FUEL_GAGE_2"], ["cRadar", "Circuit_WXR"], ["cTrafic", "Circuit_TAS"], ["cXpdr1", "Circuit_XPDR_1"], ["cXpdr2", "Circuit_XPDR_2"], ["cVoletsSig", "Circuit_FLAPS_SIG"], ["cAoa", "Circuit_AOA"], ["cAhrs1", "Circuit_AHRS_1"], ["cAhrs2", "Circuit_AHRS_2"], ["cAdc1", "Circuit_ADC_1"], ["cAdc2", "Circuit_ADC_2"], ["cApCtrl", "Circuit_AP_CTRL"], ["cApServos", "Circuit_AP_SERVOS"], ["cAudio", "Circuit_AUDIO"]].forEach(q => a(1, q[0], "CIRCUIT ON" + e("circuit", q[1]), "bool"));
			a(1, "pitotSel", "PITOT HEAT SWITCH:1", "bool");
		}
		this.tout = tout; this.dt = 0; this.durMes = G.MESURES.map(() => new G.Duree()); this.vuMes = [false, false, false, false]; this.p3 = new G.Seuil(80, 83); this.psi = new G.Seuil(10, 12); this.lireTout();
	}
	un(d) { this.v[d[0]] = G.lire(d[1], d[2]) * d[3]; }
	lireTout() { this.T.forEach(t => t.L.forEach(d => this.un(d))); this.calcule(); }
	/* groupes lents lus par tranches egales a chaque image */
	maj(dt) {
		this.dt = dt; this.T.forEach(t => {
			const n = t.L.length; if (!n) { return; } if (!t.p) { t.L.forEach(d => this.un(d)); return; }
			t.r += n * dt / t.p; let k = Math.min(n, Math.floor(t.r)); t.r -= Math.floor(t.r); while (k-- > 0) { this.un(t.L[t.i]); t.i = (t.i + 1) % n; }
		}); this.calcule(); return this.m;
	}
	calcule() {
		const v = this.v, m = this.m, sys = v.sys > 0; let k;
		for (k in v) { if (k[1] !== "_") { m[k] = v[k]; } else if (k[0] === "u") { m.usure[k.slice(2)] = v[k]; } }
		m.ng = sys ? v.ng : v.jNg; m.itt = v.itt; m.etat = sys ? v.etat : v.feu ? 4 : v.starter ? 3 : 2;
		m.reservoir = v.selecteur > 1.5 ? 0 : v.selecteur > 0.5 ? 2 : 1; m.manetteRalenti = Math.abs(v.manette) < 2 ? 1 : 0; m.casFuelP = this.psi.maj(v.fuelPsi) ? 3 : 0;
		/* terrain d'arrivee : valeur retenue par la pressurisation, nom donne par le plan de vol */
		const f = this.fms; m.lfeDest = f ? f.alt : null; m.lfeSource = Math.round(v.lfeSource); m.lfe = Math.round(v.lfeV); m.lfeNom = m.lfeSource === 1 && f ? f.nom : "";
		if (!this.tout) { return; }
		m.trq = Math.max(0, sys ? v.trq : v.jTrq); m.np = sys ? v.np : v.jNp; m.oilP = sys ? v.oilP : v.jOilP; m.oilC = sys ? v.oilC : v.jOilC; m.trqMax = v.trqMax > 5 ? v.trqMax : 100; m.comActif = v.emet2 ? 2 : 1;
		m.pompeMode = v.auxBp > 1.5 ? "AUTO" : v.auxBp > 0.5 ? "ON" : "OFF"; m.selMode = m.reservoir === 0 ? "" : v.selMan ? "MAN" : "AUTO"; m.gwKg = v.masse; m.fuelUsed = v.utilise;
		/* mesures perdues, un bit par disjoncteur (p799, p800). On n'y croit que si ce circuit a deja ete vu en marche, ou si un voisin de la meme barre repond : un mauvais numero de circuit ne doit pas barrer la bande */
		const sain = v.cAdc1 > 0 || G.MESURES.some(n => v[n] > 0); m.sansMesure = 0;
		for (k = 0; k < 4; k++) { const on = v[G.MESURES[k]] > 0; if (on) { this.vuMes[k] = true; } if (this.durMes[k].maj(!on && (sain || this.vuMes[k]), this.dt) > 1.2) { m.sansMesure |= 1 << k; } }
		/* boite audio : on ne la dit en panne que si elle a deja marche */
		if (v.cAudio > 0) { this.vuAudio = true; } m.sansAudio = this.vuAudio && !(v.cAudio > 0) ? 1 : 0;
		/* electricite : l'etat \u00ab active \u00bb du jeu reste a 1 interrupteur coupe, il se lit donc avec l'interrupteur */
		m.genPri = v.g1i && v.g1a && v.jNg > 40 ? 1 : 0; m.genSec = v.g2i && v.g2a && v.jNg > 40 ? 1 : 0; m.genA = m.genPri ? Math.max(0, v.g1A) : m.genSec ? Math.max(0, v.g2A) : 0; m.genSel = Math.round(v.genSel);
		m.vMain = v.V_BusPrincipal; m.vEss1 = v.V_ESS_BUS_1; m.vEss2 = v.V_ESS_BUS_2; m.vBattBus = v.V_BATT_BUS; for (k = 0; k < 5; k++) { m.vBus[k] = v["V_BUS_" + (k + 1)]; m.portes[k] = v["porte" + k]; }
		/* tension aux bornes : batterie reliee, c'est celle de la barre, 28 V quand la generatrice debite (p231, p315). La valeur du jeu est celle de la batterie seule, 24,9 V [lu dans le jeu] */
		m.vBatt = m.battV = v.batOn && m.vMain > 1 ? m.vMain : v.batV > 1 ? v.batV : 0; m.essV = m.vEss1; m.battA = v.batA; m.coupure = v.barre > 0.5 ? 0 : 1; m.gpuPrise = v.gpuPrise && v.gpuCable < 1 ? 1 : v.gpuCable > 0 ? 1 : 0;
		/* prelevement d'air : P3 quand l'etage intermediaire ne suffit pas, donc a bas regime (principe p828 ; seuil de Ng [E]) */
		m.p3 = m.etat === 4 && v.bleedAir && this.p3.maj(m.ng) ? 1 : 0; m.p25 = 0;
		m.pitotG = v.cPitotG; m.pitotD = v.cPitotD; m.palette = v.cPitotD; m.trainFaux = Math.max(Math.abs(v.train0 - v.trainL), Math.abs(v.train1 - v.trainL), Math.abs(v.train2 - v.trainL)) > 0.01 ? 1 : 0;
	}
	/* l'ecran central tient la destination du plan de vol a jour pour la pressurisation ; la saisie a la main garde la priorite */
	ecritLfe() {
		const f = this.fms, s = Math.round(this.v.lfeSource); if (s === 2) { return; }
		if (f && (s !== 1 || Math.abs(this.v.lfeSaisie - f.alt) > 0.5)) { G.ecrireL("LFE_SAISIE", f.alt); G.ecrireL("LFE_SOURCE", 1); this.v.lfeSaisie = f.alt; this.v.lfeSource = 1; }
		if (!f && s === 1) { G.ecrireL("LFE_SOURCE", 0); this.v.lfeSource = 0; }
	}
};

/* ================ 06_numeros ================ */
/* 06_numeros.js : ecrit par outils/numeros.py depuis config/systems_extrait.cfg, ne pas modifier a la main */
G.NUM = {"bus":{"BusPrincipal":1,"BATT_BUS":2,"ESS_BUS_1":3,"ESS_BUS_2":4,"BusDeleste":5,"BUS_1":6,"BUS_2":7,"BUS_3":8,"BUS_4":9,"BUS_5":10,"Bus_GPS_NAV_1":11,"Bus_GPS_NAV_2":12,"Bus_NAV_RECOG_LIGHT":13,"Bus_CABIN":14,"Bus_PANEL_LIGHT":15,"Bus_ACCESS":16},"circuit":{"CircuitPanneau":1,"CircuitDemarreur":2,"CircuitAvionique":3,"Circuit_AP_SERVOS":4,"CircuitVolets":5,"Circuit_AIL_TRIM":6,"Circuit_RUD_TRIM":7,"CircuitTrain":8,"Circuit_MASTER":9,"Circuit_PFD_1":10,"Circuit_PFD_2":11,"Circuit_COM_1":12,"Circuit_COM_2":13,"Circuit_GPS_NAV_1":14,"Circuit_GPS_NAV_2":15,"Circuit_GPS_1":16,"Circuit_GPS_2":17,"Circuit_ADC_1":18,"Circuit_AHRS_1":19,"Circuit_ADC_2":20,"Circuit_AHRS_2":21,"Circuit_ENGINE_AIRFRAME_1":22,"Circuit_ENGINE_AIRFRAME_2":23,"Circuit_FUEL_GAGE_1":24,"Circuit_FUEL_GAGE_2":25,"Circuit_FADEC_CH_A":26,"Circuit_PASS_MASKS":27,"Circuit_STBY_INSTR":28,"Circuit_AUDIO":29,"Circuit_TOUCH_CTRL_1":30,"Circuit_XPDR_1":31,"Circuit_LDG_SIG":32,"Circuit_CPCS_PWR1":33,"Circuit_CAB_BLEED":34,"Circuit_AP_CTRL":35,"Circuit_XPDR_2":36,"Circuit_VDL":37,"Circuit_IGNITION":38,"Circuit_AIRFRAME_DE_ICE":39,"Circuit_INERT_DE_ICE":40,"Circuit_R_WS_DE_ICE":41,"Circuit_PITOT_L":42,"Circuit_PITOT_R_STALL":43,"Circuit_TOUCH_CTRL_2":44,"CircuitEclats":45,"Circuit_SHAKER":46,"Circuit_HOME_SAFE":47,"Circuit_ICE_DETEC":48,"Circuit_PROP_DE_ICE":49,"CircuitGivre":50,"Circuit_FLAPS_SIG":51,"Circuit_AIR_COND":52,"Circuit_CPCS_PWR2":53,"Circuit_A_C_COMP":54,"CircuitNavigation":55,"CircuitCabine":56,"CircuitReconnaissance":57,"Circuit_CABIN_DOORS":58,"Circuit_FADEC_CH_B":59,"Circuit_MFD":60,"Circuit_CABIN":61,"Circuit_ACCESS":62,"Circuit_PLAFONNIER_G":63,"Circuit_PLAFONNIER_D":64,"Circuit_PANEL_LIGHT":65,"Circuit_CB_LIGHT":66,"Circuit_PEDESTAL":67,"Circuit_TAS":68,"Circuit_WXR":69,"Circuit_DATA_LINK":70,"Circuit_LDG_CONT":71,"Circuit_SATCOM":72,"Circuit_SATCOM_HEATER":73,"Circuit_OXYGEN_PRESS":74,"Circuit_L_WS_DE_ICE":75,"Circuit_AOA":76,"Circuit_RADIO_ALTI":77,"Circuit_DME":78,"Circuit_FUEL_SEL":79,"CircuitPompeCarburant":80,"Circuit_EMER_LIGHT":81,"Circuit_GND_CLR":82,"CircuitCoffre":83,"Circuit_EPS":84,"CircuitPhareTrain":85,"CircuitAtterrissage":86,"CircuitAtterrissageDroit":87,"Circuit_PULSE_SYST":88,"Circuit_GND_FAN":89,"Circuit_CKPT_FAN":90,"Circuit_CAB_FAN":91,"Circuit_COND_FAN":92,"Circuit_CABINET":93,"Circuit_115_VAC_INVERTER":94,"Circuit_USB":95,"Circuit_SEATS_HEATERS":96,"Circuit_DATA_HUB":97,"Circuit_DIM_WINDOWS":98,"Circuit_115_VAC_PLUG":99,"Circuit_HEATERS_CMD":100},"line":{"Ligne_AP_SERVOS":1,"Ligne_FLAPS":2,"Ligne_AIL_TRIM":3,"Ligne_RUD_TRIM":4,"Ligne_LDG_GEAR":5,"Ligne_MASTER":6,"Ligne_PFD_1":7,"Ligne_COM_1":8,"Ligne_GPS_NAV_1":9,"Fil_GPS_NAV_1":10,"Fil_GPS_1":11,"Ligne_ADC_1":12,"Ligne_ENGINE_AIRFRAME_1":13,"Ligne_ENGINE_AIRFRAME_2":14,"Ligne_FUEL_GAGE_1":15,"Ligne_FUEL_GAGE_2":16,"Ligne_FADEC_CH_A":17,"Ligne_PASS_MASKS":18,"Ligne_STBY_INSTR":19,"Ligne_AUDIO":20,"Ligne_TOUCH_CTRL_1":21,"Ligne_XPDR_1":22,"Ligne_AHRS_1":23,"Ligne_LDG_SIG":24,"Ligne_CPCS_PWR1":25,"Ligne_CAB_BLEED":26,"Ligne_AP_CTRL":27,"Ligne_PFD_2":28,"Ligne_COM_2":29,"Ligne_GPS_NAV_2":30,"Fil_GPS_NAV_2":31,"Fil_GPS_2":32,"Ligne_ADC_2":33,"Ligne_XPDR_2":34,"Ligne_VDL":35,"Ligne_IGNITION":36,"Ligne_AIRFRAME_DE_ICE":37,"Ligne_INERT_DE_ICE":38,"Ligne_R_WS_DE_ICE":39,"Ligne_PITOT_L":40,"Ligne_TOUCH_CTRL_2":41,"Ligne_AHRS_2":42,"Ligne_STROBE_LIGHT":43,"Ligne_SHAKER":44,"Ligne_HOME_SAFE":45,"Ligne_ICE_DETEC":46,"Ligne_PROP_DE_ICE":47,"Ligne_ICE_LIGHT":48,"Ligne_FLAPS_SIG":49,"Ligne_AIR_COND":50,"Ligne_CPCS_PWR2":51,"Ligne_A_C_COMP":52,"Ligne_NAV_RECOG_LIGHT":53,"Fil_Navigation":54,"Fil_Reconnaissance":55,"Ligne_CABIN_DOORS":56,"Ligne_FADEC_CH_B":57,"Ligne_MFD":58,"Ligne_CABIN":59,"Fil_Cabine":60,"Fil_CABIN":61,"Fil_PLAFONNIER_G":62,"Fil_PLAFONNIER_D":63,"Ligne_PANEL_LIGHT":64,"Fil_PANEL_LIGHT":65,"Fil_PEDESTAL":66,"Fil_CB_LIGHT":67,"Ligne_TAS":68,"Ligne_WXR":69,"Ligne_DATA_LINK":70,"Ligne_LDG_CONT":71,"Ligne_SATCOM":72,"Ligne_SATCOM_HEATER":73,"Ligne_OXYGEN_PRESS":74,"Ligne_L_WS_DE_ICE":75,"Ligne_PITOT_R_STALL":76,"Ligne_AOA":77,"Ligne_RADIO_ALTI":78,"Ligne_DME":79,"Ligne_FUEL_SEL":80,"Ligne_AUX_BP":81,"Ligne_EMER_LIGHT":82,"Ligne_GND_CLR":83,"Ligne_ACCESS":84,"Fil_Coffre":85,"Fil_ACCESS":86,"Ligne_EPS":87,"Ligne_TAXI_LIGHT":88,"Ligne_LH_LDG_LIGHT":89,"Ligne_RH_LDG_LIGHT":90,"Ligne_PULSE_SYST":91,"Ligne_ESS_BUS_1":92,"Ligne_ESS_BUS_2":93,"Ligne_GND_FAN":94,"Ligne_CKPT_FAN":95,"Ligne_CAB_FAN":96,"Ligne_COND_FAN":97,"Ligne_CABINET":98,"Ligne_115_VAC_INVERTER":99,"Ligne_USB":100,"Ligne_SEATS_HEATERS":101,"Ligne_DATA_HUB":102,"Ligne_DIM_WINDOWS":103,"Ligne_115_VAC_PLUG":104,"Ligne_HEATERS_CMD":105,"LignePanneau":106,"LigneDemarreur":107,"LigneAvionique":108,"LigneBatterie":109,"LigneBatterieDirecte":110,"LigneBattBus":111,"LigneGeneratrice":112,"LigneGeneratriceSecours":113,"LigneGroupeParc":114,"Ligne_TIE":115,"Ligne_BUS_1":116,"Ligne_BUS_2":117,"Ligne_BUS_3":118,"Ligne_BUS_4":119,"Ligne_BUS_5":120}};

/* ================ 10_bande ================ */
/* 10_bande.js : la bande moteur, 280 x 800 au bord gauche de l'ecran central (420 x 1 200 dans les coordonnees de dessin).
   Cotes : capture du vrai ecran, au demi-pixel. Seuils : manuel, p68 a p80 (avion apres MOD70-0753-00C) ; priorite du cadran : p750 a p752.
   La bande ne lit rien elle-meme : maj(m) recoit des mesures toutes faites (05_lecture.js, ou la page d'essai). */

/* etat d'un parametre : 0 normal, 2 ambre, 3 rouge ; le rouge ne s'efface qu'au retour dans la plage normale (p73) */
G.Suivi = class {
	constructor() {
		this.d = {}; this.r = {}; this.e = { trq: 0, ng: 0, itt: 0, np: 1, oilP: 0, oilC: 0 };
		const L = ["trq", "ng", "i850", "i900", "np", "p60", "p100", "p135", "t104"];
		for (let i = 0; i < L.length; i++) { this.d[L[i]] = new G.Duree(); }
	}
	garde(cle, rouge, hors) { this.r[cle] = rouge || (hors && !!this.r[cle]); return this.r[cle] ? 3 : hors ? 2 : 0; }
	maj(m, dt) {
		const d = this.d, e = this.e, marche = m.etat === 4, C = G.APRES_753;
		/* couple, p73 : ambre des 103 %, rouge apres 20 s ou au-dela de 118 % */
		e.trq = this.garde("trq", m.trq > 118 || d.trq.maj(m.trq > 103, dt) >= 20, m.trq > 103);
		/* Ng, p74 : ambre des 104 %, rouge apres 20 s ou au-dela de 104,3 % */
		e.ng = this.garde("ng", m.ng > 104.3 || d.ng.maj(m.ng > 104, dt) >= 20, m.ng >= 104);
		/* ITT, p75 et p76 */
		const t850 = d.i850.maj(m.itt > 850, dt), t900 = d.i900.maj(m.itt > 900, dt);
		e.itt = this.garde("itt", t850 >= 20 || (marche ? m.itt > 900 : m.itt > 1000 || t900 >= 5), m.itt > 850);
		/* regime d'helice, p77 : chiffres blancs hors de 1 905 a 1 955 */
		const n = this.garde("np", m.np >= 2100 || d.np.maj(m.np > 2030, dt) >= 20, m.np > 2030);
		e.np = n || (m.np >= 1905 && m.np <= 1955 ? 0 : 1);
		/* huile, p78 a p80 (avant la modification : p69 a p71) */
		const p = m.oilP, t = m.oilC, haut = m.ng > 72;
		const t60 = d.p60.maj(marche && p < 60, dt), t100 = d.p100.maj(marche && p < 100 && haut, dt), t135 = d.p135.maj(p > 135, dt);
		e.oilP = this.garde("oilP", p > 175 || t135 >= 20 || (marche && (p < 40 || t60 >= 20 || t100 >= 20)), p > 135 || (marche && (C ? p < 100 : p < 60 || t100 > 5)));
		e.oilC = this.garde("oilC", t > 110 || t < -40 || d.t104.maj(t > 104, dt) >= 600, t > 104 || (t < 15 && (C || haut)));
		if (!marche && m.etat < 3 && e.oilP === 0 && p < 1) { e.oilP = 1; }        /* moteur arrete : 0 psi en blanc (capture, p752) */
		return e;
	}
};
/* true : jauges des pages 73 a 80 ; false : celles des pages 69 a 72, comme l'avion de la capture */
G.APRES_753 = true;

/* compensateurs : position a l'ecran selon la course du jeu, en % (+ = cabrer, droite). La plage verte du vrai ecran est posee
   sur la plage de decollage de notre modele de vol : -5 a 45 % en tangage, 15 a 45 % en lacet [E, a caler avec le modele de vol] */
G.TRIMS = {
	prof: [[-100, 1000], [-5, 1021.7], [45, 1042], [100, 1100]],
	dir: [[-100, 318.5], [0, 352.3], [15, 375], [45, 385.3], [100, 400.5]],
	gau: [[-100, 300], [0, 352.3], [100, 400.5]]
};

/* liste plus longue que la place : six alarmes rouges au plus restent en haut, le reste defile ; un message neuf est amene dans la fenetre (meme regle que la liste de la base) */
G.fixesCas = L => { let f = 0; while (f < L.length && f < 6 && L[f].n === 3) { f++; } return f; };
G.Defile = class {
	constructor() { this.vus = new Set(); }
	maj(L, pos, place) {
		const n = L.length, max = Math.max(0, n - place), f = G.fixesCas(L), v = new Set(); let neuf = -1;
		for (let i = 0; i < n; i++) { const c = L[i], k = c.t + c.n; if (c.a || c.n < 2) { continue; } v.add(k); if (neuf < 0 && i >= f && !this.vus.has(k)) { neuf = i - f; } }
		this.vus = v; pos = G.borner(pos, 0, max); return neuf >= 0 && (neuf < pos || neuf >= pos + place - f) ? Math.min(neuf, max) : pos;
	}
};

G.Bande = class {
	constructor(parent, o) {
		o = o || {};
		const k = this.k = o.k || G.K;
		this.h = G.div(parent, "tbm", { left: "0px", top: "0px", width: 420 * k + "px", height: 1200 * k + "px" });
		/* o.e : la bande de secours est plus basse (747 au lieu de 800) ; ses lignes de messages gardent leur hauteur, il y en a une de moins (photo) */
		this.s = new G.Suivi(); this.sig = {}; this.E = o.e || 1; this.casMax = Math.floor(380 / (25.65 * this.E));
		this.fond(k); this.radios(k); this.onglets(k); this.cadran(k); this.huile(k); this.cabine(k); this.carburant(k); this.oxygene(k); this.cas(k); this.electricite(k); this.compensateurs(k);
	}
	/* n'agit que si la valeur suivie a change */
	neuf(cle, v) { if (this.sig[cle] === v) { return false; } this.sig[cle] = v; return true; }

	fond(k) {
		const p = G.cadre(this.h, 0, 0, 420, 1200, k), c = G.C.cadre;
		const V = [[0, 0, 2, 1200], [207, 2, 4, 79], [299, 81, 4, 330], [209, 408, 4, 326], [222, 730, 4, 470], [416, 0, 2, 1200]];
		const H = [[0, 0, 418, 2], [0, 81, 418, 4], [0, 408, 418, 3], [0, 730, 418, 4], [0, 774, 226, 4], [222, 944, 196, 4], [0, 1198, 418, 2]];
		V.concat(H).forEach(r => G.rect(p, r[0], r[1], r[2], r[3], c));
	}

	/* ---------- radios : la frequence active est verte sur la radio choisie pour emettre ---------- */
	radios(k) {
		const p = G.cadre(this.h, 2, 2, 414, 79, k);
		G.fixes(p, [["COM1", 7.6, 32.6, 23.8, 0.914], ["STBY", 6.2, 63.6, 23.7, 1.023], ["COM2", 216.4, 32.6, 23.8, 0.959], ["STBY", 215, 63.6, 23.7, 1.01]]);
		this.com = [0, 1].map(i => ({
			a: new G.Texte(p, i ? 280.6 : 71.7, 32.7, 29.7, { e: 0.947 }), s: new G.Texte(p, i ? 280.4 : 71.5, 63.6, 23.7, { e: 0.979 }),
			r: new G.Texte(p, i ? 388 : 179, 32.7, 17.4, { e: 1 })
		}));
	}
	majRadios(m) {
		for (let i = 0; i < 2; i++) {
			const c = this.com[i], n = i + 1, f = v => v > 100 ? v.toFixed(3) : "\u2013\u2013\u2013.\u2013\u2013\u2013";
			c.a.mettre(f(m["com" + n])).couleur(m.comActif === n ? G.C.vert : G.C.blanc);
			c.s.mettre(f(m["com" + n + "s"]));
			c.r.mettre(m["comTx" + n] ? "TX" : m["comRx" + n] ? "RX" : "").couleur(m.comActif === n ? G.C.vert : G.C.blanc);
		}
	}

	/* ---------- onglets TRQ, NG, ITT et regime d'helice ---------- */
	onglets(k) {
		const p = G.cadre(this.h, 2, 85, 414, 84, k), c = G.C.cadre;
		this.ong = [
			{ x: 2, l: 98, c: 51, t: ["TRQ", 5.5, 23.7, 1.016], u: ["%", 66, 1], v: 49.5, d: 0 },
			{ x: 104, l: 96, c: 152, t: ["NG", 120.2, 23.7, 1.009], u: ["%", 165, 1], v: 150, d: 1 },
			{ x: 204, l: 95, c: 248.7, t: ["ITT", 218.3, 23.7, 1.08], u: ["\u00b0C", 267, 0.9], v: 253, d: 0 }
		].map(z => {
			const f = new G.Groupe(p), o = new G.Groupe(p);
			G.fixes(f.n, [[z.t[0], z.t[1], 114.6, z.t[2], z.t[3]], [z.u[0], z.u[1], 115.2, z.d || z.u[0] === "%" ? 17.4 : 18.4, z.u[2]]]);
			const v = new G.Valeur(f.n, [z.v - 34, 118.5, 68, 28.5], z.v, 143.7, 29.7, { a: "middle", e: z.d ? 0.88 : 0.95, e1: 1.09 });
			/* onglet ouvert : grand titre ; ambre, rectangle jaune ; rouge, cartouche rouge pointu (p751, p752) */
			const j = G.rect(o.n, z.c - 37, 98.5, 74, 39.5, G.C.jaune), r = G.forme(o.n, "M" + (z.c - 40) + " 89.8h80v48.2l-40 14.3l-40 -14.3Z", G.C.rouge);
			const t = new G.Texte(o.n, z.c, 131.9, 36.8, { a: "middle", e: z.t[0] === "NG" ? 1.02 : z.t[0] === "ITT" ? 1.085 : 1.01, s: z.t[0] });
			return { f: f, o: o, v: v, j: j, r: r, t: t, d: z.d };
		});
		/* filets : montants entre onglets, dessous des onglets fermes */
		G.rect(p, 100, 85, 4, 76, c); G.rect(p, 200, 85, 4, 76, c); G.rect(p, 299, 85, 4, 76, c); G.rect(p, 299, 157, 119, 4, c);
		this.sous = [G.rect(p, 2, 157, 102, 4, c), G.rect(p, 100, 157, 104, 4, c), G.rect(p, 200, 157, 103, 4, c)];
		G.fixes(p, [["PROP", 309.1, 114.6, 23.7, 1.028], ["RPM", 374.9, 114.7, 18.0, 0.956]]);
		this.np = new G.Valeur(p, [320, 118.5, 80, 28.5], 359.7, 143.7, 29.7, { a: "middle", e: 0.95, e1: 1.09 });
	}
	majOnglets(m, e, prio) {
		const V = [m.trq, m.ng, m.itt], E = [e.trq, e.ng, e.itt];
		for (let i = 0; i < 3; i++) {
			const z = this.ong[i], ouvert = i === prio;
			z.f.voir(!ouvert); z.o.voir(ouvert);
			if (this.neuf("sous" + i, ouvert)) { this.sous[i].setAttribute("visibility", ouvert ? "hidden" : "inherit"); }
			if (ouvert && this.neuf("ong" + i, E[i])) {
				z.j.setAttribute("visibility", E[i] === 2 ? "inherit" : "hidden"); z.r.setAttribute("visibility", E[i] === 3 ? "inherit" : "hidden");
				z.t.couleur(E[i] === 2 ? G.C.noir : G.C.blanc);
			}
			/* moteur arrete : chiffres blancs (capture) ; au demarrage, Ng deja vert a 49 % (photo) */
			const blanc = i === 1 ? m.ng < 1 : i === 0 ? m.trq < 1 : false;
			z.v.maj(V[i].toFixed(z.d), E[i] || (blanc ? 1 : 0));
		}
		this.np.maj(String(G.pas(m.np, 5)), e.np);
	}

	/* ---------- cadran unique ---------- */
	cadran(k) {
		const p = this.pC = G.cadre(this.h, 2, 161, 297, 247, k);
		this.CX = 157.5; this.CY = 318.4;
		this.arcs = G.el("g", {}, p); this.reperes = G.el("g", {}, p);
		this.index = {};
		/* aiguille : triangle, pointe a 104, base a 67, large de 24,4 */
		this.aig = new G.Groupe(p);
		this.aigF = G.forme(this.aig.n, "M" + this.CX + " " + (this.CY - 104) + "l12.2 37h-24.4Z", G.C.blanc);
		this.val = new G.Texte(p, 180.3, 352.7, 45.9, { a: "end", e: 0.922, e1: 1 }); this.uni = new G.Texte(p, 193.7, 348.6, 25.8, { e: 0.887 });
		this.fv = G.rect(p, 0, 315.5, 10, 41, G.C.jaune, { visibility: "hidden" }); this.fu = G.rect(p, 0, 325.5, 10, 31, G.C.jaune, { visibility: "hidden" });
		p.insertBefore(this.fv, this.val.n); p.insertBefore(this.fu, this.val.n);
		this.cart = new G.Groupe(p); this.cartF = G.rect(this.cart.n, 72, 365, 152, 25, G.C.blanc, { rx: 2 }); this.cartT = new G.Texte(this.cart.n, 150.5, 387.9, 26.2, { a: "middle", e: 0.975, c: G.C.noir });
		this.chrono = new G.Texte(p, 256, 186.4, 23.7, { a: "middle", e: 0.979 });
		this.prel = new G.Texte(p, 286, 188.2, 17.4, { a: "end", e: 1.06 });
	}
	/* echelle et zones de chaque cadran : p73 a p77 */
	plan(prio, e, m) {
		const V = G.C.vert, J = G.C.jaune, R = G.C.rouge, marche = m.etat === 4, C = G.APRES_753;
		if (prio === 0) {
			const x = G.borner(Math.round(m.trqMax * 2) / 2, 20, 103);
			return { a: 0, b: 120, fin: 80.5, z: e === 3 ? [[0, x, V], [x, 120, R]] : [[0, x, V], [103, 118, J]], t: e === 3 ? [] : e === 2 || !C ? [118] : [103], n: "" };
		}
		if (prio === 1) {
			if (m.etat !== 4) { return { a: 0, b: 110, fin: 80.5, z: [], t: [], n: "0,110" }; }        /* ventilation : echelle entiere [E] */
			return { a: 90, b: 110, fin: 80.5, z: e === 3 ? [[90, 104, V], [104, 110, R]] : [[90, 104, V], [104, 104.3, J]], t: e === 3 ? [] : [104.3], n: "90,110" };
		}
		if (marche) { return { a: 200, b: 1000, fin: 65, z: e === 3 ? [[400, 850, V], [850, 1000, R]] : [[400, 850, V], [850, 900, J]], t: e === 3 ? [] : [900], n: "" }; }
		return { a: 200, b: 1200, fin: 80.5, z: e === 3 ? [[400, 850, V], [850, 1200, R]] : [[400, 850, V], [850, 1000, J]], t: e === 3 ? [] : e === 2 || !C ? [1000] : [850], x: e === 3 ? [] : e === 2 || !C ? [900] : [], n: "" };
	}
	majCadran(m, etats, prio) {
		const e = [etats.trq, etats.ng, etats.itt][prio], v = [m.trq, m.ng, m.itt][prio], P = this.plan(prio, e, m), cx = this.CX, cy = this.CY;
		const ang = x => -110 + (P.fin + 110) * (G.borner(x, P.a, P.b) - P.a) / (P.b - P.a);
		if (this.neuf("cadran", prio + "/" + e + "/" + JSON.stringify(P))) {
			const g = this.arcs; G.vider(g);
			const rayon = (a, r1, r2, c, l) => G.forme(g, "M" + G.polaire(cx, cy, r1, a) + "L" + G.polaire(cx, cy, r2, a), null, c, l);
			/* la photo du vrai ecran au demarrage montre les traits rouges sous la bande de couleur : seul leur bout depasse vers l'aiguille */
			const traits = () => { for (let i = 0; i < P.t.length; i++) { rayon(ang(P.t[i]), 97, 121, G.C.rouge, 5); } };
			if (G.APRES_753) { traits(); }
			for (let i = 0; i < P.z.length; i++) { G.forme(g, G.arc(cx, cy, 111, ang(P.z[i][0]), ang(P.z[i][1])), null, P.z[i][2], 12); }
			G.forme(g, G.arc(cx, cy, 119.9, -110, P.fin), null, G.C.blanc, 2);
			rayon(-109, 97, 120.9, G.C.blanc, 4.2); rayon(P.fin - 1, 97, 120.9, G.C.blanc, 4.2);
			if (!G.APRES_753) { traits(); }
			for (let i = 0; P.x && i < P.x.length; i++) { rayon(ang(P.x[i]), 121, 133, G.C.rouge, 5); }
			if (P.n) { const n = P.n.split(","); G.fixes(g, [[n[0], 57, 380, 17.4, 0.95, G.C.blanc, "middle"], [n[1], 262, 318, 17.4, 0.95, G.C.blanc, "middle"]]); }
			this.aigF.setAttribute("fill", e === 2 ? G.C.jaune : e === 3 ? G.C.rouge : G.C.blanc);
		}
		this.aig.tour(ang(v), cx, cy);
		/* repere de couple de l'automanette et des programmes de croisiere : I ou T (p769 a p772) */
		const ix = m.repere, sr = prio === 0 && ix ? ix.t + Math.round(ix.v * 2) / 2 + ix.c : "";
		if (this.neuf("repere", sr)) {
			G.vider(this.reperes);
			if (sr) {
				const g = G.el("g", { transform: "rotate(" + ang(ix.v) + " " + cx + " " + cy + ")" }, this.reperes), c = ix.c === "vert" ? G.C.vert : G.C.blanc;
				G.trait(g, cx, cy - 116, cx, cy - 129, c, 2.4); if (ix.t === "T") { G.trait(g, cx - 7, cy - 129, cx + 7, cy - 129, c, 2.4); }
			}
		}
		/* valeur, unite, fonds */
		const ng = prio === 1, s = v.toFixed(ng ? 1 : 0), xd = ng && s.length > 4 ? 198 : 180.3, xu = xd + 13.4;
		if (this.neuf("valeur", s + prio + e)) {
			const c = e === 2 ? G.C.noir : e === 3 ? G.C.blanc : null, l = s.replace(".", "").length * 25.6 + (ng ? 13 : 0) + 5;
			this.val.mettre(s).couleur(c || G.C.vert); this.uni.mettre(prio === 2 ? "\u00b0C" : "%").couleur(c || G.C.blanc);
			this.val.poser(this.val.w, xd); this.uni.poser(prio === 2 ? 0.887 : 0.95, xu);
			const f = e === 3 ? G.C.rouge : G.C.jaune, vis = e > 1 ? "inherit" : "hidden", lu = prio === 2 ? 30 : 27;
			[[this.fv, xd - l + 1, l], [this.fu, xu - 2, lu]].forEach(q => { q[0].setAttribute("x", q[1]); q[0].setAttribute("width", q[2]); q[0].setAttribute("fill", f); q[0].setAttribute("visibility", vis); });
		}
		/* cartouche et minuterie de demarrage (p752) */
		const t = m.etat < 3 ? "ENGINE OFF" : m.etat === 3 ? "STARTING" : "";
		if (this.neuf("cartouche", t)) {
			this.cart.voir(t !== ""); this.cartT.mettre(t); const dem = t === "STARTING", l = dem ? 131 : 152;
			this.cartF.setAttribute("x", dem ? 85 : 72); this.cartT.poser(0.975, dem ? 151.5 : 150.5); this.cartF.setAttribute("width", l);
		}
		const d = Math.floor(m.demT || 0);
		this.chrono.mettre(m.etat === 3 ? ("0" + Math.floor(d / 60)).slice(-2) + ":" + ("0" + d % 60).slice(-2) : "");
		this.prel.mettre(m.etat === 4 ? (m.p25 ? "P2.5 HI" : m.p3 ? "P3" : "") : "");        /* p828 */
	}

	/* ---------- huile ---------- */
	huile(k) {
		const p = G.cadre(this.h, 303, 161, 113, 247, k);
		G.fixes(p, [["OIL", 349.5, 189.1, 17.3, 0.975], ["PSI", 325.7, 397.1, 17.4, 1.037], ["\u00b0C", 370.0, 397.1, 19.1, 0.835]]);
		this.gP = G.el("g", {}, p); this.gT = G.el("g", {}, p);
		this.iP = G.index(p, "d", 37.5, 14, 16.5, G.C.blanc); this.iT = G.index(p, "g", 37.5, 14, 16.5, G.C.blanc);
		this.vP = new G.Valeur(p, [309, 354.5, 43, 24.5], 350, 375.7, 23.8, { a: "end", e: 0.95, e1: 1.05 }); this.vT = new G.Valeur(p, [369, 354.5, 46, 24.5], 371.5, 375.7, 23.8, { e: 0.951, e1: 1.05 });
	}
	majHuile(m, e) {
		const C = G.APRES_753, V = G.C.vert, J = G.C.jaune, R = G.C.rouge, yp = v => 344 - v * 147 / (C ? 180 : 175), yt = v => 344 - (v + 40) * 0.735, marche = m.etat === 4 || m.etat === 5;
		const p = m.oilP, t = m.oilC, ep = e.oilP, et = e.oilC, basP = marche && p < 100, basT = t < 15;
		const sP = [C, marche, ep, basP].join(), sT = [C, et, basT].join();
		const dessine = (g, y, Z, T, gauche) => {
			G.vider(g); const x = gauche ? 333 : 371;
			const traits = () => { for (let i = 0; i < T.length; i++) { G.rect(g, gauche ? 313 : 371, y(T[i]) - 2.75, 38, 5.5, R); } };
			if (C) { traits(); }        /* sous la barre, comme sur la photo : ils ne se voient qu'a cote */
			for (let i = 0; i < Z.length; i++) { G.barre(g, x, y(Z[i][1]), 17, y(Z[i][0]) - y(Z[i][1]), Z[i][2], true); }
			const xl = gauche ? 350.5 : 370.5, b = gauche ? 313 : 408; G.trait(g, xl, 197, xl, 344, G.C.blanc, 1.4); G.trait(g, xl, 197, b, 197, G.C.blanc, 1.2); G.trait(g, xl, 344, b, 344, G.C.blanc, 1.2);
			if (!C) { traits(); }
		};
		if (this.neuf("jaugeP", sP)) {
			let Z, T;
			if (!C) { Z = marche ? [[60, 100, J], [100, 135, V], [135, 175, J]] : [[60, 100, J], [100, 135, V], [135, 175, J]]; T = [60, 175]; }
			else if (!marche) { Z = ep === 3 ? [[0, 135, V], [135, 180, R]] : [[0, 135, V], [135, 175, J]]; T = ep === 3 ? [] : ep === 2 ? [175] : [135]; }        /* p78 */
			else if (ep < 2) { Z = [[40, 100, J], [100, 135, V], [135, 175, J]]; T = [100, 135]; }        /* p79 */
			else if (basP) { Z = ep === 3 ? [[0, 100, R], [100, 135, V], [135, 175, J]] : [[40, 100, J], [100, 135, V], [135, 175, J]]; T = ep === 3 ? [135] : [40, 135]; }
			else { Z = ep === 3 ? [[40, 100, J], [100, 135, V], [135, 180, R]] : [[40, 100, J], [100, 135, V], [135, 175, J]]; T = ep === 3 ? [100] : [100, 175]; }
			dessine(this.gP, yp, Z, T, true);
		}
		if (this.neuf("jaugeT", sT)) {
			let Z, T;
			if (!C) { Z = [[-40, 0, J], [0, 104, V], [104, 110, J]]; T = [-40, 110]; }
			else if (et < 2) { Z = [[-40, 15, J], [15, 105, V], [105, 110, J]]; T = [15, 105]; }        /* p80 */
			else if (basT) { Z = [[-40, 15, et === 3 ? R : J], [15, 105, V], [105, 110, J]]; T = et === 3 ? [105] : [-40, 105]; }
			else { Z = et === 3 ? [[-40, 15, J], [15, 105, V], [105, 160, R]] : [[-40, 15, J], [15, 105, V], [105, 110, J]]; T = et === 3 ? [15] : [15, 110]; }
			dessine(this.gT, yt, Z, T, false);
		}
		this.iP.en(349.5, yp(G.borner(p, 0, C ? 180 : 175))); this.iT.en(371.3, yt(G.borner(t, -40, 160)));
		this.vP.maj(String(Math.round(p)), ep); this.vT.maj(String(Math.round(t)).replace("-", "\u2212"), et);
	}

	/* ---------- cabine : altitude, vitesse de variation, pression differentielle, altitude du terrain d'arrivee (p830, p831) ---------- */
	cabine(k) {
		const p = G.cadre(this.h, 2, 411, 207, 319, k), B = G.C.blanc, z = "\ue000";
		G.fixes(p, [["CABIN PRESS", 55.1, 438.2, 17.6, 1.006], ["ALT FT", 29.0, 461.7, 18.2, 1.007], ["RATE FPM", 114.8, 461.7, 18.2, 0.974], ["X1" + z + z + z, 78.6, 481.1, 17.5, 0.999],
			["15", 31.1, 503.1, 17.5, 0.931], ["1" + z, 31.3, 537.1, 17.4, 0.912], [z, 40.0, 603.0, 18.6, 0.957], ["+2", 121.5, 502.7, 17.9, 0.896], [z, 132.3, 553.2, 17.5, 0.970], ["\u22122", 122.4, 602.5, 17.9, 0.801],
			["DIFF PSI", 107.7, 654.2, 17.6, 1.032], [z, 33.4, 700.1, 18.6, 0.835], ["7", 167.0, 700.1, 18.0, 0.951], ["LFE FT", 13.8, 723.7, 18.1, 0.985]]);
		/* echelles : 0 a 15 000 ft et trait rouge a 10 000 ; +/-2 000 ft/min ; 0 a 7 psi et trait rouge a 6,2 (p68, p831 ; place du trait : capture) */
		G.barre(p, 67, 530, 12.5, 67, G.C.vert, true); G.trait(p, 79.5, 497, 79.5, 597, B, 1.4); G.trait(p, 57, 497, 80, 497, B, 1.2); G.trait(p, 57, 597, 80, 597, B, 1.2); G.rect(p, 57, 527, 23, 5.6, G.C.rouge);
		G.barre(p, 159, 497, 13, 100, G.C.vert, true); G.trait(p, 149, 497, 172, 497, B, 1.2); G.trait(p, 149, 597, 172, 597, B, 1.2);
		G.barre(p, 39.5, 660, 121, 14, G.C.vert, false); G.forme(p, "M39 665V659H173V684", null, B, 1.2); G.rect(p, 160, 659.5, 5.8, 24.5, G.C.rouge);
		this.iAlt = G.index(p, "d", 27.5, 9.4, 12.5, B); this.iTaux = G.index(p, "d", 28.2, 9.4, 12.5, B); this.iDif = G.index(p, "h", 21.3, 21, 7.3, B);
		this.vAlt = new G.Valeur(p, [7, 604, 74, 23.5], 79.4, 624.8, 24.2, { a: "end", e: 0.993, e1: 1.09 }); this.vTaux = new G.Valeur(p, null, 172.6, 625.9, 24.2, { a: "end", e: 0.97, e1: 1.09 });
		this.vDif = new G.Valeur(p, [46, 633, 38, 23.5], 81.2, 653.8, 24.2, { a: "end", e: 0.93 }); this.lfe = new G.Texte(p, 191.9, 724.1, 17.4, { a: "end", e: 0.939, c: G.C.cyan });
	}
	majCabine(m) {
		this.iAlt.en(78.8, 597 - G.borner(m.cabAlt, 0, 15000) / 150); this.iTaux.en(171.8, 547 - G.borner(m.cabTaux, -2000, 2000) / 40); this.iDif.en(39 + G.borner(m.cabDiff, 0, 7) * 134 / 7, 665.4);
		this.vAlt.maj(String(G.pas(m.cabAlt, 100)), m.cabAlt > 10000 ? 3 : 0); this.vTaux.maj(String(G.pas(m.cabTaux, 10)).replace("-", "\u2212"), 0);
		this.vDif.maj(Math.max(0, m.cabDiff).toFixed(1), m.cabDiff > 6.4 ? 3 : 0);        /* CABIN DIFF PRESS : p831 */
		this.lfe.mettre(m.lfe === null || m.lfe === undefined ? "\u2013\u2013\u2013\u2013" : m.lfe + (m.lfeNom ? "/" + m.lfeNom : "")).couleur(m.lfeNom ? G.C.magenta : G.C.cyan);
	}

	/* ---------- carburant : 0 a 150 USG, ambre a 9 USG et moins (p785, p786) ---------- */
	carburant(k) {
		const p = G.cadre(this.h, 213, 411, 203, 319, k), B = G.C.blanc;
		G.fixes(p, [["L", 237.9, 439.2, 18.2, 0.942], ["FUEL QTY", 276.7, 439.2, 17.4, 1.063], ["R", 387.8, 439.0, 18.6, 0.914], ["USG", 301.2, 461.1, 17.4, 1.006], ["125", 301.2, 490.1, 17.5, 0.938], ["100", 301.1, 525.1, 17.5, 0.948],
			["75", 304.5, 560.2, 17.5, 0.960], ["50", 304.2, 595.3, 17.6, 0.961], ["25", 304.2, 630.2, 17.5, 0.982], ["0", 309.5, 665.1, 17.3, 0.938], ["GPH", 233.9, 724.1, 17.4, 1.021]]);
		[[264, 10, 274, 259], [360, 8.5, 357, 357]].forEach((z, i) => {
			G.barre(p, z[0], 449, z[1], 197.4, G.C.vert, true); G.barre(p, z[0], 646.4, z[1], 12.6, G.C.jaune, true); G.rect(p, z[2], 448, 3, 211, B);
			for (let n = 1; n <= 6; n++) { G.rect(p, z[3], 658 - 35 * n, 18, 2, B); }
			G.rect(p, i ? 357 : 258, 656.4, 18.5, 6, G.C.rouge);
		});
		/* colonnes grises ombrees, leur haut suit le niveau */
		this.col = [0, 1].map(i => {
			const g = G.el("g", {}, p), L = [], x0 = i ? 382.2 : 233;
			const b = G.forme(g, "", "#d0d0d0");
			for (let j = 0; j < 17; j++) { const f = 0.55 + 0.45 * (1 - Math.abs(j - 8) / 8); L.push(G.rect(g, x0 + j, 500, 1.02, 159, G.teinte("#ffffff", f))); }
			return { b: b, L: L, x: x0 };
		});
		this.vG = new G.Valeur(p, [231.5, 674, 45, 23.5], 253.3, 694.8, 24.2, { a: "middle", e: 0.955, e1: 1.09 }); this.vD = new G.Valeur(p, [358, 674, 45, 23.5], 379.8, 694.8, 24.2, { a: "middle", e: 0.965, e1: 1.09 });
		this.gph = new G.Valeur(p, null, 331, 723.9, 24.2, { a: "middle", e: 0.955, e1: 1.09 });
		this.off = new G.Groupe(p); G.rect(this.off.n, 296.4, 675.4, 37, 21, "none", { stroke: B, "stroke-width": 1.8 }); new G.Texte(this.off.n, 299.6, 693.4, 19.9, { s: "OFF", e: 0.88 });
		this.fl = [G.forme(p, "M311.5 677.5V695.5L297 686.5Z", "none", G.C.cyan, 2), G.forme(p, "M318.5 677.5V695.5L333 686.5Z", "none", G.C.cyan, 2)];
	}
	majCarburant(m) {
		const Q = [m.carbG, m.carbD];
		for (let i = 0; i < 2; i++) {
			const y = Math.round((659 - 1.4 * G.borner(Q[i], 0, 150) - 3.4) * 4) / 4;
			if (this.neuf("col" + i, y)) {
				const c = this.col[i], h = Math.max(0, 659 - y);
				for (let j = 0; j < 17; j++) { c.L[j].setAttribute("y", y); c.L[j].setAttribute("height", h); }
				const d = Math.min(16, h); c.b.setAttribute("d", i ? "M383 " + y + "H367L383 " + (y + d) + "Z" : "M249 " + y + "H265L249 " + (y + d) + "Z");
			}
			(i ? this.vD : this.vG).maj(String(Math.round(Q[i])), m["casFuel" + (i ? "D" : "G")] || (Q[i] <= 9 ? 2 : 0));
			if (this.neuf("fl" + i, m.reservoir)) { this.fl[i].setAttribute("fill", m.reservoir === i + 1 ? G.C.cyan : "none"); this.fl[i].setAttribute("visibility", m.reservoir ? "inherit" : "hidden"); }
		}
		this.off.voir(!m.reservoir); this.gph.maj(String(Math.round(m.gph)), 0);
	}

	oxygene(k) {
		const p = G.cadre(this.h, 2, 734, 220, 40, k);
		G.fixes(p, [["OXY PSI", 18.4, 759.3, 17.4, 1.045]]); this.oxy = new G.Valeur(p, null, 185.3, 758.8, 23.9, { a: "end", e: 0.994 });
	}

	/* ---------- messages : m.cas = [{ t: texte, n: 3 rouge | 2 ambre | 1 blanc, a: acquitte }, ...], deja tries ---------- */
	cas(k) {
		const p = G.cadre(this.h, 2, 778, 220, 420, k); G.fixes(p, [["CAS", 90.3, 803.7, 23.8, 1.029]]);
		this.lig = []; for (let i = 0; i < this.casMax; i++) { const E = this.E, y = 818.4 + 25.65 * E * i; this.lig.push({ f: G.rect(p, 2, y, 217, 25.65 * E + 0.1, G.C.jaune, { visibility: "hidden" }), t: new G.Texte(p, 2.2, y + 21.4 * E, 25.4 * E, { e: 0.945 / E, fin: true }) }); }
		this.fh = G.forme(p, "M214 806l-7 9h14Z", G.C.blanc); this.fb = G.forme(p, "M214 1194l-7 -9h14Z", G.C.blanc); this.casDepuis = 0;
	}
	majCas(m) {
		const L = m.cas || [], n = L.length, d = this.casDepuis = G.borner(m.casDepuis || 0, 0, Math.max(0, n - this.casMax)), f = G.fixesCas(L);
		for (let i = 0; i < this.casMax; i++) {
			const l = this.lig[i], c = L[i < f ? i : i + d], coul = c ? (c.n === 3 ? G.C.rouge : c.n === 2 ? G.C.jaune : G.C.blanc) : "", vif = c && !c.a && c.n > 1;
			if (!this.neuf("cas" + i, c ? c.t + c.n + vif : "")) { continue; }
			l.t.mettre(c ? c.t : ""); l.f.setAttribute("visibility", vif ? "inherit" : "hidden");
			if (vif) { l.f.setAttribute("fill", coul); l.t.couleur(c.n === 3 ? G.C.blanc : G.C.noir); } else if (c) { l.t.couleur(coul); }
		}
		this.fh.setAttribute("visibility", d > 0 ? "inherit" : "hidden"); this.fb.setAttribute("visibility", n - d > this.casMax ? "inherit" : "hidden");
	}

	/* ---------- electricite : batterie -100 a +200 A (ambre au-dela de 50), generatrice, tensions 14 a 33 V, traits rouges a 22 et 30, vert des 26 (capture ; 26 V : p231) ---------- */
	electricite(k) {
		const p = G.cadre(this.h, 218, 734, 198, 210, k), B = G.C.blanc, V = G.C.vert, J = G.C.jaune;
		G.fixes(p, [["ELECTRICAL", 263.7, 753.1, 17.5, 1.050]]);
		this.tA = new G.Valeur(p, [227.5, 760, 49, 19], 230.2, 776.1, 17.4, { s: "AMPS", e: 1.002, c: B }); this.tV = new G.Valeur(p, [228, 859, 56, 20], 230.6, 875.3, 17.4, { s: "VOLTS", e: 1.08, c: B });
		[793, 825].forEach((y, i) => {
			if (i) { G.barre(p, 231.5, y + 10, 112, 13.5, V, false); } else { G.barre(p, 231.5, y + 10, 56, 13.5, V, false); G.barre(p, 287.5, y + 10, 56, 13.5, J, false); G.trait(p, 268.7, y + 10, 268.7, y + 24, B, 1.2); }
			G.forme(p, "M231.2 " + y + "V" + (y + 24) + "H343.8V" + y, null, B, 1.4);
		});
		this.iB = G.index(p, "b", 21, 20.8, 8, B, "B"); this.iG = G.index(p, "b", 21, 20.8, 8, B, "G");
		this.vB = new G.Valeur(p, [365.5, 796, 49.5, 23.5], 414.3, 817, 25.5, { a: "end", e: 0.96, e1: 1.09 }); this.vGe = new G.Valeur(p, [365.5, 828, 49.5, 23.5], 414.3, 849, 25.5, { a: "end", e: 0.96, e1: 1.09 });
		const x = v => 278.3 + (v - 22) * 5.91; this.xV = x;
		G.trait(p, 231.2, 884, 231.2, 934, B, 1.4); G.trait(p, 343.8, 884, 343.8, 934, B, 1.4); G.trait(p, 231.2, 911.5, 343.8, 911.5, B, 1.2);
		G.barre(p, 278.3, 904, x(26) - 278.3, 13, J, false); G.barre(p, x(26), 904, 325.6 - x(26), 13, V, false); G.rect(p, 275.5, 884, 5.6, 50, G.C.rouge); G.rect(p, 322.8, 884, 5.6, 50, G.C.rouge);
		this.iV = [[B, "b", "B", 910.7], [B, "h", "E", 909.8]].map(q => [B, J, G.C.rouge].map(c => G.index(p, q[1], 21, 20.8, 6.2, c, q[2])));
		this.vV = [901.3, 933.3].map(y => new G.Valeur(p, [365.5, y - 21.4, 49.5, 23.3], 415.3, y, 26, { a: "end", e: 0.937 }));
	}
	majElectricite(m) {
		const ea = m.battA > 50 ? 2 : 0; this.tA.etat(ea); this.iB.en(268.7 + G.borner(m.battA, -100, 200) * 0.3733, 809.3); this.iG.en(231.2 + G.borner(m.genA, 0, 300) * 0.3753, 841.1);
		this.vB.maj(String(Math.round(m.battA)).replace("-", "\u2212"), ea); this.vGe.maj(String(Math.round(m.genA)), 0);
		const U = [m.battV, m.essV]; let pire = 0;
		for (let i = 0; i < 2; i++) {
			const u = U[i], e = u < 22 || u > 30 ? 3 : u < 26 ? 2 : 0; pire = Math.max(pire, e); this.vV[i].maj(u.toFixed(1), e);
			for (let c = 0; c < 3; c++) { this.iV[i][c].voir(c === (e ? e - 1 : 0)).en(this.xV(G.borner(u, 14, 33)), i ? 909.8 : 910.7); }
		}
		this.tV.etat(pire);
	}

	/* ---------- compensateurs et volets ---------- */
	compensateurs(k) {
		const p = G.cadre(this.h, 226, 948, 190, 250, k), B = G.C.blanc, V = G.C.vert, C = G.C.cyan;
		G.fixes(p, [["TRIMS", 292.6, 966.1, 17.5, 0.984], ["ELEV", 250.7, 985.7, 18.2, 0.992], ["DN", 232.7, 1005.7, 18.2, 0.968], ["UP", 234.2, 1106.2, 17.6, 0.938], ["RUD", 342.9, 1008.1, 17.6, 0.956], ["AIL", 345.0, 1100.5, 17.6, 1.004],
			["UP", 380.2, 1122.2, 17.6, 0.948], ["T/O", 375.6, 1144.3, 17.6, 1.005], ["LDG", 350.8, 1194.1, 17.4, 1.035], ["FLAPS", 231.7, 1183.1, 17.5, 1.058]]);
		G.barre(p, 270.3, 1021.7, 11.2, 20.3, V, true); G.forme(p, "M260 1000H282.7V1100H260", null, B, 1.4);
		G.rect(p, 349, 1028, 6.6, 13, B); G.barre(p, 375, 1031.5, 10.3, 9.5, V, false); G.forme(p, "M317.8 1018V1042H401V1018", null, B, 1.6);
		G.rect(p, 349, 1061, 6.6, 9.5, B); G.forme(p, "M299.8 1083.5V1060H401V1083.5", null, B, 1.6);
		this.iPr = G.index(p, "d", 27.5, 9.4, 11, C); this.iDi = G.index(p, "b", 26.5, 14, 9, C); this.iGa = G.index(p, "h", 26.5, 14, 10.5, C);
		/* volet : pivot au bord d'attaque (263, 1116), nez rond, bord de fuite a 90 ; tourne de l'angle reel, reperes a 0, 10 et 34 degres */
		G.trait(p, 348, 1116, 369, 1116, B, 1.6); [[10, 84.5, 106], [34, 90.3, 106.5]].forEach(a => { const t = a[0] * Math.PI / 180, c = Math.cos(t), s = Math.sin(t); G.trait(p, 263 + a[1] * c, 1116 + a[1] * s, 263 + a[2] * c, 1116 + a[2] * s, B, 1.6); });
		this.vol = new G.Groupe(p); G.forme(this.vol.n, "M271.2 1106.6C275 1106.2 278.6 1106.6 282 1107.9L353 1115.4L281 1122.6C278 1124.3 275 1124.9 271.6 1124.8A9.1 9.1 0 0 1 271.2 1106.6Z", C);
	}
	majCompensateurs(m) {
		this.iPr.en(281.7, G.table(G.TRIMS.prof, m.trimP)); this.iDi.en(G.table(G.TRIMS.dir, m.trimD), 1040.3); this.iGa.en(G.table(G.TRIMS.gau, m.trimG), 1061.4); this.vol.tour(m.volets, 263, 1116);
	}

	/* ---------- mesures perdues (disjoncteurs ENGINE AIRFRAME 1 et 2, FUEL GAGE 1 et 2 : p799, p800) ---------- */
	/* croix rouge sur le champ, chiffres et index retires : signe habituel de ces ecrans, le manuel ne le dessine pas [E] */
	majPannes(m, prio) {
		const x = m.sansMesure || 0; if (!this.neuf("pannes", x + "/" + (x ? prio : 0)) || (!x && !this.croix)) { return; }
		const a = !!(x & 1), b = !!(x & 2), g = !!(x & 4), d = !!(x & 8), c = prio === 0 ? a : b;
		if (!this.croix) {
			const s = G.cadre(this.h, 0, 81, 420, 653, this.k);
			this.croix = [[4, 87, 94, 68], [106, 87, 92, 68], [205, 87, 92, 68], [305, 87, 109, 68], [8, 167, 286, 236], [307, 167, 105, 236], [215, 445, 82, 257], [338, 445, 76, 257], [288, 704, 86, 24]].map(r => {
				const t = new G.Groupe(s); G.forme(t.n, "M" + r[0] + " " + r[1] + "l" + r[2] + " " + r[3] + "m" + -r[2] + " 0l" + r[2] + " " + -r[3], null, G.C.rouge, 4); return t;
			});
		}
		[a && prio !== 0, b && prio !== 1, b && prio !== 2, a, c, a, g, d, b].forEach((v, i) => { this.croix[i].voir(v); });
		this.ong[0].v.voir(!a); this.ong[1].v.voir(!b); this.ong[2].v.voir(!b); this.np.voir(!a); this.aig.voir(!c); this.val.voir(!c); this.uni.voir(!c);
		[this.iP, this.iT, this.vP, this.vT].forEach(o => o.voir(!a)); this.gph.voir(!b); this.vG.voir(!g); this.vD.voir(!d);
		[g, d].forEach((v, i) => { this.col[i].b.parentNode.setAttribute("visibility", v ? "hidden" : "inherit"); });
	}

	/* priorite du cadran (p750, p751) : 0 couple, 1 Ng, 2 ITT */
	priorite(m, e) {
		if (m.etat === 7) { return 1; }
		if (m.etat !== 4) { return 2; }
		if (e.itt > 1 && e.itt >= e.ng && e.itt >= e.trq) { return 2; }
		if (e.ng > 1 && e.ng >= e.trq) { return 1; }
		return 0;
	}
	maj(m, dt) {
		let e = this.s.maj(m, dt || 0); const x = (m.sansMesure || 0) & 3;
		if (x) { e = Object.assign({}, e, x & 1 ? { trq: 0, np: 1, oilP: 1, oilC: 1 } : {}, x & 2 ? { ng: 0, itt: 0 } : {}); }        /* une mesure perdue ne colore rien */
		const p = this.priorite(m, e); this.majPannes(m, p);
		this.majRadios(m); this.majOnglets(m, e, p); this.majCadran(m, e, p); this.majHuile(m, e); this.majCabine(m); this.majCarburant(m);
		this.oxy.maj(String(Math.round(m.oxy)), m.oxy < 217 ? 2 : 0);        /* minimum d'emploi 217 psi : p840 ; couleur [E] */
		this.majCas(m); this.majElectricite(m); this.majCompensateurs(m);
	}
};

/* ================ 20_cas ================ */
/* 20_cas.js : messages d'alarme (CAS) du TBM 960, relies a nos variables.
   Textes, couleurs et conditions : manuel du pilote, table relue dans cockpit/faits/faits_avionique_cas.json (pages citees).
   Une condition rend le niveau : 0 eteint, 1 blanc, 2 ambre, 3 rouge ; ou [gauche, droite] pour un message a suffixes L et R.
   d(nom, vrai) rend le nombre de secondes ecoulees depuis que \u00ab vrai \u00bb l'est. */
G.CLE_CAS = "tbm960-";
G.MESSAGES = (function () {
	const n = (v, c) => v ? c : 0, si = (v, c) => v === c ? c : 0, LR = ["L", "R"];
	return [
		/* rouges */
		["AURAL_WRN_FAIL", "AURAL WRN FAIL", (m, d) => n(d("audio", m.sansAudio) > 3, 3)],         /* p165 ; ici, boite audio sans courant : les alertes passent par elle (p621) */
		["CABIN_ALTITUDE", "CABIN ALTITUDE", m => m.casCabAlt],                                    /* p831 : plus de 10 000 ft */
		["CABIN_DIFF_PRESS", "CABIN DIFF PRESS", m => m.casCabDp],                                 /* p831 : plus de 6,4 psi */
		["DOOR", "DOOR", m => n(m.portes[0] > 0.01 || m.portes[1] > 0.01, 3)],                     /* p655, p658 : porte cabine ou pilote */
		["FADEC_FAIL", "FADEC FAIL", m => si(m.casFadec, 3)],                                      /* p744 ; variable reservee, encore jamais ecrite */
		["FUEL_CLOGGING", "FUEL CLOGGING", m => m.casFiltre],                                      /* p785 : ambre puis rouge */
		["FUEL_OFF", "FUEL OFF", m => n(!m.reservoir, 3)],                                         /* p781 */
		["FUEL_PRESS", "FUEL PRESS", m => m.casFuelP],                                             /* p785 : moins de 10 psi, tolerance 2 */
		["GEAR_UNSAFE", "GEAR UNSAFE", m => n(m.trainFaux, 3)],                                    /* p723 */
		["HOMESAFE_RQST", "HOMESAFE RQST", m => m.casHomesafe],                                    /* p882 */
		["ITT", "ITT", m => si(m.casItt, 3)],                                                      /* p752 */
		["NG", "NG", m => si(m.casNg, 3)],                                                         /* p752 */
		["O2_CYL_CLOSED", "O2 CYL CLOSED", m => n(m.casO2, 3)],                                    /* p157, p840 : robinet de la bouteille ferme ; variable CAS_O2_CYL reservee */
		["OIL_PRESS", "OIL PRESS", m => m.casHuileP],                                              /* p753, p754 */
		["OIL_TEMP", "OIL TEMP", m => m.casHuileT],                                                /* p754 */
		["PARK_BRAKE", "PARK BRAKE", m => n(m.parc, 3)],                                           /* p733 */
		["PRESSU_OFF", "PRESSU OFF", m => m.casPressu],                                            /* p831 */
		["PROP", "PROP", m => si(m.casProp, 3)],                                                   /* p753 */
		/* ambres */
		["AFRM_DEICE_FAIL", "AFRM DEICE FAIL", m => m.casBoudins],                                 /* p864 */
		["AP_ON_YD_OFF", "AP ON YD OFF", (m, d) => n(d("yd", m.ap && !m.yd) > 1, 2)],              /* p256 */
		["AUTO_SEL", "AUTO SEL", m => n(m.selMode !== "AUTO", 2)],                                 /* p784, p786 */
		["AUX_BP_ON", "AUX BP ON", m => n(m.pompe, 2)],                                            /* p785 */
		["BAT_AMP", "BAT AMP", (m, d) => n(d("bat", m.sol && m.battA > 50) > 1, 2)],               /* p228 : plus de 50 A au sol */
		["BAT_OFF", "BAT OFF", m => n(!m.batOn, 2)],                                               /* p807 */
		["CARGO_DOOR", "CARGO DOOR", m => n(m.portes[2] > 0.01, 2)],                               /* p659 */
		["CHIP", "CHIP", m => m.casChip],                                                          /* p755 */
		["ECS_DEGRADED", "ECS DEGRADED", m => m.casEcs],                                           /* p831 */
		["ENG_PROT_ACTIVE", "ENG PROT ACTIVE", m => m.casEngprot],                                 /* p743 */
		["ESP_DEGRADED_AOA", "ESP DEGRADED AOA", (m, d) => n(d("aoa", !m.cAoa) > 3 && !m.espPanne, 2)],   /* p254 : ici, sonde d'incidence sans courant */
		["ESP_DEGRADED_IAS", "ESP DEGRADED IAS", (m, d) => n(d("adc", !m.cAdc1 && !m.cAdc2) > 3 && !m.espPanne, 2)],   /* p253 : ici, les deux centrales anemometriques sans courant */
		["ESP_FAIL", "ESP FAIL", m => n(m.espPanne, 2)],                                           /* p252 : ici, centrales d'attitude ou servos sans courant */
		["EXCEEDANCE", "EXCEEDANCE", m => m.casExceed],                                            /* p755 */
		["FADEC_FAULT", "FADEC FAULT", m => si(m.casFadec, 2)],                                    /* p743 */
		["FEATHER_MISMATCH", "FEATHER MISMATCH", m => m.casDrapeau],                               /* p764 */
		["FUEL_IMBALANCE", "FUEL IMBALANCE", (m, d) => n(d("ecart", Math.abs(m.carbG - m.carbD) > 15 && !(m.sansMesure & 12)) > 30, 2)],  /* p786 : plus de 15 USG pendant 30 s */
		["FUEL_LOW", "FUEL LOW", m => [n(m.carbG <= 9, 2), n(m.carbD <= 9, 2)], LR],               /* p786 : 9 USG ou moins */
		["GPU_DOOR", "GPU DOOR", m => n(m.portes[4] > 0.01, 2)],                                   /* p807 */
		["GWX_FAIL", "GWX FAIL", (m, d) => n(d("radar", !m.cRadar) > 3, 2)],                       /* p270 : ici, radar sans courant */
		["ICE_DETECTED", "ICE DETECTED", m => si(m.casGivre, 2)],                                  /* p863 */
		["ICE_DETECTION_FAIL", "ICE DETECTION FAIL", m => m.casGivrePanne],                        /* p863 */
		["IGNITION", "IGNITION", m => n(m.allumage, 2)],                                           /* p756 */
		["INERT_SEP_FAIL", "INERT SEP FAIL", m => si(m.casSep, 2)],                                /* p760 : pas a fond apres 50 s */
		["ITT_HI", "ITT HI", m => si(m.casItt, 2)],                                                /* p753 */
		["LDG_GEAR_UP", "LDG GEAR UP", m => n(m.casTrain, 2)],                                     /* p727 */
		["LOW_VOLTAGE", "LOW VOLTAGE", (m, d) => n(d("volt", m.battV > 1 && m.battV < 26) > 2, 2)],/* p231, p807 : moins de 26 V */
		["MAIN_GEN", "MAIN GEN", m => n(!m.genPri, 2)],                                            /* p807 */
		["NP_2000_MAX", "NP 2000 MAX", m => m.casNp2000],                                          /* p745 */
		["PITOT_HT_ON", "PITOT HT ON", m => [n(m.casPitotChaud & 1, 2), n(m.casPitotChaud & 2, 2)], LR],   /* p866 */
		["PITOT_NO_HT", "PITOT NO HT", m => [n(m.casPitotFroid & 1, 2), n(m.casPitotFroid & 2, 2)], LR],   /* p866 */
		["PRESSU_BACKUP", "PRESSU BACKUP", m => m.casSecours],                                     /* p831 */
		["PROP_DEICE_FAIL", "PROP DEICE FAIL", m => m.casHelice],                                  /* p865 */
		["PROP_DEICE_ON", "PROP DEICE ON", m => m.casHeliceSol],                                   /* p865 */
		["SET_PWR_TO_IDLE", "SET PWR TO IDLE", (m, d) => n(d("ralenti", m.etat === 2 && m.modeMoteur && !m.manetteRalenti) > 0.5, 2)],  /* p334 */
		["STALL_HEAT_ON", "STALL HEAT ON", m => m.casPaletteChaude],                               /* p866 */
		["STALL_NO_HEAT", "STALL NO HEAT", m => m.casPalette],                                     /* p866 */
		["TRAFFIC_FAIL", "TRAFFIC FAIL", (m, d) => n(d("trafic", !m.cTrafic) > 3, 2)],             /* p272 : ici, systeme sans courant */
		["USE_OXYGEN_MASK", "USE OXYGEN MASK", m => m.casOxy],                                     /* p840 */
		["VACUUM_LOW", "VACUUM LOW", m => m.casVide],                                              /* p858 */
		["XPDR1_FAIL", "XPDR1 FAIL", (m, d) => n(d("xp1", !m.cXpdr1) > 3, 2)],                     /* p268 : ici, sans courant */
		["XPDR2_FAIL", "XPDR2 FAIL", (m, d) => n(d("xp2", !m.cXpdr2) > 3, 2)],
		/* blancs */
		["ABORTING_START", "ABORTING START", m => m.casAbort],                                     /* p757 */
		["ESP_OFF", "ESP OFF", m => n(m.espOff, 1)],                                               /* p766 : protection coupee par le pilote */
		["FEATHER_SECURED", "FEATHER SECURED", m => m.casDrapeauOk],                               /* p764 */
		["INERT_SEP_ON", "INERT SEP ON", m => si(m.casSep, 1)],                                    /* p760 */
		["NO_ICE_DETECTED", "NO ICE DETECTED", m => si(m.casGivre, 1)],                            /* p863 */
		["STARTER", "STARTER", m => n(m.starter, 1)]                                               /* p758 */
	];
})();
/* compare les conditions cinq fois par seconde et n'envoie que les changements.
   Avion charge moteur en marche : la cabine, le vide et les pompes mettent une vingtaine de secondes a s'etablir [lu dans le jeu]. Les messages attendent alors 25 s, et 3 s
   apres la prise en main ; ceux qui restent entrent deja vus, comme le fait le jeu a la mise sous tension. Avion froid : deux secondes seulement. */
G.MoteurCas = class {
	constructor(envoi, enJeu) { this.envoi = envoi; this.enJeu = enJeu || (() => true); this.age = 0; this.main = 0; this.lance = false; this.ouvert = false; this.e = {}; this.D = {}; this.dt = 0; this.t = 0; this.s = 0; this.n = 0; this.d = (nom, vrai) => (this.D[nom] || (this.D[nom] = new G.Duree())).maj(vrai, this.dt); G.MESSAGES.forEach(q => envoi.inscrire(G.CLE_CAS + q[0], q[1], q[3])); }
	un(cle, suf, n) {
		const c = cle + (suf || ""), av = this.e[c] || 0; n = Math.round(G.borner(Number(n) || 0, 0, 3)); if (n === av) { return; }
		if (av) { this.envoi.mettre(cle, suf, av, false); } if (n) { this.envoi.mettre(cle, suf, n, true, this.muet || this.silence); } this.e[c] = n;
	}
	maj(m, dt) {
		this.t += dt; if (this.t < 0.2) { return; } this.dt = this.t; this.s += this.t; this.t = 0;
		m.espPanne = this.d("esp", (!m.cAhrs1 && !m.cAhrs2) || !m.cApCtrl || !m.cApServos) > 3 ? 1 : 0;
		if (!this.ouvert) { this.age += this.dt; this.main = this.enJeu() ? this.main + this.dt : 0; if (this.age < 10 && m.etat === 4) { this.lance = true; } }
		const pret = this.ouvert || (this.lance ? this.age >= 25 && this.main >= 3 : this.age >= 2); this.muet = pret && !this.ouvert && this.lance; this.ouvert = pret;
		G.MESSAGES.forEach(q => { const r = q[2](m, this.d), cle = G.CLE_CAS + q[0]; if (!pret) { return; } if (q[3]) { q[3].forEach((s, i) => this.un(cle, s, r[i])); } else { this.un(cle, "", r); } });
		if (this.s >= 1) { this.s = 0; this.n = (this.n + 1) % 100000; G.ecrireL("CAS_PRET", this.n + 1); }      /* battement attendu par la zone comportements */
	}
};
/* envoi vers le moteur d'alarmes du G3000 (celui de la page de base : un seul pour tout le poste) */
G.EnvoiCas = class {
	constructor(sdk, bus) { this.p = bus.getPublisher(); this.r = new sdk.CasRegistrationManager(bus); const A = sdk.AnnunciationType; this.N = [0, A.Advisory, A.Caution, A.Warning]; }
	inscrire(cle, t, suf) { const d = { uuid: cle, message: t }; if (suf) { d.suffixes = suf; } this.r.register(d); }
	mettre(cle, suf, n, oui, vu) { const k = { uuid: cle }, d = { key: k, priority: this.N[n] }; if (suf) { k.suffix = suf; } if (oui && vu) { d.initialAcknowledge = true; } this.p.pub(oui ? "cas_activate_alert" : "cas_deactivate_alert", d, true, false); }
};
/* liste triee du moteur de base, mise sous la forme que lit la bande : { t, n, a } */
G.listeCas = function (sdk, casSystem) {
	const A = sdk.AnnunciationType, L = casSystem.casActiveMessageSubject.getArray(), r = [];
	for (let i = 0; i < L.length; i++) { const c = L[i], s = c.suffixes && c.suffixes.length ? " " + c.suffixes.join("-") : ""; r.push({ t: c.message + s, n: c.priority === A.Warning ? 3 : c.priority === A.Caution ? 2 : 1, a: c.acknowledged ? 1 : 0 }); }
	return r;
};
/* hors du jeu : meme classement que le moteur de base (niveau, puis le plus recent en haut), pour nos pages d'essai */
G.EnvoiEssai = class {
	constructor() { this.D = {}; this.L = []; this.h = 0; }
	inscrire(cle, t, suf) { this.D[cle] = { t: t, suf: suf }; }
	mettre(cle, suf, n, oui, vu) {
		const i = this.L.findIndex(x => x.cle === cle && x.n === n), x = this.L[i];
		if (oui) { if (x) { if (suf && x.suf.indexOf(suf) < 0) { x.suf.push(suf); x.suf.sort(); } x.a = x.a && vu ? 1 : 0; x.h = ++this.h; } else { this.L.push({ cle: cle, n: n, a: vu ? 1 : 0, h: ++this.h, suf: suf ? [suf] : [] }); } }
		else if (x) { x.suf = x.suf.filter(s => s !== suf); if (!x.suf.length) { this.L.splice(i, 1); } }
	}
	acquitte() { this.L.forEach(x => { x.a = 1; }); }
	liste() { return this.L.slice().sort((a, b) => b.n - a.n || b.h - a.h).map(x => ({ t: this.D[x.cle].t + (x.suf.length ? " " + x.suf.join("-") : ""), n: x.n, a: x.a })); }
};

/* ================ 30_synoptiques ================ */
/* 30_synoptiques.js : pages de l'ecran central. Chaque page fait 495 x 748 (demi-ecran) ; dans un volet entier elle est centree.
   Moteur et carburant : cotes de la capture du vrai ecran (1 920 x 1 200). Electricite : schema de la figure 7.9.1 du manuel (p793), dans
   le dessin des pages du 930. Avion : contour tire de notre propre modele. Air et degivrage : page a nous [E], le vrai avion n'en montre pas.
   Couleurs (guide du 930) : blanc coupe, cyan choisi, vert en marche, jaune panne, rouge alarme. */
G.SY = { blanc: "#ffffff", vert: "#00ff00", cyan: "#00ffff", jaune: "#ffff00", rouge: "#e11414", gris: "#808080", fond: "#323233", bord: "#686868", moteur: "#1a1a1a", table: "#7f7f7f" };

/* conduite ou fil : trait dont seule la couleur change */
G.Tuyau = class {
	constructor(p, d, e, c) { this.c = c || G.SY.blanc; this.n = G.forme(p, d, null, this.c, e || 2.2); }
	couleur(c) { if (c !== this.c) { this.c = c; this.n.setAttribute("stroke", c); } return this; }
};
/* vanne ou contacteur : cercle, trait dans le sens du passage = ouvert, en travers = ferme */
G.Vanne = class {
	constructor(p, x, y, debout, r) {
		r = r || 21.5; const h = "M" + (x - r) + " " + y + "H" + (x + r), v = "M" + x + " " + (y - r) + "V" + (y + r), c = r * 0.32;
		this.d = ["", debout ? v : h, debout ? h : v,
			"M" + (x - r) + " " + (y + c) + "H" + (x - c) + "Q" + x + " " + (y + c) + " " + x + " " + y + "V" + (y - r),
			"M" + (x + r) + " " + (y + c) + "H" + (x + c) + "Q" + x + " " + (y + c) + " " + x + " " + y + "V" + (y - r)];
		this.o = G.el("circle", { cx: x, cy: y, r: r, fill: G.SY.fond, stroke: G.SY.blanc, "stroke-width": 2.2 }, p); this.t = G.forme(p, "", null, G.SY.blanc, 2.2);
		this.m = -1; this.c = G.SY.blanc;
	}
	etat(m, c) { if (m !== this.m) { this.m = m; this.t.setAttribute("d", this.d[m]); } if (c !== this.c) { this.c = c; this.o.setAttribute("stroke", c); this.t.setAttribute("stroke", c); } return this; }
};
/* cadre gris arrondi, avec son titre */
G.panneau = function (p, x, y, l, h, titre, a, tx, ty) {
	G.rect(p, x + 2.5, y + 2.5, l - 5, h - 5, G.SY.fond, { rx: 17, stroke: G.SY.bord, "stroke-width": 5 });
	if (titre) { new G.Texte(p, tx, ty, 18.2, { s: titre, a: a, e: 0.97 }); }
};
/* page de base */
G.Syn = class {
	constructor(parent, largeur) {
		this.sig = {}; const k = G.K;
		this.h = G.div(parent, "tbm", { left: Math.round(((largeur || 495) - 495) / 2) + "px", top: "0px", width: "495px", height: "748px" });
		this.p = G.cadre(this.h, 0, 0, 742.5, 1122, k); this.g = G.el("g", {}, this.p); this.dessin(this.g);
	}
	neuf(cle, v) { if (this.sig[cle] === v) { return false; } this.sig[cle] = v; return true; }
	ecran(largeur) { this.h.style.left = Math.round((largeur - 495) / 2) + "px"; }
};
/* tableau du bas : filets gris epais, deux colonnes */
G.tableau = function (p, x1, x2, xm, Y) {
	for (let i = 0; i < Y.length; i++) { G.rect(p, x1, Y[i], x2 - x1, 5.4, G.SY.table); }
	if (xm) { G.rect(p, xm, Y[0] + 5.4, 6, Y[Y.length - 1] - Y[0] - 5.4, G.SY.table); }
};

/* ==================== moteur et carburant ==================== */
G.SynMoteur = class extends G.Syn {
	dessin(g) {
		const p = G.el("g", { transform: "translate(-1175 -72)" }, g), S = G.SY, B = S.blanc;
		G.panneau(p, 1264, 229, 544.5, 339.5, "", "", 0, 0); G.panneau(p, 1202.5, 702, 681.5, 425.5, "", "", 0, 0);
		/* helice : pales grises a bout blanc, casserole */
		const pale = "M1518 152.5C1500 150.8 1470 149.6 1448 151.2C1415 153.2 1385 155.8 1360 159.8L1343 163.5Q1335.4 166 1335.4 169.5Q1336 174 1343 175.4C1400 176.8 1470 177.6 1517 178.6";
		const h = G.el("g", {}, p); [0, 1].forEach(i => { const q = G.el("g", i ? { transform: "translate(3089 0) scale(-1 1)" } : {}, h); G.forme(q, pale, null, "#8c8c8c", 2.4); G.forme(q, "M1358 160L1343 163.6Q1335.6 166 1335.6 169.5Q1336 174 1343 175.4L1358 175.7Z", B); G.forme(q, "M1366 159.2V176", null, B, 2.2); });
		G.forme(p, "M1514.8 183.2C1520 160 1530 122.5 1545 120.4C1560 122.5 1571 160 1576.4 183.2Z", S.moteur, "#8c8c8c", 3.2, { "stroke-linejoin": "round" });
		/* conduites cachees par le moteur : tracees avant lui */
		this.entree = new G.Tuyau(p, "M1390 209V513H1433"); this.sepG = new G.Tuyau(p, "M1244 454H1319.5"); this.sepD = new G.Tuyau(p, "M1362.5 454H1390");
		this.p3a = new G.Tuyau(p, "M1624 329H1683.5"); this.p3b = new G.Tuyau(p, "M1726.5 329H1765V388"); this.p25 = new G.Tuyau(p, "M1624 388H1765"); this.pr1 = new G.Tuyau(p, "M1765 388V407.5"); this.pr2 = new G.Tuyau(p, "M1765 450.5V602");
		G.forme(p, "M1490.5 186.6H1596.5L1623.5 285V410H1635V446L1654 453V545.5L1617.5 557.5V574L1595.5 597H1490.5L1468.5 574V557.5L1433 545.5V453L1451 446V410H1463V285Z", S.moteur, B, 2.4, { "stroke-linejoin": "round" });
		this.pas = ["STARTER", "IGNITION"].map((t, i) => { const y = i ? 510.2 : 469.2, l = i ? 121 : 119, c = G.rect(p, 1482.7, y, l, i ? 31.6 : 29, "#2b2b2b", { rx: i ? 15.8 : 14.5, stroke: B, "stroke-width": 2.6 }); const x = new G.Texte(p, i ? 1541.8 : 1540.8, i ? 530.4 : 488.4, 17.6, { a: "middle", e: i ? 1.115 : 1.0, s: t }); x.n.setAttribute("stroke", B); x.n.setAttribute("stroke-width", 0.7); return { c: c, t: x }; });
		G.fixes(p, [["INERT SEP", 1294, 424, 18.2, 0.99], ["Air Intake", 1281.2, 549, 18.2, 1.03], ["Bleed system", 1678.6, 262, 18.2, 0.997], ["P3", 1693.8, 298.6, 18.2, 1.0], ["PRESSU", 1673, 438.8, 18.2, 0.96]]);
		this.vP3 = new G.Vanne(p, 1705, 329.5, false); this.vPr = new G.Vanne(p, 1764.5, 429, true); this.vSep = new G.Vanne(p, 1341, 455, false);
		/* carburant */
		this.haut = new G.Tuyau(p, "M1544.5 598V909.5"); this.cotes = [new G.Tuyau(p, "M1444 936H1522.5"), new G.Tuyau(p, "M1566 936H1643")];
		this.vBp = new G.Vanne(p, 1544, 770.5, true); this.vSel = new G.Vanne(p, 1544, 931, true);
		G.fixes(p, [["Fuel system", 1773.8, 726, 18.2, 0.997], ["AUX BP", 1439.6, 770, 18.2, 0.985], ["FUEL SEL", 1509, 998, 18.2, 0.975], ["Fuel Flow", 1226, 1053, 18.2, 0.995], ["GW", 1227, 1082, 18.2, 1.04], ["Fuel Used", 1568, 1053, 18.2, 1.02], ["Fuel REM", 1568, 1082, 18.2, 0.975]]);
		this.bpMode = new G.Texte(p, 1574, 777, 18.2, { e: 0.97, c: S.cyan }); this.selMode = new G.Texte(p, 1544, 1020, 18.2, { a: "middle", e: 0.97, c: S.cyan });
		/* reservoirs : remplis de l'emplanture vers le bout, 146 USG utilisables pour la largeur entiere */
		this.res = [0, 1].map(i => {
			const q = G.el("g", {}, p), x0 = i ? 1646.5 : 1441, s = i ? 1 : -1, v = G.forme(q, "", S.vert);
			G.forme(q, i ? "M1644.2 842.8L1858 855V951.5L1644.2 962.8Z" : "M1442.4 842.8L1229.2 855V951.5L1442.4 962.8Z", null, B, 3.2);
			const xj = i ? 1660 : 1425.7; G.rect(q, xj - 2, 837, 4.2, 15, S.jaune); G.rect(q, xj - 2, 955, 4.2, 15, S.jaune);
			return { v: v, x: x0, s: s, t: new G.Texte(p, i ? 1713.2 : 1298.6, 824.6, 18.2, { e: 0.965, c: S.vert }) };
		});
		G.tableau(p, 1206, 1880, 1540, [1026, 1092]);
		this.val = [[1517.5, 1053], [1513.6, 1082], [1859.6, 1053], [1859.6, 1082]].map(q => new G.Texte(p, q[0], q[1], 18.2, { a: "end", e: 0.985 }));
	}
	maj(m) {
		const S = G.SY, marche = m.etat === 4, coule = marche || !!m.pompe;
		/* demarreur et allumage : verts en marche */
		[m.starter, m.allumage].forEach((v, i) => { if (this.neuf("pas" + i, !!v)) { const c = v ? S.vert : S.blanc; this.pas[i].c.setAttribute("stroke", c); this.pas[i].t.couleur(c); this.pas[i].t.n.setAttribute("stroke", c); } });
		/* prelevement d'air : P3 seulement quand le P2.5 ne suffit pas (p828) */
		const air = marche && !!m.bleed, p3 = air && !!m.p3;
		this.vP3.etat(p3 ? 1 : 2, p3 ? S.vert : S.blanc); this.vPr.etat(air ? 1 : 2, air ? S.vert : S.blanc);        /* blanche sur la capture, moteur coupe, avec PRESSU OFF au CAS */
		this.p3a.couleur(p3 ? S.vert : S.blanc); this.p3b.couleur(p3 ? S.vert : S.blanc); this.p25.couleur(air && !p3 ? S.vert : S.blanc); this.pr1.couleur(air ? S.vert : S.blanc); this.pr2.couleur(air ? S.vert : S.blanc);
		/* entree d'air et separateur : cyan pendant la course, vert a fond (40 s, p760) */
		const pos = m.sepPos || 0, cs = m.casSep === 2 ? S.jaune : pos >= 99 ? S.vert : m.sep ? S.cyan : S.blanc;
		this.vSep.etat(m.sep || pos > 1 ? 1 : 0, cs); this.sepG.couleur(cs); this.sepD.couleur(cs); this.entree.couleur(marche ? S.vert : S.blanc);
		/* carburant */
		const r = m.reservoir; this.haut.couleur(coule && r ? S.vert : S.blanc); this.cotes[0].couleur(coule && r === 1 ? S.vert : S.blanc); this.cotes[1].couleur(coule && r === 2 ? S.vert : S.blanc);
		this.vBp.etat(1, m.pompe ? S.vert : S.blanc); this.vSel.etat(r === 1 ? 3 : r === 2 ? 4 : 0, r ? S.cyan : S.blanc);
		this.bpMode.mettre(m.pompeMode || ""); this.selMode.mettre(m.selMode || "");
		[m.carbG, m.carbD].forEach((q, i) => {
			const z = this.res[i], perdue = (m.sansMesure >> (2 + i)) & 1, l = perdue ? 0 : Math.round(G.borner(q, 0, 146) / 146 * 212.5 * 2) / 2, bas = q <= 9;
			if (this.neuf("res" + i, l)) { const x = z.x + z.s * l, d = 0.0571 * l; z.v.setAttribute("d", l < 0.5 ? "" : "M" + z.x + " 843.4L" + x + " " + (843.4 + d) + "V" + (962.4 - d * 0.93) + "L" + z.x + " 962.4Z"); }
			z.t.mettre(perdue ? "\u2013\u2013\u2013 USG" : Math.round(q) + " USG").couleur(perdue ? S.blanc : bas ? S.jaune : S.vert); if (this.neuf("coul" + i, bas)) { z.v.setAttribute("fill", bas ? S.jaune : S.vert); }
		});
		this.val[0].mettre((m.sansMesure & 2 ? "\u2013\u2013\u2013" : Math.round(m.gph)) + " USG\\h"); this.val[1].mettre(m.gwKg ? Math.round(m.gwKg) + " KG" : "\u2013\u2013\u2013\u2013 KG");
		this.val[2].mettre(Math.round(m.fuelUsed || 0) + " USG"); this.val[3].mettre((m.sansMesure & 12 ? "\u2013\u2013\u2013" : Math.floor(m.carbG + m.carbD)) + " USG");
	}
};

/* ==================== electricite : figure 7.9.1, p793 ; barres mortes en rouge, relie en vert ==================== */
G.SynElec = class extends G.Syn {
	dessin(p) {
		const S = G.SY, B = S.blanc, X = this.X = [110, 262, 414, 566];
		G.panneau(p, 27, 40, 688, 716, "", "", 0, 0); G.panneau(p, 27, 780, 688, 316, "", "", 0, 0);
		G.fixes(p, [["Electrical power system", 688, 68, 18.2, 0.985, B, "end"], ["Voltage", 688, 808, 18.2, 0.985, B, "end"]]);
		/* sources */
		this.fil = X.map((x, i) => [new G.Tuyau(p, "M" + x + " " + (i === 2 ? 152 : 172) + "V" + (i === 1 || i === 3 ? 206 : 278.5)), new G.Tuyau(p, "M" + x + " " + (i === 1 || i === 3 ? 240 : 270) + "V278.5"), new G.Tuyau(p, "M" + x + " 321.5V372")]);
		this.src = X.map((x, i) => {
			let f;
			if (i < 2) { G.rect(p, x - 8, 80, 16, 9, "none", { stroke: B, "stroke-width": 2 }); G.rect(p, x - 8, 163, 16, 9, "none", { stroke: B, "stroke-width": 2 }); f = G.el("circle", { cx: x, cy: 126, r: 38, fill: S.moteur, stroke: B, "stroke-width": 2.4 }, p); }
			else if (i === 2) { f = G.rect(p, x - 40, 104, 80, 46, S.moteur, { rx: 23, stroke: B, "stroke-width": 2.4 }); }
			else { G.rect(p, x - 26, 86, 13, 9, B); G.rect(p, x + 13, 86, 13, 9, B); f = G.rect(p, x - 42, 95, 84, 62, S.moteur, { stroke: B, "stroke-width": 2.4 }); this.batPied = new G.Tuyau(p, "M" + x + " 158V206"); }
			return { f: f, t: new G.Texte(p, x, i === 3 ? 133 : 133, 19.4, { a: "middle", e: 0.985, s: ["ST-BY", "MAIN", "GPU", "BATT"][i] }) };
		});
		/* amperes de la generatrice et de la batterie */
		this.amp = [1, 3].map(i => { const f = G.rect(p, X[i] - 41, 206, 82, 34, "#000000", { stroke: B, "stroke-width": 2.2 }); return { f: f, t: new G.Texte(p, X[i] + 34, 230.4, 20, { a: "end", e: 0.95, c: S.vert }) }; });
		this.cont = X.map(x => new G.Vanne(p, x, 300, true)); ["STBLC", "GLC", "EPLC", "BATC"].forEach((t, i) => new G.Texte(p, X[i] + 29, 307, 14.5, { s: t, e: 0.93, c: "#b4b4b4" }));
		/* barre principale */
		this.barre = G.rect(p, 60, 372, 556, 40, S.moteur, { stroke: B, "stroke-width": 2.6 }); this.barT = new G.Texte(p, 338, 398.6, 19, { a: "middle", e: 0.985 });
		/* barres 1 a 5 : fusibles, puis etiquettes */
		const XB = [88, 168, 248, 328, 408], bus = (x, y, t, l) => { const f = G.rect(p, x - l / 2, y, l, 33, S.moteur, { stroke: B, "stroke-width": 2.2 }); return { f: f, t: new G.Texte(p, x, y + 23, 17.4, { a: "middle", e: 0.95, s: t }) }; };
		this.b = XB.map((x, i) => { const y = i % 2 ? 540 : 604, f = new G.Tuyau(p, "M" + x + " 412V438M" + x + " 470V" + y), o = G.rect(p, x - 8, 438, 16, 32, "none", { stroke: B, "stroke-width": 2 }); return { w: f, o: o, e: bus(x, y, "BUS " + (i + 1), 74) }; });
		/* barres essentielles : inverseur ESS BUS TIE ; barre de batterie : directe, apres la barre de coupure */
		this.essN = new G.Tuyau(p, "M488 412V438M488 470V560"); this.essNo = G.rect(p, 480, 438, 16, 32, "none", { stroke: B, "stroke-width": 2 });
		this.dir = new G.Tuyau(p, "M566 188H664V438M664 470V508"); this.diro = G.rect(p, 656, 438, 16, 32, "none", { stroke: B, "stroke-width": 2 }); G.el("circle", { cx: 566, cy: 188, r: 4, fill: B }, p);
		this.crash = new G.Tuyau(p, ""); this.batB = new G.Tuyau(p, "M664 540V660"); this.essE = new G.Tuyau(p, "M664 572H552"); this.tie = new G.Tuyau(p, "", 3); this.ess = new G.Tuyau(p, "M520 604V636M470 660V636H566V660");
		[[488, 564], [552, 572], [520, 600], [664, 512], [664, 536]].forEach(c => G.el("circle", { cx: c[0], cy: c[1], r: 4.4, fill: S.fond, stroke: B, "stroke-width": 2 }, p));
		new G.Texte(p, 446, 594, 13.6, { a: "middle", s: "NORM", e: 0.95, c: "#b4b4b4" }); new G.Texte(p, 590, 594, 13.6, { a: "middle", s: "EMER", e: 0.95, c: "#b4b4b4" });
		this.e = [bus(470, 660, "ESS 1", 78), bus(566, 660, "ESS 2", 78), bus(662, 660, "BATT", 78)]; G.fixes(p, [["BUS", 470, 717, 15.6, 0.95, B, "middle"], ["BUS", 566, 717, 15.6, 0.95, B, "middle"], ["BUS", 662, 717, 15.6, 0.95, B, "middle"]]);
		/* voltmetres : meme echelle que la bande (14 a 33 V, rouge sous 22 et au-dela de 30, vert des 26) */
		this.cad = [["MAIN BUS", 155], ["ESS BUS", 371], ["BATT BUS", 587]].map(q => {
			const cx = q[1], cy = 960, a = v => -120 + (v - 14) * 240 / 19, g = G.el("g", {}, p);
			[[14, 22, S.rouge], [22, 26, S.jaune], [26, 30, S.vert], [30, 33, S.rouge]].forEach(z => G.forme(g, G.arc(cx, cy, 78, a(z[0]), a(z[1])), null, z[2], 11)); G.forme(g, G.arc(cx, cy, 85, -120, 120), null, B, 1.6);
			new G.Texte(g, cx, 868, 18.2, { a: "middle", e: 0.985, s: q[0] });
			const n = new G.Groupe(g); G.forme(n.n, "M" + cx + " " + (cy - 71) + "l9.5 30h-19Z", B, G.C.noir, 1);
			return { a: a, cx: cx, cy: cy, n: n, v: new G.Valeur(g, [cx - 42, cy + 6, 84, 32], cx, cy + 30.5, 25, { a: "middle", e: 0.95 }) };
		});
		this.note = new G.Texte(p, 371, 1078, 16.6, { a: "middle", e: 0.985, c: "#b4b4b4" });
	}
	maj(m) {
		const S = G.SY, gris = S.gris, on = [!!m.genSec, !!m.genPri, !!m.gpuOn, !!m.batOn], pret = [marche(m) && m.genSel === 2, marche(m), !!m.gpuPrise, m.vBatt > 5], barre = m.vMain > 5;
		function marche(q) { return q.etat === 4; }
		for (let i = 0; i < 4; i++) {
			const c = on[i] ? S.vert : pret[i] ? S.blanc : gris;
			if (this.neuf("s" + i, c)) { this.src[i].f.setAttribute("stroke", c); this.src[i].t.couleur(on[i] ? S.vert : c); }
			this.fil[i][0].couleur(c); this.fil[i][1].couleur(c); this.fil[i][2].couleur(on[i] ? S.vert : gris); this.cont[i].etat(on[i] ? 1 : 2, c);
		}
		this.batPied.couleur(on[3] ? S.vert : pret[3] ? S.blanc : gris);
		[m.genA, m.battA].forEach((v, i) => { const e = i && v > 50 ? S.jaune : S.vert, vu = i ? pret[3] : pret[1]; this.amp[i].t.mettre(vu ? Math.round(v).toString().replace("-", "\u2212") + " A" : "\u2013\u2013\u2013 A").couleur(vu ? e : gris); });
		if (this.neuf("barre", barre)) { this.barre.setAttribute("stroke", barre ? S.vert : S.rouge); this.barT.couleur(barre ? S.blanc : S.rouge); }
		this.barT.mettre("MAIN BUS");
		const mort = (e, v, cle) => { if (this.neuf(cle, v)) { e.f.setAttribute("fill", v ? S.moteur : S.rouge); e.f.setAttribute("stroke", v ? S.vert : S.blanc); } };
		for (let i = 0; i < 5; i++) { const v = (m.vBus ? m.vBus[i] : m.vMain) > 5; this.b[i].w.couleur(v ? S.vert : gris); if (this.neuf("f" + i, v)) { this.b[i].o.setAttribute("stroke", v ? S.vert : gris); } mort(this.b[i].e, v, "b" + i); }
		const emer = !!m.essTie, cr = !m.coupure, bt = m.vBattBus > 5, e1 = m.vEss1 > 5, e2 = m.vEss2 > 5, dir = pret[3];
		this.essN.couleur(barre ? S.vert : gris); if (this.neuf("en", barre)) { this.essNo.setAttribute("stroke", barre ? S.vert : gris); }
		this.dir.couleur(dir ? S.vert : gris); if (this.neuf("di", dir)) { this.diro.setAttribute("stroke", dir ? S.vert : gris); }
		if (this.neuf("cr", cr)) { this.crash.n.setAttribute("d", cr ? "M664 512V536" : "M664 536L640 514"); } this.crash.couleur(cr && dir ? S.vert : S.rouge);
		this.batB.couleur(bt ? S.vert : gris); this.essE.couleur(bt ? S.vert : gris);
		if (this.neuf("tie", emer)) { this.tie.n.setAttribute("d", emer ? "M520 600L552 572" : "M520 600L488 564"); } this.tie.couleur(emer ? S.cyan : e1 || e2 ? S.vert : gris); this.ess.couleur(e1 || e2 ? S.vert : gris);
		mort(this.e[0], e1, "e1"); mort(this.e[1], e2, "e2"); mort(this.e[2], bt, "e3");
		[m.vMain, Math.max(m.vEss1, m.vEss2), m.vBattBus].forEach((v, i) => { const c = this.cad[i], e = v < 22 || v > 30 ? 3 : v < 26 ? 2 : 0; c.n.tour(c.a(G.borner(v, 14, 33)), c.cx, c.cy); c.v.maj(v.toFixed(1) + " V", e); });
		this.note.mettre(emer ? "ESS BUS TIE on EMER: essential buses on battery" : "");
	}
};

/* ================ 31_synoptiques_avion ================ */
/* 31_synoptiques_avion.js : pages Avion et Air et degivrage */
/* contour de notre avion vu de dessus, en metres : x vers l'aile gauche, z vers l'avant depuis le plan de l'helice ; tire de nos modeles par outils/silhouette_js.py */
G.PLAN = {
	corps: [[0.25, -0.1], [0.36, -0.34], [0.44, -0.6], [0.513, -0.867], [0.582, -1.148], [0.643, -1.623], [0.662, -3.18], [0.662, -4.99], [0.652, -5.442], [0.622, -6.028], [0.503, -7.112], [0.36, -8.1], [0.235, -9], [0.14, -9.6], [0.07, -10.05], [0, -10.25]],
	cone: [[0, 0.574], [0.058, 0.512], [0.152, 0.312], [0.213, 0.123], [0.25, -0.1]],
	echap: [[0.4, -0.38], [0.577, -0.398], [0.68, -0.52], [0.707, -0.617], [0.62, -0.7], [0.6, -0.86], [0.51, -0.86]],
	aile: [[0.662, -3.185], [2.293, -3.278], [6.078, -3.388], [6.137, -3.438], [6.227, -3.622], [6.412, -4.498], [6.412, -4.66], [6.34, -4.6], [6.217, -4.518], [5.08, -4.6], [0.86, -4.985], [0.662, -4.95]],
	radar: [[4.35, -3.33], [4.377, -3.077], [4.428, -2.938], [4.488, -2.883], [4.542, -2.877], [4.618, -2.938], [4.668, -3.082], [4.69, -3.335]],
	emp: [[0.235, -8.975], [2.438, -9.082], [2.477, -9.128], [2.492, -9.222], [2.492, -9.75], [2.41, -9.885], [1.67, -9.905], [0.095, -9.965]],
	articul: [[0.95, -4.36], [5.1, -4.18], [6.09, -4.14]]
};
G.SynAvion = class extends G.Syn {
	dessin(p) {
		const S = G.SY, B = S.blanc, s = 53, cx = 371.25, cy = 118, P = G.PLAN;
		const c = (L, m, f) => (f ? "M" : "") + L.map(q => (cx - m * q[0] * s).toFixed(1) + " " + (cy - q[1] * s).toFixed(1)).join("L"), Z = (L, m) => c(L, m, 1) + "Z";
		const X = x => cx - x * s, Y = z => cy - z * s;
		/* helice : cinq pales vues par la tranche */
		this.hel = [1, -1].map(m => G.forme(p, "M" + X(m * 0.22) + " " + Y(0.09) + "L" + X(m * 0.95) + " " + Y(0.065) + "L" + X(m * 1.16) + " " + Y(0.03) + "L" + X(m * 0.95) + " " + Y(-0.005) + "L" + X(m * 0.22) + " " + Y(0) + "Z", S.moteur, B, 2));
		[1, -1].forEach(m => { G.forme(p, Z(P.aile, m), S.moteur, B, 2.2, { "stroke-linejoin": "round" }); G.forme(p, Z(P.emp, m), S.moteur, B, 2.2, { "stroke-linejoin": "round" }); G.forme(p, c(P.articul, m, 1), null, S.bord, 1.4); G.forme(p, Z(P.echap, m), S.moteur, B, 2); });
		G.forme(p, Z(P.radar, 1), S.moteur, B, 2.2, { "stroke-linejoin": "round" });
		G.forme(p, c(P.corps, 1, 1) + "L" + c(P.corps.slice().reverse(), -1) + "Z", S.moteur, B, 2.4, { "stroke-linejoin": "round" });
		G.forme(p, c(P.cone.slice().reverse(), 1, 1) + "L" + c(P.cone, -1) + "Z", S.moteur, B, 2.2, { "stroke-linejoin": "round" });
		G.forme(p, "M" + X(0) + " " + Y(-7.3) + "L" + X(0.062) + " " + Y(-8.6) + "V" + Y(-10.2) + "L" + X(0) + " " + Y(-10.3) + "L" + X(-0.062) + " " + Y(-10.2) + "V" + Y(-8.6) + "Z", S.moteur, B, 1.8);
		/* boudins de degivrage : bords d'attaque des ailes et de l'empennage (p858) */
		this.boud = [1, -1].map(m => [G.forme(p, c([[1.1, -3.215], [2.293, -3.278], [4.28, -3.33]], m, 1), null, "none", 6), G.forme(p, c([[4.75, -3.35], [6.05, -3.388]], m, 1), null, "none", 6), G.forme(p, c([[0.4, -8.983], [2.43, -9.082]], m, 1), null, "none", 6)]);
		/* pare-brise : deux vitres (p866), sur la moitie avant du poste */
		this.pb = [1, -1].map(m => G.forme(p, Z([[0.025, -2.44], [0.27, -2.5], [0.47, -2.72], [0.585, -3.12], [0.36, -3.2], [0.025, -3.16]], m), "none", B, 2.2, { "stroke-linejoin": "round" }));
		/* sondes : pitots sous les deux ailes, palette de decrochage a droite, comme sur la page du 930 */
		this.pit = [1, -1].map(m => { const x = X(m * 3.35), y = Y(-3.3); return G.forme(p, "M" + (x - 3.4) + " " + y + "V" + (y - 17) + "L" + x + " " + (y - 28) + "L" + (x + 3.4) + " " + (y - 17) + "V" + y + "Z", S.moteur, B, 2); });
		this.pal = G.rect(p, X(-4.15) - 5, Y(-3.32) - 10, 10, 10, S.moteur, { stroke: B, "stroke-width": 2 });
		this.sep = [G.forme(p, "M" + X(0.3) + " " + Y(-0.95) + "H" + X(-0.3) + "V" + Y(-1.25) + "H" + X(0.3) + "Z", S.moteur, B, 1.8)];
		/* portes : cotes de notre modele */
		const porte = (x1, x2, z1, z2) => G.forme(p, "M" + X(x1) + " " + Y(z1) + "L" + X(x2) + " " + Y(z1) + "V" + Y(z2) + "L" + X(x1) + " " + Y(z2) + "Z", S.moteur, B, 2.2, { "stroke-linejoin": "round" });
		this.por = [porte(0.655, 0.4, -4.974, -6.05), porte(0.662, 0.42, -2.87, -3.72), porte(0.655, 0.42, -1.92, -2.32), porte(-0.662, -0.4, -4.35, -4.92), porte(0.64, 0.5, -1.62, -1.79)];
		/* renvois */
		G.fixes(p, [["PROP", X(-1.35), Y(0.02) + 6, 16, 0.95], ["PITOT L", X(3.35), Y(-2.5), 16, 0.95, B, "middle"], ["PITOT R", X(-3.35), Y(-2.5), 16, 0.95, B, "middle"], ["STALL", X(-4.75), Y(-2.95), 16, 0.95, B, "middle"], ["RADAR", X(4.6), Y(-2.65), 13.6, 0.95, "#b4b4b4", "middle"]]);
		this.nomP = [["CABIN DOOR", -5.55, 1], ["PILOT DOOR", -3.02, 1], ["CARGO DOOR", -2.14, 1], ["EMER EXIT", -2.6, -1], ["GPU DOOR", -1.7, 1]].map(q => new G.Texte(p, X(q[2] * (q[0] === "EMER EXIT" ? 0.8 : 0.8)), Y(q[0] === "EMER EXIT" ? -2.62 : q[1]) + 5.5, 16, { a: q[2] > 0 ? "end" : "start", e: 0.95, s: q[0], c: S.rouge }));
		/* tableau : degivrage et portes */
		G.panneau(p, 27, 742, 688, 354, "", "", 0, 0); G.fixes(p, [["Ice protection", 50, 772, 18.2, 0.985], ["Doors", 420, 772, 18.2, 0.985]]); G.tableau(p, 31, 711, 390, [784, 1040]);
		const L = ["AIRFRAME", "PROP", "WINDSHIELD", "PITOT L", "PITOT R & STALL", "INERT SEP"], D = ["Cabin", "Pilot", "Front cargo", "Emergency exit", "GPU"];
		this.et = L.map((t, i) => { const y = 822 + 40 * i; new G.Texte(p, 50, y, 18.2, { s: t, e: 0.985 }); return new G.Texte(p, 372, y, 18.2, { a: "end", e: 0.985 }); });
		this.ed = D.map((t, i) => { const y = 822 + 40 * i; new G.Texte(p, 420, y, 18.2, { s: t, e: 0.985 }); return new G.Texte(p, 692, y, 18.2, { a: "end", e: 0.985 }); });
		this.bas = new G.Texte(p, 50, 1074, 18.2, { e: 0.985 }); this.basD = new G.Texte(p, 692, 1074, 18.2, { a: "end", e: 0.985 });
	}
	maj(m) {
		const S = G.SY, c = (on, panne, choisi) => panne ? S.jaune : on ? S.vert : choisi ? S.cyan : S.blanc, t = (on, panne) => panne ? "FAIL" : on ? "ON" : "OFF";
		const bo = c(m.boudins, m.casBoudins === 2), he = c(m.helDegiv, m.casHelice === 2), pb = c(m.pareBrise, 0), pg = m.pitotG ? S.vert : m.casPitotFroid & 1 ? S.jaune : S.blanc, pd = m.pitotD ? S.vert : m.casPitotFroid & 2 ? S.jaune : S.blanc, pa = m.palette ? S.vert : m.casPalette === 2 ? S.jaune : S.blanc;
		const se = m.casSep === 2 ? S.jaune : m.sepPos >= 99 ? S.vert : m.sep || m.sepPos > 1 ? S.cyan : S.blanc;
		if (this.neuf("he", he)) { this.hel.forEach(e => e.setAttribute("stroke", he)); }
		/* boudins : cycle de 67 s, deux impulsions (p858) ; pleins pendant leur impulsion */
		const T = m.boudinsT || 0, imp = m.boudins ? (T < 6 ? 1 : T >= 33 && T < 39 ? 2 : 0) : 0;
		if (this.neuf("bo", bo + imp)) { this.boud.forEach(q => q.forEach((e, i) => { const gonfle = imp === (i === 1 || i === 2 ? 1 : 2); e.setAttribute("stroke", bo === S.blanc ? "none" : bo); e.setAttribute("stroke-width", gonfle ? 9 : 4); })); }
		if (this.neuf("pb", pb)) { this.pb.forEach(e => e.setAttribute("stroke", pb)); }
		if (this.neuf("pi", pg + pd + pa)) { this.pit[0].setAttribute("stroke", pg); this.pit[1].setAttribute("stroke", pd); this.pal.setAttribute("stroke", pa); }
		if (this.neuf("se", se)) { this.sep[0].setAttribute("stroke", se); }
		const V = [[t(m.boudins, m.casBoudins === 2), bo], [t(m.helDegiv, m.casHelice === 2), he], [t(m.pareBrise, 0), pb], [t(m.pitotG, m.casPitotFroid & 1 && m.pitotSel), pg], [t(m.pitotD, m.casPitotFroid & 2 && m.pitotSel), pd], [m.casSep === 2 ? "FAIL" : m.sepPos >= 99 ? "ON" : m.sep || m.sepPos > 1 ? "IN TRANSIT" : "OFF", se]];
		V.forEach((v, i) => this.et[i].mettre(v[0]).couleur(v[1]));
		(m.portes || [0, 0, 0, 0, 0]).forEach((v, i) => {
			const o = v > 0.02, r = o ? (i === 0 || i === 1 || i === 3 ? S.rouge : S.jaune) : S.blanc;
			if (this.neuf("po" + i, o)) { this.por[i].setAttribute("stroke", r); this.por[i].setAttribute("stroke-width", o ? 3.4 : 2.2); this.nomP[i].couleur(r).voir(o); }
			this.ed[i].mettre(o ? "OPEN" : "CLOSED").couleur(o ? r : S.vert);
		});
		this.bas.mettre(m.casGivre === 2 ? "ICE DETECTED" : m.casGivre === 1 ? "NO ICE DETECTED" : "Ice detection").couleur(m.casGivre === 2 ? S.jaune : S.blanc); this.basD.mettre(m.degivMan ? "DE ICE MAN" : "DE ICE AUTO").couleur(S.cyan);
	}
};

/* ==================== air et degivrage : page a nous [E], d'apres les chapitres 7.10 et 7.11 du manuel (p828 a p866) ==================== */
G.SynAir = class extends G.Syn {
	dessin(p) {
		const S = G.SY, B = S.blanc, g = "#b4b4b4", lig = (x, x2, y, t) => { new G.Texte(p, x, y, 18.2, { s: t, e: 0.985 }); return new G.Texte(p, x2, y, 18.2, { a: "end", e: 0.985 }); };
		G.panneau(p, 27, 40, 688, 494, "", "", 0, 0); G.panneau(p, 27, 556, 336, 540, "", "", 0, 0); G.panneau(p, 379, 556, 336, 540, "", "", 0, 0);
		G.fixes(p, [["Bleed and pressurization", 688, 68, 18.2, 0.985, B, "end"], ["Ice protection", 50, 586, 18.2, 0.985], ["Air and oxygen", 402, 586, 18.2, 0.985]]);
		/* moteur -> P2.5 et P3 -> PRESSU -> ECS -> cabine -> sortie */
		this.t1 = new G.Tuyau(p, "M152 184H352"); this.t2 = new G.Tuyau(p, "M152 124H218.5"); this.t3 = new G.Tuyau(p, "M261.5 124H300V184"); this.t4 = new G.Tuyau(p, "M395 184H450"); this.t5 = new G.Tuyau(p, "M500 232V290"); this.t6 = new G.Tuyau(p, "M412 392H271.5"); this.t7 = new G.Tuyau(p, "M228.5 392H60"); this.t8 = new G.Tuyau(p, "M500 494V474.5M500 431.5V452");
		G.rect(p, 60, 96, 92, 118, S.moteur, { stroke: B, "stroke-width": 2.4 }); G.fixes(p, [["ENGINE", 106, 161, 18.2, 0.93, B, "middle"], ["P3", 240, 96, 18.2, 0.96, B, "middle"], ["P2.5", 184, 206, 15, 0.95, g, "middle"], ["PRESSU", 373.5, 155, 18.2, 0.95, B, "middle"], ["DUMP", 250, 363, 18.2, 0.95, B, "middle"]]);
		this.v3 = new G.Vanne(p, 240, 124, false); this.vP = new G.Vanne(p, 373.5, 184, false); this.vD = new G.Vanne(p, 250, 392, false);
		this.ecs = G.rect(p, 450, 136, 196, 96, S.moteur, { rx: 6, stroke: B, "stroke-width": 2.4 }); new G.Texte(p, 548, 166, 18.2, { a: "middle", s: "ECS", e: 0.985 }); this.ecsT = new G.Texte(p, 548, 192, 16, { a: "middle", e: 0.95 }); this.ecsF = new G.Texte(p, 548, 216, 16, { a: "middle", e: 0.95 });
		/* cabine */
		G.forme(p, "M412 290H650Q684 290 684 324V440Q684 474 650 474H446Q412 474 412 440Z", S.moteur, B, 2.4); new G.Texte(p, 548, 316, 18.2, { a: "middle", s: "CABIN", e: 0.985 });
		this.cab = [["ALT", 346], ["RATE", 374], ["DIFF", 402], ["LFE", 430], ["TEMP", 458]].map(q => { new G.Texte(p, 432, q[1], 18.2, { s: q[0], e: 0.95 }); return new G.Texte(p, 668, q[1], 18.2, { a: "end", e: 0.985, c: S.vert }); });
		this.ramV = new G.Texte(p, 60, 470, 18.2, { e: 0.985 }); this.mode = new G.Texte(p, 60, 502, 18.2, { e: 0.985 });
		/* degivrage */
		G.tableau(p, 31, 359, 0, [598]); G.tableau(p, 383, 711, 0, [598]);
		this.dMode = lig(50, 342, 636, "DE ICE"); this.dGiv = lig(50, 342, 670, "Detector");
		this.dB = lig(50, 342, 716, "AIRFRAME"); this.jB = this.jauge(p, 50, 726, 292, 67, [[0, 6], [33, 39]]);
		this.dH = lig(50, 342, 780, "PROP"); this.jH = this.jauge(p, 50, 790, 292, 180, [[0, 90], [90, 180]]);
		this.dP = lig(50, 342, 844, "WINDSHIELD"); this.dPi = lig(50, 342, 884, "PITOT L"); this.dPd = lig(50, 342, 918, "PITOT R"); this.dSt = lig(50, 342, 952, "STALL");
		this.dS = lig(50, 342, 998, "INERT SEP"); this.jS = this.jauge(p, 50, 1008, 292, 100, [[0, 100]]); this.dV = lig(50, 342, 1062, "VACUUM");
		/* air et oxygene */
		this.aSel = lig(402, 692, 636, "Selected"); this.aCab = lig(402, 692, 670, "Cabin"); this.aFan = lig(402, 692, 704, "Fan"); this.aCtl = lig(402, 692, 738, "Control"); this.aDef = lig(402, 692, 772, "Windshield defog");
		G.rect(p, 383, 794, 328, 3, S.bord);
		new G.Texte(p, 402, 830, 18.2, { s: "OXYGEN", e: 0.985 }); this.oP = lig(402, 692, 864, "Bottle"); this.jO = this.jauge(p, 402, 874, 290, 2000, [[0, 2000]]); this.oV = lig(402, 692, 928, "Valve"); this.oC = lig(402, 692, 962, "Crew"); this.oX = lig(402, 692, 996, "Passengers"); this.oM = new G.Texte(p, 402, 1062, 18.2, { e: 0.985 });
	}
	/* petite jauge couchee : cadre, plages, curseur */
	jauge(p, x, y, l, max, Z) {
		const g = G.el("g", {}, p), z = Z.map(q => G.rect(g, x + q[0] / max * l + 1, y + 1, (q[1] - q[0]) / max * l - 2, 12, "#4a4a4b")); G.rect(g, x, y, l, 14, "none", { stroke: G.SY.gris, "stroke-width": 1.4 });
		const c = G.rect(g, x - 1.5, y - 3, 4, 20, G.SY.blanc), plein = G.rect(g, x + 1, y + 1, 0, 12, G.SY.vert);
		return { z: z, c: c, f: plein, x: x, l: l, max: max, Z: Z };
	}
	/* cycle : curseur, plage en cours allumee */
	cycle(j, v, on, cle) {
		const k = on ? Math.round(v / j.max * j.l) : -1; if (!this.neuf(cle, k)) { return; }
		j.c.setAttribute("visibility", on ? "inherit" : "hidden"); if (on) { j.c.setAttribute("x", j.x + k - 1.5); }
		j.Z.forEach((q, i) => j.z[i].setAttribute("fill", on && v >= q[0] && v < q[1] ? G.SY.vert : "#4a4a4b"));
	}
	niveau(j, v, c, cle) { const k = Math.round(G.borner(v / j.max, 0, 1) * (j.l - 2)); if (this.neuf(cle, k + c)) { j.c.setAttribute("visibility", "hidden"); j.f.setAttribute("width", k); j.f.setAttribute("fill", c); } }
	maj(m) {
		const S = G.SY, B = S.blanc, V = S.vert, J = S.jaune, R = S.rouge, C = S.cyan, marche = m.etat === 4, air = marche && !!m.bleed, p3 = air && !!m.p3, moins = s => String(s).replace("-", "\u2212"), etat = (o, v, pb) => o.mettre(pb ? "FAIL" : v ? "ON" : "OFF").couleur(pb ? J : v ? V : B);
		this.t1.couleur(air && !p3 ? V : B); this.t2.couleur(p3 ? V : B); this.t3.couleur(p3 ? V : B); this.v3.etat(p3 ? 1 : 2, p3 ? V : B); this.vP.etat(air ? 1 : 2, air ? V : B); this.t4.couleur(air ? V : B); this.t5.couleur(air ? V : B);
		const dg = m.casEcs === 2; if (this.neuf("ecs", dg ? J : air ? V : B)) { this.ecs.setAttribute("stroke", dg ? J : air ? V : B); }
		this.ecsT.mettre(m.casPressu ? "PRESSU OFF" : dg ? "DEGRADED" : air ? "NORMAL" : "OFF").couleur(m.casPressu ? R : dg ? J : air ? V : B); this.ecsF.mettre("FAN " + (["OFF", "AUTO", "1", "2", "3", "4"][m.fan || 0]));
		this.vD.etat(m.dump ? 1 : 2, m.dump ? R : B); this.t6.couleur(m.dump ? R : B); this.t7.couleur(m.dump ? R : B); this.t8.couleur("none");
		this.cab[0].mettre(moins(G.pas(m.cabAlt, 100)) + " FT").couleur(m.cabAlt > 10000 ? R : V); this.cab[1].mettre(moins(G.pas(m.cabTaux, 10)) + " FPM"); this.cab[2].mettre(Math.max(0, m.cabDiff).toFixed(1) + " PSI").couleur(m.cabDiff > 6.4 ? R : V);
		this.cab[3].mettre((m.lfe === null || m.lfe === undefined ? "\u2013\u2013\u2013\u2013" : m.lfe) + " FT").couleur(m.lfeNom ? S === null ? B : G.C.magenta : C); this.cab[4].mettre(moins(Math.round(m.cabTemp || 0)) + " \u00b0C");
		this.ramV.mettre("RAM AIR " + (m.ramAir ? "OPEN" : "CLOSED")).couleur(m.ramAir ? J : B); this.mode.mettre("CABIN CONTROLLER " + ["OFF", "NORMAL", "BACKUP"][m.cpcs || 0]).couleur(m.cpcs === 1 ? V : m.cpcs === 2 ? J : B);
		this.dMode.mettre(m.degivMan ? "MAN" : "AUTO").couleur(C); this.dGiv.mettre(m.casGivrePanne ? "FAIL" : m.casGivre === 2 ? "ICE" : "NO ICE").couleur(m.casGivrePanne || m.casGivre === 2 ? J : V);
		etat(this.dB, m.boudins, m.casBoudins === 2); this.cycle(this.jB, m.boudinsT || 0, !!m.boudins, "jb"); etat(this.dH, m.helDegiv, m.casHelice === 2); this.cycle(this.jH, m.helDegivT || 0, !!m.helDegiv, "jh");
		this.dP.mettre(m.pareBrise ? "ON  " + Math.round(m.pareBriseT || 0) + " \u00b0C" : "OFF").couleur(m.pareBrise ? V : B); etat(this.dPi, m.pitotG, m.casPitotFroid & 1 && m.pitotSel); etat(this.dPd, m.pitotD, m.casPitotFroid & 2 && m.pitotSel); etat(this.dSt, m.palette, m.casPalette === 2 && m.pitotSel);
		const pos = m.sepPos || 0; this.dS.mettre(m.casSep === 2 ? "FAIL" : pos >= 99 ? "ON" : m.sep || pos > 1 ? "IN TRANSIT" : "OFF").couleur(m.casSep === 2 ? J : pos >= 99 ? V : m.sep || pos > 1 ? C : B); this.niveau(this.jS, pos, m.casSep === 2 ? J : V, "js");
		this.dV.mettre(m.casVide ? "LOW" : "NORMAL").couleur(m.casVide ? J : V);
		this.aSel.mettre(moins(Math.round(m.tempVoulue || 0)) + " \u00b0C").couleur(C); this.aCab.mettre(moins(Math.round(m.cabTemp || 0)) + " \u00b0C").couleur(V); this.aFan.mettre(["OFF", "AUTO", "1", "2", "3", "4"][m.fan || 0]).couleur(C); this.aCtl.mettre(m.cabineCtrl ? "CREW" : "CABIN").couleur(C); etat(this.aDef, m.desembuage, 0);
		const o = m.oxy, oc = o < 217 ? J : V; this.oP.mettre(Math.round(o) + " PSI").couleur(oc); this.niveau(this.jO, o, oc, "jo"); this.oV.mettre(m.oxygene ? "OPEN" : "CLOSED").couleur(m.oxygene ? V : J); this.oC.mettre(m.oxygene ? "AVAILABLE" : "OFF").couleur(m.oxygene ? V : B); this.oX.mettre(m.masques ? "MASKS OUT" : m.oxyPass ? "DEPLOY" : "STOWED").couleur(m.masques || m.oxyPass ? J : B);
		this.oM.mettre(m.casOxy ? "USE OXYGEN MASK" : "").couleur(m.casOxy === 3 ? R : J);
	}
};

/* ================ 49_tables_perf ================ */
/* 49_tables_perf.js : ecrit par outils/tables_perf.py depuis le manuel (5.9 p480-487, 5.14 p567-569), ne pas modifier a la main.
   temps : ecart a l'ISA en degres C ; alt : altitude-pression en pieds ; w : masse en livres ; v : vitesses ; q : couple au lacher des freins ; g : roulage ; d : passage a 50 ft, en pieds */
G.PERF = {"temps":[-35,-20,-10,0,10,20,30,37],"alt":[0,2000,4000,6000,8000],"dec":[{"w":5512,"v":[77,91],"q":[[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100]],"g":[[705,755,800,850,905,960,1020,1075],[750,825,890,945,1005,1085,1155,1205],[825,920,985,1065,1140,1215,1290,1350],[915,1020,1110,1190,1275,1360,1450,1510],[1015,1155,1245,1335,1425,1520,1620,1695]],"d":[[1150,1225,1300,1380,1460,1545,1630,1690],[1225,1345,1435,1520,1610,1705,1800,1865],[1340,1480,1575,1675,1775,1880,1985,2060],[1475,1630,1740,1850,1960,2075,2190,2275],[1625,1800,1920,2040,2160,2285,2415,2505]]},{"w":6579,"v":[85,94],"q":[[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100]],"g":[[1035,1110,1180,1260,1345,1440,1530,1595],[1110,1225,1320,1415,1510,1610,1710,1785],[1220,1365,1475,1580,1685,1800,1930,2010],[1360,1535,1650,1765,1885,2025,2155,2250],[1525,1715,1840,1990,2125,2265,2410,2515]],"d":[[1500,1605,1710,1820,1930,2045,2160,2240],[1605,1770,1895,2010,2135,2260,2390,2480],[1765,1955,2090,2225,2360,2500,2645,2745],[1950,2165,2310,2460,2610,2760,2920,3030],[2155,2390,2550,2715,2880,3045,3220,3340]]},{"w":7394,"v":[90,99],"q":[[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100]],"g":[[1395,1500,1610,1720,1835,1955,2095,2185],[1495,1670,1800,1920,2065,2205,2345,2440],[1665,1865,2020,2165,2310,2465,2620,2730],[1855,2100,2255,2415,2580,2750,2950,3075],[2090,2345,2520,2700,2880,3095,3285,3425]],"d":[[1990,2135,2290,2440,2590,2745,2905,3015],[2130,2375,2545,2700,2870,3040,3215,3335],[2365,2625,2805,2990,3175,3360,3550,3690],[2615,2905,3105,3305,3505,3710,3920,4070],[2890,3210,3430,3645,3865,4090,4320,4485]]},{"w":7615,"v":[90,99],"q":[[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100],[100,100,100,100,100,100,100,100]],"g":[[1450,1575,1675,1805,1925,2055,2180,2275],[1570,1740,1890,2015,2155,2295,2460,2565],[1735,1955,2105,2255,2425,2590,2750,2870],[1950,2185,2370,2540,2715,2890,3075,3205],[2175,2465,2650,2835,3030,3225,3455,3595]],"d":[[2065,2215,2380,2535,2695,2855,3020,3135],[2210,2465,2645,2805,2985,3160,3345,3470],[2455,2730,2915,3110,3300,3495,3695,3840],[2720,3020,3230,3435,3645,3860,4080,4235],[3010,3340,3570,3795,4025,4260,4500,4670]]}],"decSep":[{"w":5512,"v":[77,91],"q":[[100,100,100,100,100,100,89,68],[100,100,100,100,100,100,84,67],[100,100,100,100,100,96,80,65],[100,100,100,100,100,91,75,63],[100,100,100,100,97,86,71,61]],"g":[[705,755,800,850,905,960,1080,1415],[750,825,890,945,1005,1085,1235,1595],[825,920,985,1065,1140,1230,1430,1780],[915,1020,1110,1190,1275,1410,1675,2025],[1015,1155,1245,1335,1440,1640,1960,2290]],"d":[[1150,1225,1300,1380,1460,1545,1710,2160],[1225,1345,1435,1520,1610,1705,1935,2400],[1340,1480,1575,1675,1775,1900,2205,2670],[1475,1630,1740,1850,1960,2160,2530,3000],[1625,1800,1920,2040,2180,2460,2940,3385]]},{"w":6579,"v":[85,94],"q":[[100,100,100,100,100,100,89,68],[100,100,100,100,100,100,84,67],[100,100,100,100,100,96,80,65],[100,100,100,100,100,91,75,63],[100,100,100,100,97,86,71,61]],"g":[[1035,1110,1180,1260,1345,1440,1605,2105],[1110,1225,1320,1415,1510,1610,1850,2370],[1220,1365,1475,1580,1685,1820,2145,2675],[1360,1535,1650,1765,1885,2110,2505,3045],[1525,1715,1840,1990,2145,2445,2965,3490]],"d":[[1500,1605,1710,1820,1930,2045,2275,2905],[1605,1770,1895,2010,2135,2260,2590,3250],[1765,1955,2090,2225,2360,2535,2970,3640],[1950,2165,2310,2460,2610,2890,3435,4115],[2155,2390,2550,2715,2905,3305,4020,4685]]},{"w":7394,"v":[90,99],"q":[[100,100,100,100,100,100,89,68],[100,100,100,100,100,100,84,67],[100,100,100,100,100,96,80,65],[100,100,100,100,100,91,75,63],[100,100,100,100,97,86,71,61]],"g":[[1395,1500,1610,1720,1835,1955,2205,2935],[1495,1670,1800,1920,2065,2205,2560,3330],[1665,1865,2020,2165,2310,2495,2985,3790],[1855,2100,2255,2415,2580,2900,3540,4360],[2090,2345,2520,2700,2935,3375,4230,5050]],"d":[[1990,2135,2290,2440,2590,2745,3085,3995],[2130,2375,2545,2700,2870,3040,3540,4505],[2365,2625,2805,2990,3175,3410,4090,5100],[2615,2905,3105,3305,3505,3915,4770,5835],[2890,3210,3430,3645,3905,4505,5645,6730]]},{"w":7615,"v":[90,99],"q":[[100,100,100,100,100,100,89,68],[100,100,100,100,100,100,84,67],[100,100,100,100,100,96,80,65],[100,100,100,100,100,91,75,63],[100,100,100,100,97,86,71,61]],"g":[[1450,1575,1675,1805,1925,2055,2320,3085],[1570,1740,1890,2015,2155,2295,2690,3500],[1735,1955,2105,2255,2425,2620,3140,3990],[1950,2185,2370,2540,2715,3050,3730,4595],[2175,2465,2650,2835,3060,3550,4455,5375]],"d":[[2065,2215,2380,2535,2695,2855,3210,4170],[2210,2465,2645,2805,2985,3160,3685,4705],[2455,2730,2915,3110,3300,3545,4265,5335],[2720,3020,3230,3435,3645,4080,4985,6115],[3010,3340,3570,3795,4065,4700,5905,7070]]}],"att":[{"w":5071,"v":[80,60],"q":null,"g":[[885,950,1000,1030,1080,1115,1180,1230],[950,1030,1065,1115,1150,1200,1245,1310],[1000,1080,1150,1200,1230,1280,1345,1395],[1080,1180,1230,1280,1345,1395,1445,1510],[1180,1245,1310,1360,1445,1510,1560,1610]],"d":[[1900,2000,2070,2135,2200,2300,2360,2430],[2000,2100,2200,2265,2330,2430,2495,2560],[2100,2230,2330,2395,2460,2560,2655,2755],[2230,2360,2460,2525,2645,2720,2820,2920],[2360,2490,2590,2690,2790,2885,2985,3085]]},{"w":6250,"v":[80,65],"q":null,"g":[[1050,1115,1180,1215,1280,1310,1380,1445],[1115,1215,1245,1310,1345,1410,1475,1540],[1180,1280,1345,1410,1445,1510,1575,1640],[1280,1380,1445,1510,1575,1640,1705,1770],[1380,1475,1540,1610,1705,1770,1835,1900]],"d":[[1900,2000,2070,2135,2200,2300,2360,2430],[2000,2100,2200,2265,2330,2430,2495,2560],[2100,2230,2330,2395,2460,2560,2655,2755],[2230,2360,2460,2525,2645,2720,2820,2920],[2360,2490,2590,2690,2790,2885,2985,3085]]},{"w":7110,"v":[85,78],"q":null,"g":[[1575,1675,1740,1840,1905,2000,2070,2135],[1675,1805,1870,1970,2070,2135,2230,2300],[1805,1940,2035,2135,2230,2330,2430,2495],[1940,2100,2200,2300,2395,2530,2625,2690],[2100,2265,2360,2495,2590,2725,2855,2920]],"d":[[2135,2265,2330,2430,2530,2625,2690,2790],[2265,2395,2495,2590,2690,2790,2890,2955],[2395,2560,2660,2790,2890,2985,3085,3185],[2560,2725,2855,2955,3050,3215,3315,3380],[2725,2920,3020,3180,3280,3410,3570,3640]]}]};

/* ================ 50_perf ================ */
/* 50_perf.js : distances de decollage et d'atterrissage, d'apres les tables du manuel (49_tables_perf.js).
   Le manuel ne donne que : piste dure, seche et horizontale ; masses de 5 512 a 7 615 lb au decollage, de 5 071 a 7 110 lb a l'atterrissage ;
   altitude-pression de 0 a 8 000 ft ; ISA - 35 a ISA + 37. Entre les cases : interpolation droite. Hors des tables : bord de la table, et depassement signale. */
G.perf = (function () {
	const P = G.PERF, KT = 10, TERRE = { hard: 1, wet: 1.15, hardGrass: 1.07, shortGrass: 1.10, highGrass: 1.25, slippery: 1.30 };        /* p478 et p566 */
	const isa = alt => 15 - 1.98 * alt / 1000;
	/* place de v dans la liste croissante T : [indice, fraction], serre aux bords */
	const place = (T, v) => { v = G.borner(v, T[0], T[T.length - 1]); let i = 0; while (i < T.length - 2 && v > T[i + 1]) { i++; } return [i, (v - T[i]) / (T[i + 1] - T[i])]; };
	const carre = (M, a, t) => { const x = a[0], y = t[0], f = a[1], g = t[1]; return (M[x][y] * (1 - g) + M[x][y + 1] * g) * (1 - f) + (M[x + 1][y] * (1 - g) + M[x + 1][y + 1] * g) * f; };
	/* lit la grandeur c ("g" roulage, "d" passage a 50 ft, "q" couple) dans un jeu de tables rangees par masse */
	const lit = (J, c, masse, alt, ecart) => { const a = place(P.alt, alt), t = place(P.temps, ecart), w = place(J.map(x => x.w), masse); return carre(J[w[0]][c], a, t) * (1 - w[1]) + carre(J[w[0] + 1][c], a, t) * w[1]; };
	/* vent : - 10 % par 10 kt de face, + 30 % par 10 kt dans le dos (p478, p566) */
	const vent = face => face >= 0 ? Math.max(0.5, 1 - 0.1 * face / KT) : 1 + 0.3 * -face / KT;
	const VR = [[5136, 75], [5512, 77], [5844, 80], [6140, 82], [6289, 83], [6588, 85], [7394, 90]], VREF = [[6250, 80], [7110, 85]];       /* p479 ; p567 a p569 */
	/* plus grande masse dont la distance tient dans la piste */
	const masseMax = (calc, longueur, bas, haut) => { if (!(longueur > 0)) { return -1; } if (calc(haut) <= longueur) { return haut; } if (calc(bas) > longueur) { return -1; } let a = bas, b = haut; for (let i = 0; i < 24; i++) { const c = (a + b) / 2; if (calc(c) <= longueur) { a = c; } else { b = c; } } return Math.floor(a / 5) * 5; };
	return {
		isa: isa, vr: m => Math.round(G.table(VR, m)), vref: m => Math.round(G.table(VREF, m)), v50: m => Math.round(G.table(P.dec.map(x => [x.w, x.v[1]]), m)), surfaces: TERRE,
		/* o = { masse lb, alt ft, temp C, face kt, surface, sep, longueur ft, facteur } */
		decollage(o) {
			const e = o.temp - isa(o.alt), J = o.sep ? P.decSep : P.dec, k = vent(o.face || 0) * (TERRE[o.surface] || 1) * (o.facteur || 1), d = m => lit(J, "d", m, o.alt, e) * k;
			return { ecart: e, roulage: Math.round(lit(J, "g", o.masse, o.alt, e) * k), distance: Math.round(d(o.masse)), couple: Math.round(lit(J, "q", o.masse, o.alt, e)), vr: this.vr(o.masse), v50: this.v50(o.masse), masseMax: masseMax(d, o.longueur, P.dec[0].w, 7615) };
		},
		atterrissage(o) {
			const e = o.temp - isa(o.alt), k = vent(o.face || 0) * (TERRE[o.surface] || 1) * (o.facteur || 1), d = m => lit(P.att, "d", m, o.alt, e) * k;
			return { ecart: e, roulage: Math.round(lit(P.att, "g", o.masse, o.alt, e) * k), distance: Math.round(d(o.masse)), vref: this.vref(o.masse), masseMax: masseMax(d, o.longueur, P.att[0].w, 7110) };
		}
	};
})();
/* module de calcul attendu par le G3000 : getToldModule() du greffon de l'ecran central. Les pages \u00ab Takeoff Data \u00bb et \u00ab Landing Data \u00bb sont celles de la base */
G.moduleTold = function (sdk) {
	const U = sdk.UnitType, D = { L: 1, W: 2, Pb: 4, Ph: 8, Tb: 16, Th: 32, F: 64, Q: 128, X: 256 }, RAD = Math.PI / 180, val = (u, k) => { const v = u.asUnit(k); return isFinite(v) ? v : NaN; };
	const commun = (p, out) => {
		const o = { masse: val(p.weight, U.POUND), alt: val(p.pressureAltitude, U.FOOT), temp: val(p.temperature, U.CELSIUS), longueur: val(p.runwayLength, U.FOOT), surface: p.runwaySurface === "Wet" ? "wet" : "hard", sep: !!p.antiIceOn, facteur: p.factor || 1 }, a = (p.windDirection - p.runwayHeading) * RAD, w = val(p.windSpeed, U.KNOT) || 0;
		o.face = isFinite(a) ? w * Math.cos(a) : 0;
		out.runwayLengthAvailable = o.longueur; out.weight = o.masse; out.pressure = val(p.pressure, U.HPA); out.pressureAltitude = o.alt; out.temperature = o.temp; out.headwind = o.face; out.crosswind = isFinite(a) ? -w * Math.sin(a) : 0; out.flaps = p.flaps;
		out.minPressureAltitude = -1000; out.maxPressureAltitude = 8000; out.minTemperature = -40; out.maxTemperature = Math.round(G.perf.isa(o.alt) + 37); out.maxHeadwind = undefined; out.maxTailwind = 10; out.maxCrosswind = undefined; out.limitsExceeded = 0;
		return o;
	};
	const limites = (o, out, dist, mmax) => {
		let f = 0; if (dist > o.longueur) { f |= D.L; } if (o.masse > mmax) { f |= D.W; } if (o.alt < out.minPressureAltitude) { f |= D.Pb; } if (o.alt > out.maxPressureAltitude) { f |= D.Ph; } if (o.temp < out.minTemperature) { f |= D.Tb; } if (o.temp > out.maxTemperature) { f |= D.Th; }
		if (-o.face > out.maxTailwind) { f |= D.Q; } out.limitsExceeded = f;
	};
	const pose = (out, V) => { for (let i = 0; i < out.vSpeeds.length; i++) { const v = V[out.vSpeeds[i].name]; out.vSpeeds[i].value = v === undefined ? -1 : v; } };
	const base = {
		getVersionString: () => "TBM 960 PIM E0R04",
		calculateTakeoffPerformance: (p, out) => { const o = commun(p, out), r = G.perf.decollage(o); out.runwayLengthRequired = isFinite(r.distance) ? r.distance : -1; out.maxRunwayWeight = r.masseMax; out.maxWeight = r.masseMax > 0 ? Math.min(7615, r.masseMax) : 7615; limites(o, out, r.distance, 7615); pose(out, { r: r.vr, x: 100, y: 124 }); return out; },
		calculateLandingPerformance: (p, out) => { const o = commun(p, out), r = G.perf.atterrissage(o); out.runwayLengthRequiredRef = isFinite(r.distance) ? r.distance : -1; out.runwayLengthRequiredRef10 = undefined; out.maxRunwayWeight = r.masseMax; out.maxWeight = r.masseMax > 0 ? Math.min(7110, r.masseMax) : 7110; limites(o, out, r.distance, 7110); pose(out, { app: r.vref }); return out; }
	};
	return { getDatabase: () => base, canUpdateTakeoffResult: () => true, canUpdateLandingResult: () => true };
};

/* ================ 54_tables_couple ================ */
/* 54_tables_couple.js : ecrit par outils/tables_couple.py. Couple en % des programmes de puissance du manuel (p428 a p554) :
   MXCR, RCR, LRCR en croisiere, MXCL en montee a 124 kt et a 170 kt ; _S : separateur sorti. Lignes : alt ; colonnes : ecart a l'ISA */
G.COUPLES = {"alt":[0,5000,10000,15000,18000,20000,21000,22000,23000,24000,25000,26000,27000,28000,29000,30000,31000],"ecart":[-20,-10,-5,0,5,10,20],"MXCR":[[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,98],[100,100,100,100,100,100,94],[100,100,100,100,100,100,92],[100,100,100,100,100,96,89],[100,100,100,100,97,93,85],[100,100,100,98,94,90,82],[100,99,97,94,90,87,79],[100,95,93,91,87,83,76],[96,91,89,87,84,80,73]],"MXCR_S":[[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,95],[100,100,100,99,96,92,84],[100,97,93,91,87,84,76],[98,90,88,85,82,79,72],[95,88,85,82,79,76,69],[91,84,82,79,77,74,67],[88,82,79,77,74,71,65],[84,78,76,74,72,69,63],[81,76,74,72,69,66,60],[78,73,71,69,66,64,58],[75,70,68,67,64,62,56],[72,67,66,64,62,59,54],[69,65,64,62,60,57,52],[66,62,61,60,57,55,50],[64,60,58,57,55,53,48]],"RCR":[[80,91,94,95,100,100,92],[73,82,87,88,93,89,93],[67,77,80,83,90,84,95],[66,71,73,76,81,86,97],[70,74,76,79,82,87,96],[72,76,79,81,84,88,96],[73,77,80,81,86,89,95],[74,78,81,82,85,90,94],[75,79,82,83,86,91,93],[76,80,81,84,87,90,92],[77,81,82,85,88,92,89],[78,82,83,86,87,89,86],[79,83,84,85,86,85,83],[80,82,83,84,81,82,80],[81,81,80,81,79,80,76],[82,78,78,79,78,77,73],[80,76,75,74,73,72,71]],"LRCR":[[46,47,48,44,47,47,47],[41,43,44,41,43,45,44],[42,43,44,41,44,44,43],[40,41,41,39,42,42,43],[39,39,39,40,40,40,41],[40,41,40,41,41,40,40],[41,40,41,41,41,41,42],[40,41,40,41,41,42,41],[41,42,41,41,42,41,42],[40,41,41,41,41,42,42],[41,41,41,42,41,41,41],[42,42,42,42,43,43,43],[44,44,43,44,43,44,45],[46,46,45,46,47,47,47],[47,47,46,47,46,47,46],[48,48,47,48,47,48,47],[47,47,47,47,46,47,47]],"MXCL124":[[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,95],[100,100,100,100,100,99,92],[100,100,100,100,100,96,90],[100,100,100,100,97,94,87],[100,100,99,97,94,91,84],[100,98,96,94,92,88,81],[97,94,93,91,89,85,79],[93,91,90,88,86,82,76],[89,88,87,85,83,80,73],[85,84,84,82,80,77,71],[81,81,80,79,77,74,68],[79,78,77,76,75,71,66]],"MXCL124_S":[[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,96,86],[100,98,94,90,88,84,76],[97,89,86,83,80,77,70],[90,84,81,78,76,72,66],[87,81,79,76,73,70,64],[84,79,76,73,71,68,62],[81,76,74,71,69,66,60],[78,73,71,69,67,63,58],[75,71,69,66,64,61,56],[72,68,67,64,62,59,53],[70,65,64,62,60,57,51],[67,63,62,60,58,55,49],[64,61,59,58,56,53,48],[61,58,57,56,54,51,46],[59,56,55,53,52,49,44]],"MXCL170":[[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,99],[100,100,100,100,100,100,97],[100,100,100,100,100,100,95],[100,100,100,100,100,99,92],[100,100,100,100,99,96,89],[100,100,100,99,96,92,86],[100,99,98,95,93,89,82],[99,95,94,92,89,86,79],[94,92,90,89,86,83,76],[90,88,87,85,83,80,73],[85,84,83,82,80,77,71],[82,81,80,78,77,74,68]],"MXCL170_S":[[100,100,100,100,100,100,100],[100,100,100,100,100,100,100],[100,100,100,100,100,100,90],[100,100,99,95,92,88,80],[100,94,91,88,85,81,74],[96,89,86,83,80,77,70],[93,87,84,81,78,75,68],[90,84,81,78,76,73,66],[87,82,79,76,74,71,64],[84,78,76,74,71,68,62],[80,75,74,71,69,66,60],[77,72,71,68,66,63,57],[74,70,68,66,64,61,55],[71,67,66,64,61,58,53],[68,64,63,61,59,56,51],[65,61,60,59,57,54,49],[63,59,58,56,54,52,47]]};

/* ================ 55_automanette ================ */
/* 55_automanette.js : automanette du TBM 960 (manuel p766 a p775). La logique (G.Automanette) ne connait pas le jeu : elle recoit un etat e et rend une position de
   manette. G.AutomanetteJeu la relie au simulateur et aux ecrans pilotes. Le jeu ne porte pas cette fonction : autothrottle_available reste a 0 dans systems.cfg.
   Regle premiere : la main du pilote l'emporte toujours. Les ordres de la vraie manette du joueur ne sont jamais bloques. [E] : valeur a nous, absente du manuel. */
G.VERT = { AUCUN: 0, PIT: 1, VS: 2, FLC: 3, ALT: 4, PATH: 5, GP: 6, GS: 7, CAP: 8, TO: 9, GA: 10, FPA: 11, FLARE: 12, LVL: 13 };   /* numeros du kit de la base */
/* couple d'un programme du manuel, en %, a l'altitude-pression et a l'ecart de temperature donnes */
G.coupleProgramme = function (nom, alt, ecart) {
	const T = G.COUPLES, place = (L, x) => { x = G.borner(x, L[0], L[L.length - 1]); let i = 0; while (i < L.length - 2 && x > L[i + 1]) { i++; } return [i, (x - L[i]) / (L[i + 1] - L[i])]; };
	const [i, u] = place(T.alt, alt), [j, v] = place(T.ecart, ecart), t = T[nom], h = k => t[k][j] + (t[k][j + 1] - t[k][j]) * v; return h(i) + (h(i + 1) - h(i)) * u;
};
/* montee maximale : tables a 124 kt et a 170 kt (M 0,40) ; entre les deux, a proportion */
G.coupleMontee = function (alt, ecart, ias, sep) { const s = sep ? "_S" : "", a = G.coupleProgramme("MXCL124" + s, alt, ecart), b = G.coupleProgramme("MXCL170" + s, alt, ecart); return a + (b - a) * G.borner((ias - 124) / 46, 0, 1); };
/* plages de vitesse selon volets et train. Hautes : VFE 178 et 122, VLE 178, VMO 266 [p38]. Basses : un dixieme au-dessus des decrochages lus sur la bande de vitesse,
   81 lisse et 65 tout sorti [p68] ; volets TO : entre les deux [E] */
G.plageVitesse = function (volets, train) { return { bas: volets > 20 ? 72 : volets > 5 ? 80 : 89, haut: Math.min(266, train > 0.05 ? 178 : 266, volets > 11 ? 122 : volets > 1 ? 178 : 266) }; };

/* mode FMS : vitesse visee ; en croisiere par programme la base n'en donne pas, sauf la contrainte du trajet en cours [p770] */
G.vitesseFms = e => (e.fmsIas > 0 ? e.fmsIas : e.fmsSource === "Constraint" && !e.fmsMaxMach && e.fmsMax > 0 ? e.fmsMax : 0);

G.Automanette = class {
	constructor() {
		this.etat = "Off"; this.mode = ""; this.arme = ""; this.ias = null; this.mach = null;      /* ce que montre l'ecran pilote */
		this.voix = 0; this.flash = 0; this.attend = false;                                        /* voix : 1 une fois, 2 jusqu'a l'acquittement */
		this.levier = null; this.cible = 0; this.vert = -1; this.sens = 1; this.depuis = 0; this.latchTO = false; this.bloque = false; this.iasTenue = null;
		this.acc = 0; this.iasF = null; this.trqF = null; this.dTrq = 0; this.vzF = null; this.dVz = 0; this.itt = 0; this.surv = 0; this.sous = 0; this.tItt = 0; this.tAir = 0; this.tSol = 0; this.raison = ""; this.refus = 0; this.faute = ""; this.tDeb = 0;
	}
	get active() { return this.etat === "On"; }
	/* touche AT du panneau. Au sol : arme TO ; en vol : engage ; une seconde fois : debraye normalement */
	touche(e) {
		if (this.etat === "On" && this.mode !== "PROT") { if (this.faute) { this.bloque = true; } return this.debraye(false, "touche AT"); }
		if (this.etat === "Armed") { this.etat = "Off"; this.arme = ""; return; }
		/* en mode FMS, plus d'engagement une fois la descente capturee [p773] */
		this.refus = !e.courant ? 1 : e.trims === false ? 3 : !e.servo ? 2 : !e.moteur ? 4 : e.levier < -0.002 ? 5 : !e.sol && !e.manuel && (e.vert === G.VERT.GS || e.vert === G.VERT.GP) ? 6 : 0; if (this.refus) { return; }
		this.attend = false; this.voix = 0; this.flash = 0;
		if (e.sol) { this.etat = "Armed"; this.arme = "TO"; this.mode = ""; } else { this.engage(e); }
	}
	/* AT DISC sur la manette, AP/TRIM DISC au volant : debraye, ou acquitte l'annonce qui clignote */
	coupe() {
		if (this.etat === "On") { if (this.mode === "PROT" || this.faute) { this.bloque = true; } return this.debraye(false, "AT DISC"); }
		if (this.etat === "Armed") { this.etat = "Off"; this.arme = ""; return; }
		if (this.etat === "Disconnected") { this.etat = "Off"; this.attend = false; this.flash = 0; this.voix = 0; }
	}
	/* la main force la manette : debrayage non normal [p768] */
	/* une cause de protection deja la : le geste du pilote l'emporte, elle attend que la vitesse soit revenue */
	force() { if (this.etat === "On") { if (this.mode === "PROT" || this.faute) { this.bloque = true; } this.debraye(true, "manette forcee a la main"); } }
	engage(e) { this.etat = "On"; this.mode = ""; this.arme = ""; this.attend = false; this.latchTO = false; this.levier = G.borner(e.levier, 0, 1); this.cible = Math.max(0, e.couple); this.vert = -1; this.depuis = 0; this.itt = this.surv = this.sous = 0; this.iasTenue = null; this.raison = ""; }
	debraye(anormal, raison) { this.etat = "Disconnected"; this.mode = ""; this.arme = ""; this.ias = this.mach = null; this.latchTO = false; this.levier = null; this.attend = anormal; this.flash = 5; this.voix = anormal ? 2 : 1; this.raison = raison; this.tDeb = 0; }
	/* mode de l'automanette d'apres le mode vertical du directeur de vol et la source de vitesse [p774 et p775] */
	choisit(e) {
		const V = G.VERT, v = e.vert, neuf = v !== this.vert; this.vert = v;
		if (v === V.TO || v === V.GA) { this.latchTO = true; }
		/* TO garde la main jusqu'a 400 ft et tant qu'aucun autre mode n'est choisi ; sans directeur de vol, jusqu'a 1 000 ft [E, hauteurs du manuel p766 et p774] */
		if (this.latchTO && v !== V.TO && v !== V.GA && !e.sol && e.agl > (v === V.AUCUN ? 1000 : 400)) { this.latchTO = false; }
		if (this.latchTO) { return "TO"; }
		if (v === V.FLC) { const d = e.altVoulue - e.altInd; if (neuf || Math.abs(d) > 150) { this.sens = d >= 0 ? 1 : -1; } return this.sens > 0 ? "CLIMB" : "DESC"; }
		if (!e.manuel && (v === V.ALT || v === V.CAP || v === V.LVL) && !(G.vitesseFms(e) > 0)) { return e.sep ? "MXCR" : /^(RCR|MXCR|LRCR)$/.test(e.fmsProg) ? e.fmsProg : "RCR"; }
		return "SPD";
	}
	maj(e) {
		const dt = e.dt; if (!(dt > 0)) { return null; }
		/* vitesse et couple lisses, avec leur pente */
		if (this.iasF === null) { this.iasF = e.ias; this.trqF = e.couple; }
		const a0 = this.iasF, k = 1 - Math.exp(-dt / 0.5); this.iasF += (e.ias - this.iasF) * k; this.acc += ((this.iasF - a0) / dt - this.acc) * (1 - Math.exp(-dt / 1.1));
		const t0 = this.trqF; this.trqF += (e.couple - this.trqF) * (1 - Math.exp(-dt / 0.25)); this.dTrq += ((this.trqF - t0) / dt - this.dTrq) * (1 - Math.exp(-dt / 0.3));
		if (this.vzF === null) { this.vzF = e.vz; } const z0 = this.vzF; this.vzF += (e.vz - this.vzF) * (1 - Math.exp(-dt / 1.2)); this.dVz = this.vzF - z0;
		this.tAir = e.sol ? 0 : this.tAir + dt; this.tSol = e.sol ? this.tSol + dt : 0;
		if (this.etat === "Disconnected") { this.tDeb += dt; this.flash = Math.max(0, this.flash - dt); if (!this.attend && this.flash <= 0) { this.etat = "Off"; this.voix = 0; } }

		const P = G.plageVitesse(e.volets, e.train), ok = e.courant && e.servo && e.moteur;
		/* protections : moins de puissance en survitesse ou au-dela de 840 degres, plus en sous-vitesse. Coupees sous 400 ft, au sol, moteur en depart, ESP coupe [p766 a p768] */
		this.tItt = e.itt > 843 ? this.tItt + dt : 0;
		const pret = ok && !e.sol && e.agl >= 400 && !e.espOff && this.tAir > 5, faute = !pret ? "" : e.ias > P.haut + 3 ? "haut" : e.ias > 30 && e.ias < P.bas ? "bas" : this.tItt > 3 ? "itt" : "";
		this.faute = faute;
		if (!faute && this.bloque && e.ias < P.haut - 2 && e.ias > P.bas + 5) { this.bloque = false; }
		if (this.etat === "On" && this.mode === "PROT") {
			const fini = !pret || (this.prot === "haut" ? e.ias < P.haut - 3 : this.prot === "bas" ? e.ias > P.bas + 8 : e.itt < 835 && this.itt <= 0.05);
			if (fini) { this.etat = "Off"; this.mode = ""; this.levier = null; return this.rend(null); }
		} else if ((this.etat === "Off" || this.etat === "Disconnected") && faute && !this.bloque && e.levier >= -0.002) { this.engage(e); this.mode = "PROT"; this.prot = faute; this.voix = 0; this.flash = 0; }

		if (this.etat === "Armed") {
			if (!ok) { this.etat = "Off"; this.arme = ""; }
			else if (e.couple >= 75 && e.levier > 0) { this.engage(e); this.latchTO = true; }                           /* \u00ab more than around 75% \u00bb [p768] */
			else if (this.tAir > 5) { this.etat = "Off"; this.arme = ""; }                              /* deja en vol sans la puissance : l'armement tombe [E] */
		}
		if (this.etat !== "On") { return this.rend(null); }
		if (!ok) { this.debraye(true, !e.moteur ? "moteur arrete" : "servomoteur sans courant"); return this.rend(null); }
		this.depuis += dt;
		if (this.tAir > 5 && e.ias < 30) { this.debraye(true, "vitesse indiquee absente"); return this.rend(null); }                                                                  /* anemometre en panne [E] */
		if (this.mode !== "PROT") {
			const m = this.choisit(e);
			if (!e.manuel && (this.vert === G.VERT.GS || this.vert === G.VERT.GP) && this.mode !== "") { this.debraye(true, "capture de la descente en mode FMS"); return this.rend(null); }  /* [p768] */
			if (this.tSol > 1 && m !== "TO") { this.debraye(false, "roues au sol"); return this.rend(null); }                                                                  /* [E] */
			if (m !== this.mode) { this.mode = m; this.iasTenue = null; }
		}
		/* vitesse visee : molette (MAN) ou plan de vol (FMS) */
		let v = null; this.ias = this.mach = null;
		if (this.mode === "SPD") {
			const enMach = e.manuel ? e.selEnMach : e.fmsEnMach && e.fmsMach > 0, M = e.manuel ? e.selMach : e.fmsMach, I = e.manuel ? e.selIas : G.vitesseFms(e);
			if (enMach && M > 0.05) { this.mach = M; v = e.mach > 0.05 ? M * e.ias / e.mach : e.ias; }
			else if (I > 0) { this.ias = Math.round(I); v = I; }
			else { if (this.iasTenue === null) { this.iasTenue = Math.round(e.ias); } v = this.ias = this.iasTenue; }           /* plan de vol sans vitesse : celle du moment [E] */
			v = G.borner(v, P.bas, P.haut);
		} else if (this.mode === "PROT") { v = this.prot === "haut" ? P.haut - 5 : this.prot === "bas" ? P.bas + 10 : null; }

		/* couple permis : le disponible, 100 % au plus ; ITT ramenee sous 840 degres */
		this.itt = G.borner(this.itt + (e.itt > 838 ? 2.5 * G.borner((e.itt - 838) / 8, 0, 1) : -0.5) * dt, 0, 45);
		const max = Math.max(5, Math.min(100, e.dispo) - this.itt); let c;
		if (v !== null) {
			/* l'ecart de vitesse demande une acceleration douce, l'acceleration regle le couple. Une montee ou une descente qui commence est anticipee :
			   1 000 ft/min de plus demandent environ 30 % de couple a 3 200 kg (poids x vitesse de montee / puissance utile) ; on en donne les deux tiers */
			const av = G.borner(0.1 * (v - this.iasF), -1.3, 1.1); this.cible += G.borner(6 * (av - this.acc), -9, 9) * dt + 0.021 * this.dVz; this.cible = G.borner(this.cible, Math.max(0, e.couple - 18), Math.min(max, e.couple + 18)); c = this.cible;
			this.surv = this.sous = 0;
		} else {
			const d = e.ecartIsa, s = e.sep ? "_S" : "";
			c = this.mode === "TO" || this.mode === "PROT" ? max : this.mode === "CLIMB" ? G.coupleMontee(e.altPression, d, e.ias, e.sep) : this.mode === "DESC" ? 18 * G.borner(e.altPression / 31000, 0, 1) : G.coupleProgramme(this.mode + (this.mode === "MXCR" ? s : ""), e.altPression, d);
			if (this.mode === "PROT") { c = Math.min(max, this.cible); }
			/* garde-fou de vitesse dans les modes a couple fixe ; en croisiere FMS, aussi les limites du plan de vol (250 kt sous 10 000 ft, aerodrome) */
			const haut = !e.manuel && !e.fmsMaxMach && e.fmsMax > P.bas + 5 && /CR$/.test(this.mode) ? Math.min(P.haut, e.fmsMax) : P.haut;
			this.surv = G.borner(this.surv + (this.iasF + 2 * this.acc > haut ? 0.8 * (this.iasF + 2 * this.acc - haut) : -4) * dt, 0, 100);
			this.sous = e.agl > 400 && !e.sol ? G.borner(this.sous + (this.iasF < P.bas ? 1.5 * (P.bas - this.iasF) : -4) * dt, 0, 100) : 0;
			c = G.borner(c - this.surv + this.sous, 0, max); const vif = this.mode === "TO" ? 25 : 9; this.cible += G.borner(c - this.cible, -vif * dt, vif * dt); this.cible = Math.min(this.cible, max); c = this.cible;
		}
		/* servomoteur : vitesse proportionnelle a l'ecart de couple, 12 % de course par seconde au plus, 25 en TO [E] ; le couple est lu une seconde en avance, le moteur traine */
		const ec = c - (this.trqF + 1.2 * this.dTrq); this.levier = G.borner(this.levier + (Math.abs(ec) < 0.35 ? 0 : G.borner(0.5 * ec, this.mode === "TO" ? -25 : -12, this.mode === "TO" ? 25 : 12)) * dt / 100, 0, 1);
		return this.rend(this.levier);
	}
	rend(l) { if (this.etat !== "On") { this.ias = this.mach = null; } return l; }
};

/* lien avec le jeu : lit l'etat, pousse la manette, ecoute les touches et la main du joueur, renseigne les ecrans pilotes */
G.AutomanetteJeu = class {
	constructor(sdk, common, bus) {
		this.at = new G.Automanette(); this.bus = bus; this.pub = bus.getPublisher(); this.t = null; this.v = {}; this.envoye = null; this.tPose = 0; this.faux = 0; this.main = { ref: null, der: null, touches: 0 }; this.dit = {}; this.e = null; this.cles = null; this.tBruit = 0; this.colle = false; this.saut = this.nSaut = 0; this.tCoupe = 0; this.offVu = false; this.rappel = null; this.parti = 0; this.tParti = 0; this.tOff = 0; this.tGa = 0; this.recues = 0;
		this.f = { fmsIas: -1, fmsMach: -1, fmsEnMach: false, fmsProg: "", vert: 0, fmsMax: -1, fmsMaxMach: false, fmsSource: "" }; const s = bus.getSubscriber(), ecoute = (n, f) => s.on(n).handle(G.sur("automanette, " + n, f));
		ecoute("fma_data", d => { if (d) { const v = d.verticalActive || 0; if (v !== this.f.vert && (v === G.VERT.TO || v === G.VERT.GA)) { this.tGa = 1; this.tOff = 0; } this.f.vert = v; } });
		ecoute("fms_speed_active_target_ias", x => { this.f.fmsIas = x; }); ecoute("fms_speed_active_target_mach", x => { this.f.fmsMach = x; }); ecoute("fms_speed_active_target_is_mach", x => { this.f.fmsEnMach = !!x; }); ecoute("fms_speed_computed_schedule", x => { this.f.fmsProg = String(x || "").trim().toUpperCase(); });
		ecoute("fms_speed_computed_max_ias", x => { this.f.fmsMax = x; }); ecoute("fms_speed_computed_max_is_mach", x => { this.f.fmsMaxMach = !!x; }); ecoute("fms_speed_computed_max_source", x => { this.f.fmsSource = String(x || ""); });
		/* voix \u00ab Autothrottle \u00bb, par le service des sons de la base */
		G.sur("automanette, voix", () => { new sdk.AuralAlertRegistrationManager(bus).register({ uuid: "tbm960-automanette", queue: "g3000-aural-primary", priority: -90, sequence: "aural_autothrottle_f", continuous: false, repeat: false }); })();
		sdk.KeyEventManager.getManager(bus).then(G.sur("automanette, touches", k => {
			this.cles = k; const A = ["AUTO_THROTTLE_ARM", "AUTOTHROTTLE_ARM"], D = ["AUTO_THROTTLE_DISCONNECT", "AUTOTHROTTLE_DISCONNECT", "AUTOTHROTTLE_DISARM"];
			A.concat(D).forEach(n => k.interceptKey(n, false));                          /* le jeu n'a pas d'automanette a armer sur cet avion */
			const axes = ["AXIS_THROTTLE_SET", "AXIS_THROTTLE1_SET", "THROTTLE_AXIS_SET_EX1", "THROTTLE1_AXIS_SET_EX1"], poses = ["THROTTLE_SET", "THROTTLE1_SET"];
			const francs = ["THROTTLE_FULL", "THROTTLE_CUT", "THROTTLE_IDLE", "THROTTLE1_FULL", "THROTTLE1_CUT", "THROTTLE1_IDLE", "THROTTLE_FULL_EX1", "THROTTLE_CUT_EX1", "THROTTLE1_FULL_EX1", "THROTTLE1_CUT_EX1", "THROTTLE_10", "THROTTLE_20", "THROTTLE_30", "THROTTLE_40", "THROTTLE_50", "THROTTLE_60", "THROTTLE_70", "THROTTLE_80", "THROTTLE_90", "THROTTLE_REVERSE_THRUST_TOGGLE", "THROTTLE_REVERSE_THRUST_HOLD"];
			const pas = ["INCREASE_THROTTLE", "DECREASE_THROTTLE", "AXIS_THROTTLE_PLUS", "AXIS_THROTTLE_MINUS"]; ["THROTTLE", "THROTTLE1"].forEach(n => ["INCR", "DECR", "INCR_SMALL", "DECR_SMALL", "INCREASE_EX1", "DECREASE_EX1", "INCREASE_SMALL_EX1", "DECREASE_SMALL_EX1"].forEach(q => pas.push(n + "_" + q)));
			axes.concat(poses, francs, pas, ["AUTOPILOT_OFF"]).forEach(n => k.interceptKey(n, true));       /* ecoutes seulement : l'ordre du joueur passe toujours */
			ecoute("key_intercept", d => {
				const n = d.key;
				if (A.includes(n)) { this.recues += 1; if (this.e) { const a = this.at.active; this.at.touche(this.e); if (this.at.active && !a) { this.neuf(); } this.maj(0); } }
				/* AP/TRIM DISC au volant [p768] : notre volant envoie les deux ordres a la suite, un bouton de manche seulement AUTOPILOT_OFF ; un appui ne compte qu'une fois.
				   La base envoie aussi AUTOPILOT_OFF a la remise de gaz : l'automanette doit alors rester. On attend donc un instant pour voir si GA s'active.
				   Le selecteur AP/TRIMS quitte ON envoie lui aussi AUTOPILOT_OFF : un debrayage non normal qui vient de naitre n'est pas acquitte par le geste qui l'a cause */
				else if (D.includes(n)) { this.tOff = 0; if (this.tCoupe > 0) { return; } this.tCoupe = 0.3; this.at.coupe(); this.maj(0); }
				else if (n === "AUTOPILOT_OFF") { if (!(this.tCoupe > 0) && !(this.tGa > 0)) { this.tOff = 0.4; this.offVu = this.at.etat === "Disconnected" && this.at.tDeb > 0.5; } }
				else if (n === "AUTO_THROTTLE_TO_GA") { this.tGa = 1; this.tOff = 0; }
				else if (axes.includes(n)) { this.joueur(G.borner(((d.value0 || 0) + 16384) / 32768, 0, 1)); }
				else if (poses.includes(n)) { this.joueur(G.borner((d.value0 || 0) / 16384, 0, 1)); }
				else if (francs.includes(n)) { this.joueurForce(/CUT|IDLE/.test(n) ? 0 : /FULL/.test(n) ? 1 : /_\d\d$/.test(n) ? +n.slice(-2) / 100 : undefined); }
				else if (pas.includes(n)) { this.rappel = null; if (this.at.active) { this.tBruit = 0.3; this.main.touches += 1; if (this.main.touches >= 3) { this.joueurForce(); } } }
			});
		}));
	}
	/* la vraie manette du joueur a bouge : en dessous de 7 % de course, c'est un tremblement et la position du servomoteur est remise ; au-dela, la main l'emporte [E].
	   Au decollage le joueur finit son geste vers l'avant : seul un retour en arriere compte */
	joueur(x) {
		const M = this.main; M.der = x; if (!this.at.active) { M.ref = x; this.rappel = null; return; } if (M.ref === null) { M.ref = x; }
		const d = x - M.ref, avant = d > 0 && (this.at.mode === "TO" || this.at.depuis < 3);
		if (avant) { M.ref = x; } else if (Math.abs(d) > 0.07) { return this.joueurForce(); }
		this.tBruit = 0.3; this.pose(true);
	}
	/* engagement neuf : rien de l'engagement precedent ne doit rester, sinon l'ancienne position passe pour un geste */
	neuf() { this.main.ref = this.main.der; this.main.touches = 0; this.envoye = null; this.faux = this.saut = this.nSaut = 0; this.colle = false; }
	/* but : position demandee par une touche a coup unique. Un de nos ordres, deja parti, peut arriver apres elle et l'effacer : on la redonne alors une fois.
	   Tout geste suivant du joueur l'annule, ou la remplace si c'est une autre touche a coup unique */
	joueurForce(but) { if (this.at.active) { this.at.force(); this.envoye = null; this.colle = false; this.saut = this.nSaut = 0; this.maj(0); } this.rappel = but !== undefined && this.tParti > 0 ? { t: 0.5, but: but, env: this.parti } : null; this.main.ref = this.main.der; this.main.touches = 0; }
	pose(tout) {
		const l = this.at.levier; if (!this.at.active || l === null) { return; } if (!tout && this.envoye !== null && Math.abs(l - this.envoye) < 0.0004) { return; }
		this.envoye = l; this.ordre(l);
	}
	ordre(l) {
		this.parti = l; this.tParti = 0.5;
		const v = Math.round(l * 16384); if (this.cles) { const p = this.cles.triggerKey("THROTTLE1_SET", true, v); if (p && p.catch) { p.catch(() => { }); } } else { G.ecrire("K:THROTTLE1_SET", "number", v); }
	}
	lit(m) {
		const L = G.lire, alt = L("PRESSURE ALTITUDE", "feet"), E = this.e = Object.assign(this.e || {}, this.f);
		E.sol = L("SIM ON GROUND", "bool") > 0.5; E.agl = L("PLANE ALT ABOVE GROUND MINUS CG", "feet"); E.vz = L("VERTICAL SPEED", "feet per minute"); E.ias = L("AIRSPEED INDICATED:1", "knots"); E.mach = L("AIRSPEED MACH", "mach"); E.altPression = alt; E.altInd = L("INDICATED ALTITUDE:1", "feet"); E.altVoulue = L("AUTOPILOT ALTITUDE LOCK VAR:1", "feet");
		E.ecartIsa = L("AMBIENT TEMPERATURE", "celsius") - Math.max(-56.5, 15 - 0.0019812 * alt); E.couple = G.L("TRQ_PCT"); E.dispo = G.L("TRQ_DISPO") || 100; E.itt = G.L("ITT_C"); E.levier = L("GENERAL ENG THROTTLE LEVER POSITION:1", "percent") / 100;
		E.volets = L("TRAILING EDGE FLAPS LEFT ANGLE", "degrees"); E.train = Math.max(L("GEAR CENTER POSITION", "percent over 100"), L("GEAR LEFT POSITION", "percent over 100"), L("GEAR RIGHT POSITION", "percent over 100"));
		E.manuel = L("L:XMLVAR_SpeedIsManuallySet", "bool") > 0.5; E.selEnMach = L("AUTOPILOT MANAGED SPEED IN MACH", "bool") > 0.5; E.selIas = L("AUTOPILOT AIRSPEED HOLD VAR:1", "knots"); E.selMach = L("AUTOPILOT MACH HOLD VAR:1", "number");
		E.moteur = L("GENERAL ENG COMBUSTION:1", "bool") > 0.5 && G.L("FADEC_ETAT") === 4; E.courant = L("CIRCUIT ON:" + G.num("circuit", "Circuit_AP_CTRL"), "bool") > 0.5; E.trims = G.L("AP_TRIMS") === 2; E.servo = L("CIRCUIT ON:" + G.num("circuit", "Circuit_AP_SERVOS"), "bool") > 0.5 && E.trims;
		E.sep = G.L("SEPARATEUR") > 0.5; E.espOff = !!(m && m.espOff); return E;
	}
	/* appelee a chaque image par l'ecran central ; sur une touche, sans argument : l'affichage seul est refait */
	maj(dt, m) {
		const at = this.at;
		if (dt) {
			const t = G.lire("E:SIMULATION TIME", "second"), pas = this.t === null ? 0 : G.borner(t - this.t, 0, 0.25); this.t = t; const e = this.lit(m); e.dt = pas; if (!(pas > 0)) { return; }
			const actif = at.active; at.maj(e); this.main.touches = Math.max(0, this.main.touches - pas); if (at.active && !actif) { this.neuf(); }
			this.tBruit = Math.max(0, this.tBruit - pas); this.tCoupe = Math.max(0, this.tCoupe - pas); this.tGa = Math.max(0, this.tGa - pas); this.tParti = Math.max(0, this.tParti - pas);
			if (this.tOff > 0) { this.tOff -= pas; if (this.tOff <= 0) { this.tOff = 0; if (at.etat !== "Disconnected" || this.offVu) { this.tCoupe = 0.3; at.coupe(); } } }
			/* quel que soit le moyen (souris, touche, axe), une manette qui reste loin de la position envoyee est tenue par quelqu'un */
			if (at.active && this.envoye !== null) {
				const d = e.levier - this.envoye, avant = at.mode === "TO" && d > 0; this.faux = Math.abs(d) > 0.05 && !avant && !(this.tBruit > 0) ? this.faux + pas : 0;
				/* un saut d'une image a l'autre, ou l'inversion : un ordre unique du joueur, venu d'une commande que nous n'ecoutons pas ; il ne doit pas etre efface.
				   Confirme pendant 0,15 s et deux images, sans reposer la manette : le jeu peut montrer l'effet d'un axe qui tremble avant de nous donner sa touche */
				if (e.levier < -0.02 || ((this.colle || this.saut > 0) && Math.abs(d) > 0.07 && !avant && !(this.tBruit > 0))) { this.saut += pas; this.nSaut += 1; } else { this.saut = this.nSaut = 0; this.colle = Math.abs(d) < 0.03; }
				if (this.faux > 0.6 || (this.saut >= 0.15 && this.nSaut >= 2)) { this.joueurForce(); }
			}
			const r = this.rappel; if (r) { r.t -= pas; if (at.active || r.t <= 0) { this.rappel = null; } else if (Math.abs(e.levier - r.env) < 0.01) { if (Math.abs(r.but - r.env) > 0.002) { this.rappel = null; this.ordre(r.but); } } else if (Math.abs(e.levier - r.but) > 0.01) { this.rappel = null; } }          /* ailleurs : une main la tient */
			if (!at.active) { this.envoye = null; this.faux = this.saut = this.nSaut = 0; this.colle = false; }
			this.tPose += pas; if (this.tPose >= 0.05 && !(this.saut > 0)) { this.tPose = 0; this.pose(at.active && this.envoye !== null && Math.abs(e.levier - this.envoye) > 0.004); }
			if (m) { m.repere = this.repere(e); }
		}
		this.annonce();
	}
	/* index du cadran de couple [p769 a p772] : montee maximale ; en croisiere FMS, I blanc MXCR, I vert RCR, T blanc LRCR */
	repere(e) {
		const V = G.VERT; if (e.sol || !e.moteur) { return null; }
		if (e.vert === V.FLC && e.altVoulue > e.altInd + 150) { return { t: "I", v: G.coupleMontee(e.altPression, e.ecartIsa, e.ias, e.sep), c: "blanc" }; }
		if (!e.manuel && (e.vert === V.ALT || e.vert === V.CAP || e.vert === V.LVL) && !(G.vitesseFms(e) > 0)) { const p = e.sep ? "MXCR" : /^(RCR|MXCR|LRCR)$/.test(e.fmsProg) ? e.fmsProg : "RCR"; return { t: p === "LRCR" ? "T" : "I", v: G.coupleProgramme(p + (p === "MXCR" && e.sep ? "_S" : ""), e.altPression, e.ecartIsa), c: p === "RCR" ? "vert" : "blanc" }; }
		return null;
	}
	annonce() {
		/* debrayage normal : la base fait clignoter AT cinq secondes en jaune quand l'etat passe de On a Off ; Disconnected, en rouge, est garde au debrayage non normal [p768] */
		const a = this.at, st = a.etat === "Disconnected" && !a.attend ? "Off" : a.etat, s = [st, a.etat, a.arme, a.etat === "On" ? a.mode : "", a.ias, a.mach].join("|");
		if (s !== this.dit.s) {
			this.dit.s = s; const P = (n, v) => this.pub.pub(n, v, true, true), mode = a.etat === "On" ? a.mode : "";
			P("g3000_at_status", st); P("g3000_at_mode_armed", a.arme); P("g3000_at_mode_active", mode); P("g3000_at_target_ias", a.ias === null ? -1 : a.ias); P("g3000_at_target_mach", a.mach === null ? -1 : a.mach);
			P("g3000_at_fma_data", { status: st, armedMode: a.arme, activeMode: mode, isActiveModeFail: false, targetIas: a.ias, targetMach: a.mach });
			G.ecrireL("AT_ETAT", { Off: 0, Armed: 1, On: 2, Disconnected: 3 }[a.etat]); G.ecrireL("AT_MODE", ["", "TO", "CLIMB", "SPD", "RCR", "MXCR", "LRCR", "DESC", "PROT"].indexOf(mode));
		}
		if (a.refus !== this.dit.refus) { this.dit.refus = a.refus; G.ecrireL("AT_REFUS", a.refus); } if (this.recues !== this.dit.recues) { this.dit.recues = this.recues; G.ecrireL("AT_RECUES", this.recues); }
		if (a.voix !== this.dit.voix) {
			const id = "tbm960-automanette", P = (n, v) => this.pub.pub(n, v, true, false);
			if (a.voix === 1) { P("aural_alert_trigger", id); } else if (a.voix === 2) { P("aural_alert_activate", { uuid: id, repeat: true }); } else if (this.dit.voix) { P("aural_alert_deactivate", id); P("aural_alert_untrigger", id); }
			this.dit.voix = a.voix;
		}
	}
};

/* ================ 56_table_memoire ================ */
/* 56_table_memoire.js : ecrit par outils/assemble.py depuis comportements/outils/memoire_poste.py, ne pas modifier */
G.MEM = { version: 1, noms: ["MEM_E1", "MEM_E2", "MEM_E3", "MEM_E4", "MEM_E5", "MEM_E6", "MEM_E7", "MEM_E8", "MEM_E9", "MEM_E10", "MEM_E11", "MEM_E12", "MEM_E13", "MEM_E14", "MEM_E15", "MEM_S1", "MEM_S2", "MEM_S3", "MEM_S4", "MEM_S5", "MEM_S6", "MEM_S7", "MEM_S8", "MEM_S9", "MEM_D1", "MEM_D2", "MEM_D3", "MEM_D4", "MEM_D5", "MEM_D6"] };

/* ================ 57_memoire ================ */
/* 57_memoire.js : copie de secours de la memoire du poste. Le jeu range lui-meme les variables MEM_* ([LocalVars_EX1], fichier state.cfg), mais il lui arrive de ne pas le faire quand on quitte
   sans changer de vol. L'ecran central les note donc aussi, au plus toutes les trois secondes et seulement si elles changent. Au depart suivant, si sa note vient d'un vol plus recent que celle du jeu,
   il la repose ; les automatismes AUTO_MEMOIRE du poste (comportements/outils/memoire_poste.py) font le reste. Liste et version : 56_table_memoire.js, ecrit par outils/assemble.py. */
G.Memoire = class {
	constructor(magasin) { this.magasin = magasin; this.t = 0; this.vu = 0; this.decide = false; this.pose = false; this.note = ""; }
	lit() { try { const r = JSON.parse(this.magasin.lit() || "null"); return r && r.v === G.MEM.version && Array.isArray(r.x) && r.x.length === G.MEM.noms.length && r.x.every(x => typeof x === "number" && isFinite(x)) && r.n > 0 ? r : null; } catch (e) { return null; } }
	ecrit(n, v) { return Promise.resolve(SimVar.SetSimVarValue(G.PRE + n, "number", v)); }
	maj(dt) {
		this.t += dt; if (this.t < 1 || this.pose) { return; } this.t = 0;
		const T = G.L("MEM_T"), ok = G.L("MEM_OK"), n = G.L("MEM_N"), n0 = G.L("MEM_N0"), chaud = G.L("MEM_CHAUD"), js = G.L("MEM_JS"), rep = G.L("MEM_REPRISE"), marche = G.lire("GENERAL ENG COMBUSTION:1", "Bool");
		if (T <= 45 || (ok !== G.MEM.version && ok !== G.MEM.version + 10)) { this.vu = 0; return; } if (++this.vu < 2) { return; }
		if (!this.decide) {
			this.decide = true; const r = js ? null : this.lit(); G.ecrireL("MEM_JS", 1);
			if (r && r.n > n0 && T < 250 && !chaud && !marche) { this.repose(r); return; }
		}
		if (this.vu < 4 || rep === 1 || rep === 2 || G.L("MEM_PAUSE")) { return; }
		const x = G.MEM.noms.map(k => Math.round(G.L(k) * 1000) / 1000), s = JSON.stringify({ v: G.MEM.version, n, x });
		if (s !== this.note) { this.note = s; this.magasin.ecrit(s); this.vu = 1; }
	}
	/* pause d'abord, pour que le poste ne range rien par-dessus ; MEM_OK en dernier : c'est lui qui fait reprendre les positions */
	repose(r) {
		this.pose = true; const fin = () => { this.pose = false; this.vu = 0; };
		this.ecrit("MEM_PAUSE", 1).then(() => Promise.all(G.MEM.noms.map((k, i) => this.ecrit(k, r.x[i])))).then(() => this.ecrit("MEM_OK", G.MEM.version)).then(fin, fin);
	}
};
/* rangement durable du jeu */
G.magasinJeu = function (sdk, cle) {
	if (typeof GetStoredData === "function" && typeof SetStoredData === "function") { return { lit: () => GetStoredData(cle), ecrit: s => SetStoredData(cle, s) }; }
	return { lit: () => sdk.DataStore.get(cle), ecrit: s => sdk.DataStore.set(cle, s) };
};

/* ================ 65_radar ================ */
/* 65_radar.js : radar meteo utilisable d'un seul geste. Le radar du jeu demarre eteint ; allume, il reste en veille, et chaque volet doit encore etre mis sur Weather a la main,
   sur une echelle de 20 NM : d'ou un ecran noir. Ici : la touche \u00ab WX Radar Controls \u00bb de l'ecran pilote ouvre le radar dans son volet et ses reglages sur l'ecran tactile du
   meme cote (le manuel place les commandes du radar sur les ecrans tactiles, p869) ; en vol, un radar allume ou un volet radar qui s'ouvre passe seul en Weather [E].
   Au sol, il reste en veille comme le vrai (coupe au sol, p59) : seul le pilote peut l'emettre, par la page tactile et son avertissement. */
G.RADAR = { VUE: "weather-radar", VEILLE: "Standby", METEO: "Weather", ECHELLE: 3 };           /* noms du code du jeu, garminsdk ; echelle proposee au premier allumage : 60 NM [E] */
G.modesRadar = function (common) { const M = (typeof garmin !== "undefined" && garmin && garmin.WeatherRadarOperatingMode) || common.WeatherRadarOperatingMode; if (M && M.Weather !== undefined) { G.RADAR.VEILLE = M.Standby; G.RADAR.METEO = M.Weather; } };
G.radarAuSol = () => G.lire("SIM ON GROUND", "bool") > 0.5;

/* ecran central : allumage et volets, pour les quatre volets que les ecrans tactiles commandent */
G.RadarVol = class {
	constructor(common, bus) {
		G.modesRadar(common); const R = common.WeatherRadarUserSettings, P = common.DisplayPanesUserSettings, I = common.DisplayPaneIndex, lit = (M, n) => { const s = M.getSetting(n); if (!s) { throw new Error("reglage absent : " + n); } return s; };
		this.actif = lit(R.getMasterManager(bus), "wxrActive"); this.vols = 0; this.avant = false; this.regle = false;
		this.V = [I.LeftPfd, I.LeftMfd, I.RightMfd, I.RightPfd].map(i => { const r = R.getDisplayPaneManager(bus, i), p = P.getDisplayPaneManager(bus, i); return { i, mode: lit(r, "wxrOperatingMode"), echelle: lit(r, "wxrRangeIndex"), vue: lit(p, "displayPaneView"), visible: lit(p, "displayPaneVisible"), vu: false }; });
	}
	maj(dt) {
		const on = !!this.actif.value, sol = G.radarAuSol(); this.vols = sol ? 0 : this.vols + dt; const allume = on && !this.avant, enVol = this.vols > 5; this.avant = on;
		if (allume && !this.regle) { this.regle = true; this.V.forEach(v => { if (v.echelle.value === 1) { v.echelle.value = G.RADAR.ECHELLE; } }); }
		const decolle = enVol && !this.volait; this.volait = enVol;
		this.V.forEach(v => {
			const vu = v.vue.value === G.RADAR.VUE && !!v.visible.value;
			/* seulement au moment ou quelque chose change : une veille choisie ensuite par le pilote est gardee */
			if (on && enVol && vu && v.mode.value === G.RADAR.VEILLE && (allume || decolle || !v.vu)) { v.mode.value = G.RADAR.METEO; }
			v.vu = vu && on;
		});
	}
};
/* ecran pilote : la touche ouvre le radar dans le volet, l'allume, et demande la page de reglages a l'ecran tactile du meme cote */
G.ouvreRadar = function (common, bus, n) {
	const i = n === 1 ? common.DisplayPaneIndex.LeftPfd : common.DisplayPaneIndex.RightPfd, P = common.DisplayPanesUserSettings.getDisplayPaneManager(bus, i), V = G.RADAR.VUE;
	P.getSetting("displayPaneDesignatedWeatherView").value = V; P.getSetting("displayPaneDesignatedView").value = V; P.getSetting("displayPaneView").value = V; P.getSetting("displayPaneVisible").value = true;
	common.WeatherRadarUserSettings.getMasterManager(bus).getSetting("wxrActive").value = true;
	bus.getPublisher().pub("tbm960_radar", { cote: n, volet: i }, true, false);
};
/* ecran tactile : demande le volet a l'ecran central, qui arbitre entre les deux tactiles, attend sa reponse, puis montre la page de reglages du radar.
   Repond celui qui tient deja ce volet, sinon celui du meme cote ; un seul ecran tactile en marche repond pour les deux cotes [E] */
G.ecouteRadar = function (common, bus, s) {
	const moi = s.displayPaneControlIndex || s.instrumentIndex || 1, courant = k => G.lire("CIRCUIT ON:" + G.num("circuit", "Circuit_TOUCH_CTRL_" + k), "bool") > 0.5, lit = o => o && o.get ? o.get() : -1, page = (common.GtcViewKeys && common.GtcViewKeys.WeatherRadarSettings) || "WeatherRadarSettings"; let demande = 0;
	bus.getSubscriber().on("tbm960_radar").handle(G.sur("page radar", d => {
		if (!d || !d.volet) { return; } const n = ++demande, autre = 3 - moi, tientMoi = lit(s.selectedDisplayPane) === d.volet, tientAutre = lit(s.otherGtcSelectedPane) === d.volet && courant(autre);
		if (tientAutre || (!tientMoi && d.cote !== moi && courant(d.cote))) { return; }
		if (lit(s.activeControlMode) !== "MFD") { s.changeControlModeTo("MFD"); }              /* appele deja en mode MFD, il ramenerait a l'accueil */
		if (!tientMoi) { bus.getPublisher().pub("gtc_" + moi + "_display_pane_select", d.volet, true, false); }
		let essais = 0; const attend = G.sur("page radar", () => {
			if (n !== demande) { return; } if (lit(s.selectedDisplayPane) !== d.volet) { if (++essais < 30) { setTimeout(attend, 100); } return; }      /* trois secondes, puis on laisse la page comme elle est */
			const v = lit(s.activeView); if (!v || v.key !== page) { s.changePageTo(page); }
		}); attend();
	}));
};

/* ================ 66_radar_moteur ================ */
/* 66_radar_moteur.js : notre moteur de radar meteo, cote ecrans. Le module TBM960_Radar.wasm (radar/src/radar.cpp) demande la pluie au jeu avec l'inclinaison, la
   stabilisation, le secteur et le relevement choisis, et rend une image par volet. Ici : cette image est posee dans le cadre du radar de la base, sous ses arcs, et les
   renseignements du manuel (figure 7.15.1, p872 : STAB ON ; TILT, BEARING, SECTOR SCAN, GAIN) remplacent l'encadre fixe de la base.
   Si le module manque, ne repond plus ou n'obtient pas de carte, le radar de la base reste visible, comme avant.
   Variables L: communes au jeu (un module ne voit pas les L:1: de l'avion), une serie par volet : 1 ecran gauche, 2 et 3 ecran central, 4 ecran droit. */
G.WXR = { SECTEURS: [0, 60, 40, 20], TILT: 15, CAP: 45, PAS_TILT: 0.25, PAS_CAP: 1, ECHELLES: [10, 20, 40, 60, 80, 120, 160, 240, 320] };      /* secteurs et butees : radars Garmin de cette famille [E] */
G.wxr = (n, k) => G.lire("L:TBM960_WXR_" + n + "_" + k, "number");
G.ecrireWxr = (n, k, v) => G.ecrire("L:TBM960_WXR_" + n + "_" + k, "number", v);
G.WXR.voletDe = common => { const I = common.DisplayPaneIndex, o = {}; o[I.LeftPfd] = 1; o[I.LeftMfd] = 2; o[I.RightMfd] = 3; o[I.RightPfd] = 4; return o; };
G.WXR.coupe = () => (typeof garmin !== "undefined" && garmin && garmin.WeatherRadarScanMode) || { Horizontal: "Horizontal", Vertical: "Vertical" };
G.WXR.texteTilt = v => (v < -0.001 ? "DN " : "UP ") + Math.abs(v).toFixed(2) + "\u00b0";
G.WXR.texteCap = v => (v > 0.5 ? "R " : "L ") + Math.abs(Math.round(v)) + "\u00b0";
G.WXR.texteSecteur = v => (v > 1 ? Math.round(v) + "\u00b0" : "FULL");
G.styleRadar = function () {
	if (document.getElementById("tbm960-style-radar")) { return; } const s = document.createElement("style"); s.id = "tbm960-style-radar";
	s.textContent = "wasm-instrument{pointer-events:none}.tbm960-wxr .weather-radar-indicator-info{display:none!important}.tbm960-wxr .weather-radar-bing-container>img.tbm960-wxr-base{opacity:0}"
		+ ".tbm960-wxr-image{position:absolute;display:none}"
		+ ".tbm960-wxr-info{position:absolute;right:2px;bottom:20px;width:214px;height:136px;box-sizing:border-box;padding:9px 8px;background:#000;border:2px solid #fff;border-radius:16px;font-size:18px;line-height:28px;color:#fff;display:none}"
		+ ".tbm960-wxr-info div{display:flex;justify-content:space-between;white-space:pre}.tbm960-wxr-info b{font-weight:400;color:#00ffff}"
		+ ".tbm960-wxr-stab{position:absolute;right:2px;top:1px;width:110px;box-sizing:border-box;text-align:center;background:#000;border:2px solid #fff;border-radius:16px;font-size:18px;line-height:24px;color:#00ffff;display:none}"
		+ ".tbm960-wxr-joy{position:absolute;right:10px;bottom:160px;width:118px;height:76px;display:none}.tbm960-wxr .tbm960-wxr-joy,.tbm960-wxr .tbm960-wxr-info,.tbm960-wxr .tbm960-wxr-stab{display:block}";
	document.head.appendChild(s);
};
/* un volet : n numero du module, rang de l'instrument dans la page (ordre de panel.cfg), cote gauche ou droite du groupe de volets */
G.VoletRadar = class {
	constructor(common, bus, n, pane, rang, cote) {
		G.modesRadar(common); const R = common.WeatherRadarUserSettings.getDisplayPaneManager(bus, pane), s = k => { const q = R.getSetting(k); if (!q) { throw new Error("reglage absent : " + k); } return q; };
		this.n = n; this.rang = rang; this.cote = cote; this.S = { ech: s("wxrRangeIndex"), coupe: s("wxrScanMode"), calibre: s("wxrCalibratedGain"), gain: s("wxrGain") };
		this.V = G.WXR.coupe().Vertical; this.e = {}; this.vie = null; this.muet = 9; this.des = null; this.fige = 9; this.ok = false; this.cadre = null; this.image = null;
		[["MARCHE", 0], ["TILT", 0], ["CAP", 0], ["SECTEUR", 0], ["STAB", 1]].forEach(q => this.ecrit(q[0], q[1]));
	}
	ecrit(k, v) { if (this.e[k] !== v) { this.e[k] = v; G.ecrireWxr(k, this.n, v); } }
	/* le cadre de l'image du radar de la base ; il change quand la base refait le volet */
	cherche() {
		if (this.cadre && this.cadre.isConnected !== false && document.contains(this.cadre)) { return; } this.cadre = null; this.info = null;
		const p = document.querySelector(".display-pane-container .display-pane-" + this.cote) || document.querySelector(".display-pane-" + this.cote), c = p && p.querySelector(".weather-radar-bing-container"); if (!c) { return; }
		this.cadre = c; this.hote = c.parentNode; const im = c.querySelector("img:not(.tbm960-wxr-image)"); if (im) { im.classList.add("tbm960-wxr-base"); }
		this.stab = G.div(this.hote, "tbm960-wxr-stab"); const i = this.info = G.div(this.hote, "tbm960-wxr-info"), ligne = t => { const l = G.div(i), a = document.createElement("span"), b = document.createElement("b"); a.textContent = t; l.appendChild(a); l.appendChild(b); return b; };
		this.T = { tilt: ligne("TILT"), cap: ligne("BEARING"), secteur: ligne("SECTOR SCAN"), gain: ligne("GAIN") }; this.t = {};
		/* rappel du manuel : le joystick des ecrans tactiles regle BRG et TILT */
		G.div(this.hote, "tbm960-wxr-joy").innerHTML = '<svg viewBox="0 0 118 76" width="118" height="76"><g fill="none" stroke="#00ffff" stroke-width="2"><circle cx="76" cy="28" r="13"/><path d="M71 9L76 3L81 9ZM71 47L76 53L81 47ZM57 23L51 28L57 33ZM95 23L101 28L95 33Z"/></g><text x="0" y="34" fill="#fff" font-size="17">BRG</text><text x="76" y="73" fill="#fff" font-size="17" text-anchor="middle">TILT</text></svg>'; this.ligne = this.hote.querySelector(".weather-radar-reference-line"); if (this.image) { c.appendChild(this.image); }
	}
	/* l'image que le jeu a faite pour notre instrument : on la sort de son cadre, hors de l'ecran, pour la mettre dans celui du radar */
	prend() {
		if (this.image) { return; } const L = document.querySelectorAll("wasm-instrument wasm-sim-canvas"), c = L[this.rang]; if (!c) { return; }
		const im = c.m_imgElement || c.querySelector("img"); if (!im || !im.getAttribute("src")) { return; } this.image = im; im.classList.add("tbm960-wxr-image"); if (this.cadre) { this.cadre.appendChild(im); }
	}
	mets(k, s) { if (this.t[k] !== s) { this.t[k] = s; this.T[k].textContent = s; } }
	maj(dt) {
		this.cherche(); this.prend(); const c = this.cadre, coupe = this.S.coupe.value === this.V, vie = G.wxr("VIE", this.n), des = G.wxr("DESSIN", this.n);
		if (vie !== this.vie) { this.vie = vie; this.muet = 0; } else { this.muet += dt; }
		if (des !== this.des) { this.des = des; this.fige = 0; } else { this.fige += dt; }                                                            /* le module dessine-t-il vraiment ? sinon l'image de la base reste */
		/* la base cache ce cadre des que le radar n'emet pas : eteint, en veille, en panne, au sol, volet ferme */
		const emet = !!c && c.style.display !== "none" && c.offsetParent !== null; this.ecrit("MARCHE", emet ? (coupe ? 2 : 1) : 0);
		if (emet) { this.ecrit("PORTEE", (G.WXR.ECHELLES[this.S.ech.value] || 60) * 1852); this.ecrit("GAIN", this.S.calibre.value ? 0 : G.borner(this.S.gain.value, -64, 64)); }
		const ok = !!c && !!this.image && this.muet < 1 && G.wxr("BASE", this.n) < 0.5 && (!emet || (G.wxr("ETAT", this.n) > 1.5 && this.fige < 1));
		if (!c) { return; } if (ok !== this.ok || c !== this.cM) { this.ok = ok; this.cM = c; this.hote.classList.toggle("tbm960-wxr", ok); if (this.image) { this.image.style.display = ok ? "block" : "none"; } if (!ok && this.ligne) { this.ligne.removeAttribute("transform"); this.a = null; } }
		if (!ok) { return; }
		if (this.forme !== coupe || this.im !== this.image) { this.forme = coupe; this.im = this.image; const q = this.image.style, p = coupe ? ["50%", "25%", "50%", "50%"] : ["14.6447%", "0%", "70.7107%", "50%"]; q.left = p[0]; q.top = p[1]; q.width = p[2]; q.height = p[3]; }
		const tilt = G.wxr("TILT", this.n), cap = G.wxr("CAP", this.n), stab = G.wxr("STAB", this.n) > 0.5 ? "STAB ON" : "STAB OFF"; if (this.t.stab !== stab) { this.t.stab = stab; this.stab.textContent = stab; }
		this.mets("tilt", G.WXR.texteTilt(tilt)); this.mets("cap", G.WXR.texteCap(cap)); this.mets("secteur", G.WXR.texteSecteur(G.wxr("SECTEUR", this.n))); this.mets("gain", this.S.calibre.value ? "CALIBRATED" : (this.S.gain.value > 0 ? "+" : "") + Math.round(this.S.gain.value) + " dB");
		/* ligne de relevement (a plat) ou d'inclinaison (en coupe, vers le haut : angle negatif) : la base la dessine au milieu, on la tourne */
		const a = coupe ? -tilt : cap; if (this.ligne && a !== this.a) { this.a = a; this.ligne.setAttribute("transform", "rotate(" + a + ")"); }
	}
};
/* ecran pilote : un volet ; ecran central : deux */
G.moteurRadar = function (common, bus, ecran) {
	G.styleRadar(); const I = common.DisplayPaneIndex, V = ecran === "mfd" ? [new G.VoletRadar(common, bus, 2, I.LeftMfd, 0, "left"), new G.VoletRadar(common, bus, 3, I.RightMfd, 1, "right")] : [new G.VoletRadar(common, bus, ecran === 1 ? 1 : 4, ecran === 1 ? I.LeftPfd : I.RightPfd, 0, "right")], c = new G.Cadence(0.1);
	G.boucle(bus, "moteur du radar", dt => { if (c.maj(dt)) { V.forEach(v => v.maj(0.1)); } }); return V;
};

/* ================ 79_table_sons ================ */
/* 79_table_sons.js : ecrit par outils/ecrit_sons.py. Nom demande par le jeu de base : [numero dans sound.xml, duree en secondes] */
G.SONS = {tone_warning: [1, 0.82], tone_caution: [2, 1.20], tone_altitude_alert_default: [3, 0.76], aural_pull_up_f: [4, 1.44], aural_terrain_terrain_f: [5, 2.26], aural_too_low_terrain_f: [6, 2.62], aural_sink_rate_f: [7, 1.59], aural_dont_sink_f: [8, 1.57], aural_500_f: [9, 1.66], aural_minimums_f: [10, 2.95], aural_use_oxygen_mask_f: [11, 2.05], aural_traffic_f: [12, 1.59], aural_vertical_track_f: [13, 1.77], aural_taws_system_test_ok_f: [14, 2.69], aural_taws_not_available_f: [15, 1.97], aural_taws_available_f: [16, 1.76], aural_taws_system_failure_f: [17, 2.06], aural_high_f: [18, 1.26], aural_low_f: [19, 1.23], aural_same_altitude_f: [20, 1.85], aural_altitude_not_available_f: [21, 2.14], aural_no_bearing_f: [22, 1.56], aural_less_than_one_mile_f: [23, 1.91], aural_one_mile_f: [24, 1.54], aural_one_o_clock_f: [25, 1.61], aural_two_o_clock_f: [26, 1.61], aural_three_o_clock_f: [27, 1.62], aural_four_o_clock_f: [28, 1.64], aural_five_o_clock_f: [29, 1.70], aural_six_o_clock_f: [30, 1.74], aural_seven_o_clock_f: [31, 1.77], aural_eight_o_clock_f: [32, 1.59], aural_nine_o_clock_f: [33, 1.67], aural_ten_o_clock_f: [34, 1.61], aural_eleven_o_clock_f: [35, 1.74], aural_twelve_o_clock_f: [36, 1.71], aural_two_miles_f: [37, 1.68], aural_three_miles_f: [38, 1.72], aural_four_miles_f: [39, 1.70], aural_five_miles_f: [40, 1.78], aural_six_miles_f: [41, 1.80], aural_seven_miles_f: [42, 1.83], aural_eight_miles_f: [43, 1.65], aural_nine_miles_f: [44, 1.75], aural_ten_miles_f: [45, 1.68], aural_autothrottle_f: [46, 1.63]};

/* ================ 80_sons ================ */
/* 80_sons.js : les alertes sonores du G3000 jouees par nos fichiers wav, dans l'ecran central (c'est lui qui porte le service des sons de la base).
   La base demande chaque son par son nom avec PLAY_INSTRUMENT_SOUND, mais sound.xml n'accepte pour des wav que des noms de places imposes
   (documentation du SDK 2024). On ecrit donc le numero du son dans L:1:TBM960_VOIX, que sound.xml attend, puis on annonce la fin du son comme le
   ferait le jeu : les files, les priorites et les repetitions restent celles de la base. Un nom que nous n'avons pas suit son chemin habituel.
   Boite audio sans courant : rien ne sonne, mais les suites avancent. */
G.Sons = class {
	constructor() { this.file = []; this.nom = ""; this.n = 0; this.t = 0; this.inst = null; G.ecrireL("VOIX", 0); }
	branche() {
		if (typeof Coherent === "undefined" || Coherent.tbm960) { return this; }
		const vrai = Coherent.call, moi = this;
		Coherent.call = function (quoi, nom) { if (quoi === "PLAY_INSTRUMENT_SOUND" && G.SONS[nom]) { moi.file.push(nom); return Promise.resolve(); } return vrai.apply(Coherent, arguments); };
		Coherent.tbm960 = true; return this;
	}
	voix(n) { if (n !== this.n) { this.n = n; G.ecrireL("VOIX", n); } }
	fin(nom) {
		if (!this.inst) { this.inst = document.querySelector("wtg3000-mfd") || Array.from(document.querySelectorAll("*")).find(e => typeof e.onSoundEnd === "function") || null; }
		if (this.inst && this.inst.onSoundEnd && typeof Name_Z !== "undefined") { this.inst.onSoundEnd(new Name_Z(nom)); }
	}
	/* chaque wav finit par 0,2 s de silence : le numero repasse a 0 pendant ce temps, sinon deux fois le meme son n'en feraient qu'un */
	maj(dt, muet) {
		if (muet) { this.voix(0); }
		if (this.nom) {
			this.t -= dt; if (this.t <= 0.15) { this.voix(0); }
			if (this.t > 0) { return; }
			const f = this.nom; this.nom = ""; this.fin(f); return;
		}
		if (this.file.length) { this.nom = this.file.shift(); this.t = G.SONS[this.nom][1]; this.voix(muet ? 0 : G.SONS[this.nom][0]); }
	}
};

/* ================ 45_demarrage ================ */
/* 45_demarrage.js : mise sous tension des cinq ecrans, d'apres une mise sous tension filmee d'un vrai TBM 960 (voir CONCEPTION.md). Tout est dessine ici.
   La page du jeu garde la main : c'est elle qui dit quand un ecran est eteint, demarre, attend la confirmation ou marche. On lui demande seulement une duree
   plus longue, et on dessine par-dessus son logo. Un ecran deja sous tension au chargement ne passe pas par la : pas de sequence. Si la page du jeu change
   un jour et que ses reperes manquent, elle garde son propre logo de cinq secondes et rien d'autre ne bouge. */
/* temps en secondes depuis l'arrivee du courant (SOURCE est mis a 4 s dans le film) : dalle, 1re ligne, 2e ligne, 1er point (puis un par seconde), effacement, logo
   GARMIN pose, debut et fin du fondu, logo TBM, page prete. d : decalage d'un ecran a l'autre [E]. Ecrans pilotes : textes vus dans le film, logo et heure
   d'allumage non filmes [E], instruments deja la a 22 s.
   26/12/2026, choix de l'utilisateur : le logo TBM 960 anime est sur les deux ecrans pilotes, plus sur l'ecran central (tbm : 0 = pas de logo) */
G.TEMPS = {
	mfd: { dalle: 1, l1: 2, l2: 4.3, pt: 6, efface: 12.5, logo: 13.4, fondu: 15.5, noir: 16, tbm: 0, fin: 17 },
	pfd: { dalle: 1, l1: 2, l2: 4.3, pt: 6, efface: 12.5, logo: 13.4, fondu: 15.5, noir: 16, tbm: 16, fin: 19.2 },
	gtc: { dalle: 1, l1: 2, l2: 4.3, pt: 6, efface: 9, logo: 10.9, fondu: 12.4, noir: 13.5, tbm: 0, fin: 13.9 }
};
G.DECALAGE = { MFD_1: 0, PFD_1: -0.2, PFD_2: 0.25, GTC_1: 0, GTC_2: 0.15 };
G.FOND_DALLE = "#050910";        /* noir bleute d'une dalle eclairee */

/* ---------- petits textes a chasse fixe : lettres de 5 points sur 7 ---------- */
G.POINTS = { A: "0e11111f111111", B: "1e11111e11111e", C: "0e11101010110e", D: "1e11111111111e", E: "1f10101e10101f", F: "1f10101e101010", G: "0e11101713110f", H: "1111111f111111", I: "0e04040404040e", K: "11121418141211", L: "1010101010101f", M: "111b1515111111", N: "11191915131311", O: "0e11111111110e", P: "1e11111e101010", R: "1e11111e141211", S: "0f10100e01011e", T: "1f040404040404", U: "1111111111110e", Y: "11110a04040404", Z: "1f01020408101f", ".": "00000000000c0c" };
/* trace d'une ligne : x, y du premier point, l et h d'un point ; chaque suite de points d'une rangee est un rectangle, un rien plus large que haut (lettres grasses) */
G.traceTexte = function (s, x, y, l, h) {
	let d = "";
	for (let i = 0; i < s.length; i++) {
		const g = G.POINTS[s[i]]; if (!g) { continue; } const x0 = x + i * 6 * l;
		for (let r = 0; r < 7; r++) { const b = parseInt(g.substr(r * 2, 2), 16); let c = 0; while (c < 5) { if (!(b & (16 >> c))) { c++; continue; } let n = 0; while (c + n < 5 && (b & (16 >> (c + n)))) { n++; } d += "M" + (x0 + c * l).toFixed(1) + " " + (y + r * h).toFixed(1) + "h" + (n * l + 0.25 * l).toFixed(2) + "v" + h.toFixed(2) + "h" + (-(n * l + 0.25 * l)).toFixed(2) + "z"; c += n; } }
	}
	return d;
};

/* ---------- logos, dans l'unite du releve ---------- */
G.LOGO_GARMIN = {
	lettres: "M330 750L415 550H456L541 750H482L467 711H401L385 750ZM434 622L415 670H453ZM560 750V550H685Q756 550 756 614Q756 661 712 677L764 750H699L655 686H612V750ZM612 594V642H678Q702 642 702 618Q702 594 678 594ZM795 750V550H848L911 641L974 550H1027V750H975V634L911 722L847 634V750ZM1071 750V550H1124V750ZM1172 750V550H1224L1325 673V550H1377V750H1331L1224 620V750Z",
	g: "M281 597C260 578 235 573 208 573C146 573 107 604 107 650C107 698 147 728 206 728C240 728 268 719 288 703V655H206", triangle: "M1202 520L1281 372L1360 520Z"
};
G.LOGO_TBM = {
	T: "M150 82H541L516 142H349L303 250H232L277 142H107L127 98Q134 82 150 82Z",
	B: "M582 82H926Q956 82 946 110L936 139Q930 156 914 166Q928 172 922 190L909 223Q898 250 866 250H505L555 102Q562 82 582 82ZM641 132L637 144H846L851 132ZM613 190L608 202H838L843 190Z",
	M: "M1036 82H1336Q1373 82 1361 116L1312 250H1240L1280 142H1206L1161 250H1085L1130 142H1058L996 250H924L982 114Q996 82 1036 82Z",
	n960: "M942 262H1058Q1092 262 1081 294L1045 397Q1033 430 1000 430H845L861 387H988L996 363H926Q886 363 897 330L910 290Q920 262 942 262ZM956 300L946 328H1008L1019 300ZM1132 262H1275L1261 300H1143L1133 328H1224Q1266 328 1254 363L1242 398Q1230 430 1196 430H1092Q1054 430 1066 394L1101 290Q1111 262 1132 262ZM1121 364L1111 392H1186L1196 364ZM1332 262H1444Q1486 262 1474 298L1440 397Q1428 430 1392 430H1290Q1250 430 1262 393L1297 290Q1307 262 1332 262ZM1347 302L1316 390H1386L1417 302Z"
};
/* traits de lumiere : ligne brisee suivie, heure du depart et de l'arrivee de la tete, longueur de la trainee */
G.TRAITS = [
	{ p: [[-520, 84], [700, 84]], a: 0.02, b: 0.52, l: 640 }, { p: [[-20, 900], [262, 142]], a: 0.1, b: 0.56, l: 560 }, { p: [[262, 860], [560, 82], [1346, 82], [1300, 250], [975, 870]], a: 0.12, b: 1.37, l: 900 },
	{ p: [[930, 250], [-760, 250]], a: 0.66, b: 1.14, l: 700 }, { p: [[560, 428], [1560, 428]], a: 1.46, b: 1.86, l: 300 }
];
/* morceau de ligne brisee entre deux distances */
G.morceau = function (p, a, b) {
	const r = []; let s = 0;
	for (let i = 1; i < p.length; i++) {
		const q = p[i - 1], w = p[i], n = Math.hypot(w[0] - q[0], w[1] - q[1]), u = G.borner((a - s) / n, 0, 1), v = G.borner((b - s) / n, 0, 1);
		if (v > u) { if (!r.length) { r.push([q[0] + (w[0] - q[0]) * u, q[1] + (w[1] - q[1]) * u]); } r.push([q[0] + (w[0] - q[0]) * v, q[1] + (w[1] - q[1]) * v]); } s += n;
	}
	return r;
};
G.longueur = p => { let s = 0; for (let i = 1; i < p.length; i++) { s += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); } return s; };
/* fuseau : pointe fine a la queue, plein a la tete */
G.fuseau = function (r, e) {
	if (r.length < 2) { return ""; } const n = r.length - 1, g = [], d = []; let s = 0; const T = G.longueur(r) || 1;
	r.forEach((q, i) => { const a = r[Math.max(0, i - 1)], b = r[Math.min(n, i + 1)], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; if (i) { s += Math.hypot(q[0] - r[i - 1][0], q[1] - r[i - 1][1]); } const w = e * (0.15 + 0.85 * s / T) / 2, x = -(b[1] - a[1]) / L * w, y = (b[0] - a[0]) / L * w; g.push((q[0] + x).toFixed(1) + " " + (q[1] + y).toFixed(1)); d.unshift((q[0] - x).toFixed(1) + " " + (q[1] - y).toFixed(1)); });
	return "M" + g.concat(d).join("L") + "Z";
};

/* ---------- un ecran qui demarre ; temps(t) dessine l'instant t ---------- */
G.EcranDepart = class {
	constructor(hote, genre) {
		const tac = genre === "gtc", H = tac ? 768 : 800, k = tac ? 2.6 : 1, l = 1.31 * k, h = 1.6 * k, x = 18, y = tac ? 40 : 16, pas = tac ? 46 : 19;
		this.g = genre; this.T = G.TEMPS[genre]; this.n = G.div(hote, "tbm960-depart", { position: "absolute", left: "0px", top: "0px", width: "1280px", height: H + "px", overflow: "hidden", background: "#000" });
		const s = G.el("svg", { viewBox: "0 0 1280 " + H, width: 1280, height: H }, this.n); s.style.position = "absolute"; s.style.left = "0px"; s.style.top = "0px";
		this.fond = G.rect(s, 0, 0, 1280, H, G.FOND_DALLE); const c = "#e6edf0";
		this.l1 = G.forme(s, G.traceTexte("INITIALIZING SYSTEM", x, y, l, h), c); this.l2 = G.forme(s, G.traceTexte("CHECKING FOR DATABASE UPDATES", x, y + pas, l, h), c);
		this.pts = []; for (let i = 0; i < 7; i++) { this.pts.push(G.forme(s, G.traceTexte(".", x + (29 + i) * 6 * l, y + pas, l, h), c)); }
		/* logo GARMIN centre : 625 points de large sur les grands ecrans, 770 sur les ecrans tactiles */
		const z = tac ? 0.568 : 0.461; this.gar = G.el("g", { transform: "translate(" + (640 - 757 * z).toFixed(1) + " " + (H / 2 - 583 * z).toFixed(1) + ") scale(" + z + ")" }, s); G.garmin(this.gar);
		if (this.T.tbm) {
			const L = G.LOGO_TBM; this.tbm = G.el("g", { transform: "translate(252 304) scale(0.488)" }, s); this.let = ["T", "B", "M"].map(q => G.forme(this.tbm, L[q], "#aebcbd", null, 0, { "fill-rule": "evenodd" })); this.rouge = G.forme(this.tbm, L.n960, "#ee1449", null, 0, { "fill-rule": "evenodd" });
			this.tr = G.TRAITS.map(q => ({ q: q, L: G.longueur(q.p), h: G.forme(this.tbm, "", "#6fc3e6", null, 0, { opacity: 0.28 }), n: G.forme(this.tbm, "", "#e9fbff") }));
		}
		this.e = {}; this.temps(-1);
	}
	op(nom, n, v) { v = Math.round(G.borner(v, 0, 1) * 50) / 50; if (this.e[nom] !== v) { this.e[nom] = v; n.setAttribute("opacity", v); n.setAttribute("visibility", v > 0 ? "inherit" : "hidden"); } }
	temps(t) {
		const T = this.T, r = (a, b) => G.borner((t - a) / (b - a), 0, 1), txt = t < T.efface;
		this.op("fond", this.fond, r(T.dalle, T.dalle + 0.3)); this.op("l1", this.l1, txt && t >= T.l1 ? 1 : 0); this.op("l2", this.l2, txt && t >= T.l2 ? 1 : 0); this.pts.forEach((p, i) => this.op("p" + i, p, txt && t >= T.pt + i ? 1 : 0));
		this.op("gar", this.gar, t < T.logo ? 0 : r(T.logo, T.logo + 0.15) * (1 - r(T.fondu, T.noir)));
		if (!this.tbm) { return; }
		const u = t - T.tbm, v = (a, b) => G.borner((u - a) / (b - a), 0, 1), fin = 1 - v(2.65, 2.9); this.op("tbm", this.tbm, u < 0 ? 0 : fin);
		if (u < 0 || !fin) { return; }
		this.op("T", this.let[0], v(0.08, 0.36)); this.op("B", this.let[1], v(0.5, 0.82)); this.op("M", this.let[2], v(0.86, 1.3)); this.op("n", this.rouge, v(1.6, 1.84));
		const b = Math.round(v(2, 2.3) * 10) / 10; if (b !== this.e.blanc) { this.e.blanc = b; const c = i => Math.round([174, 188, 189][i] + (255 - [174, 188, 189][i]) * b); this.let.forEach(n => n.setAttribute("fill", "rgb(" + c(0) + "," + c(1) + "," + c(2) + ")")); }
		this.tr.forEach((o, i) => { const q = o.q, w = (u - q.a) / (q.b - q.a), tete = w * (o.L + q.l), vu = w > 0 && w < 1; let m = ""; if (vu) { m = G.morceau(q.p, Math.max(0, tete - q.l), Math.min(o.L, tete)); } const d = vu ? G.fuseau(m, 11) : "", D = vu ? G.fuseau(m, 40) : ""; if (this.e["d" + i] !== d) { this.e["d" + i] = d; o.n.setAttribute("d", d); o.h.setAttribute("d", D); } });
	}
};
G.garmin = function (p) { const L = G.LOGO_GARMIN, b = "#f2f4f2"; G.forme(p, L.lettres, b, null, 0, { "fill-rule": "evenodd" }); G.forme(p, L.g, null, b, 49, { "stroke-linejoin": "miter" }); G.forme(p, L.triangle, "#16a6df"); G.el("circle", { cx: 1411, cy: 731, r: 14, fill: "none", stroke: b, "stroke-width": 5 }, p); G.forme(p, "M1406 739V723H1412Q1417 723 1417 728Q1417 732 1412 732H1406M1412 732L1417 739", null, b, 3.4); };

/* ---------- page d'accueil de l'ecran central ---------- */
/* date de fin de la base de navigation, donnee par le jeu : \u00ab 05DEC02JAN/26 \u00bb ou \u00ab DEC05JAN02/26 \u00bb, dernier jour valable ; perimee le lendemain */
G.finNavigation = function (s) {
	const M = "JANFEBMARAPRMAYJUNJULAUGSEPOCTNOVDEC", m = /([A-Z]{3})(\d\d?)\/(\d\d)\s*$/.exec(String(s).toUpperCase()) || null, n = m ? null : /(\d\d?)([A-Z]{3})\/(\d\d)\s*$/.exec(String(s).toUpperCase()), q = m ? [m[1], m[2], m[3]] : n ? [n[2], n[1], n[3]] : null, i = q ? M.indexOf(q[0]) : -1;
	return i < 0 || i % 3 ? NaN : Date.UTC(2000 + Number(q[2]), i / 3, Number(q[1]) + 1);
};
G.ecritDate = function (t) { const d = new Date(t), j = d.getUTCDate(); return (j < 10 ? "0" : "") + j + "-" + ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"][d.getUTCMonth()] + "-" + d.getUTCFullYear(); };
/* lignes de droite : titre, valeur, ambre. Rien n'est invente : la base de navigation et les terrains du jeu ont une date ; le sol et le relief sont ceux du jeu ;
   le G3000 du jeu n'a pas les autres bases */
G.lignesDepart = function (base) {
	let s = ""; try { s = SimVar.GetGameVarValue("FLIGHT_NAVDATA_DATE_RANGE", "string"); } catch (e) { s = ""; } const f = G.finNavigation(s), jour = (G.lire("E:ABSOLUTE TIME", "seconds") - 62135596800) * 1000, v = f === f ? "Expires " + G.ecritDate(f) : "Not Available", a = !(f > jour), non = "Not Installed";
	return [["TBM 960", "System " + base], ["Checklist File:", "TBM960 SIM " + String(G.VERSION).slice(0, 5)], ["Basemap Land:", "MSFS 2024"], ["SafeTaxi Data:", non], ["Terrain Data:", "MSFS 2024"], ["Obstacle Data:", non], ["Navigation Data:", v, a], ["Apt Directory:", v, a], ["ChartView Data:", non], ["FliteCharts Data:", non], ["IFR/VFR Charts:", non]];
};
G.ICONES = [
	p => G.forme(p, "M13 2L25 24H1Z", "#16a6df"),
	p => { G.rect(p, 2, 2, 22, 22, "#e8efe6"); G.rect(p, 4, 4, 18, 18, "#3aa53a"); G.forme(p, "M7 13L11.5 18L20 6.5", null, "#ffffff", 3.4); },
	p => { G.forme(p, "M4 2Q8 4.5 13 2Q18 4.5 22 2Q26 8 24 14Q22 21 13 25Q4 21 2 14Q0 8 4 2Z", "#dfe6ee"); G.forme(p, "M4.8 4Q9 6 13 3.8Q17 6 21.2 4L23 8H3Z", "#d23a34"); G.forme(p, "M2.8 9.4H23.2Q24 18 13 23.2Q2 18 2.8 9.4Z", "#2b62b8"); G.forme(p, "M8 12.5H12V19H8ZM14.5 12.5H18.5V19H14.5Z", null, "#ffffff", 1.8); },
	p => { G.rect(p, 1, 3, 24, 20, "#f3c61c"); G.forme(p, "M4 18.5L7.2 8L10.4 18.5M5.2 15H9.2", null, "#1a1a1a", 2); G.forme(p, "M12.5 13H21M17.5 9L21.6 13L17.5 17", null, "#1a1a1a", 2); },
	p => { G.forme(p, "M1 24L9 10L12 14L16 4L25 24Z", "#8a4a26"); G.forme(p, "M16 4L25 24H17Z", "#e0632c"); G.forme(p, "M9 10L14 24H1Z", "#c9812f"); G.forme(p, "M14.2 8.5L16 4L18 8.6L16.2 10Z", "#f5e2b8"); },
	p => { for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, c = Math.cos(a), s = Math.sin(a); G.trait(p, 13 + 4.5 * c, 13 + 4.5 * s, 13 + 11.5 * c, 13 + 11.5 * s, "#d8dde0", 2); } G.el("circle", { cx: 13, cy: 13, r: 2.2, fill: "#d8dde0" }, p); },
	p => { G.forme(p, "M13 1L25 13L13 25L1 13Z", "#c22ac8"); G.forme(p, "M13 5L21 13L13 21L5 13Z", null, "#f0a8f2", 1.6); },
	p => { G.forme(p, "M10 2L25 11L16 24L1 15Z", "#4f9fc4"); G.forme(p, "M10 2L25 11L22 15.3L7 6.3Z", "#c4e4f0"); G.forme(p, "M6 14.2L17 20.6M8 11L19 17.4", null, "#eaf6fa", 1.4); },
	p => { G.forme(p, "M2 12L13 7L24 12L13 17Z", "#b9c2c6"); G.forme(p, "M6 15V19Q13 23 20 19V15L13 18.4Z", "#8f999e"); },
	p => { G.forme(p, "M2 12L13 7L24 12L13 17Z", "#b9c2c6"); G.forme(p, "M6 15V19Q13 23 20 19V15L13 18.4Z", "#8f999e"); },
	p => { G.forme(p, "M1 4L9 7V23L1 20ZM17 7L25 4V20L17 23Z", "#9fd0b0"); G.forme(p, "M9 7L17 7V23L9 23Z", "#d7eedd"); G.forme(p, "M3 14L9 11L14 17L23 9", null, "#2f7f55", 1.8); }
];
G.PageDepart = class {
	constructor(hote, base) {
		this.base = base; this.n = G.div(hote, "tbm960-accueil", { position: "absolute", left: "0px", top: "0px", width: "1280px", height: "800px", overflow: "hidden", background: G.FOND_DALLE });
		const s = this.s = G.el("svg", { viewBox: "0 0 1280 800", width: 1280, height: 800 }, this.n); s.setAttribute("class", "tbm960-accueil-svg"); s.style.position = "absolute"; s.style.left = "0px"; s.style.top = "0px";
		const D = G.el("defs", {}, s), halo = G.el("radialGradient", { id: "tbm960-halo", gradientUnits: "userSpaceOnUse", cx: 464, cy: 385, r: 235 }, D); [[0, 0.62], [0.35, 0.36], [0.7, 0.12], [1, 0]].forEach(q => G.el("stop", { offset: q[0], "stop-color": "#dbe9ec", "stop-opacity": q[1] }, halo));
		const aile = G.el("linearGradient", { id: "tbm960-blanc", gradientUnits: "userSpaceOnUse", x1: 0, y1: 300, x2: 0, y2: 560 }, D); [[0, "#ffffff"], [1, "#d5dddd"]].forEach(q => G.el("stop", { offset: q[0], "stop-color": q[1] }, aile));
		G.el("circle", { cx: 464, cy: 385, r: 235, fill: "url(#tbm960-halo)" }, s); this.arcs(s); this.avion(s);
		const g = G.el("g", { transform: "translate(5.6 -149.5) scale(0.085)" }, s); G.garmin(G.el("g", { transform: "translate(90 1840)" }, g));
		const t = (x, y, c, f, a) => { const e = G.el("text", { x: x, y: y, "font-size": c, fill: "#e4e9ea" }, s); if (a) { e.setAttribute("text-anchor", a); } e.textContent = f; return e; };
		t(20, 757, 9.6, "Flight simulation display. Map and terrain data come from the simulator and must"); t(20, 768, 9.6, "never be used for real navigation."); t(20, 790, 9.6, "Simulated system, not made or approved by Garmin or Daher.");
		t(1260, 787, 17, "Press rightmost softkey to continue", "end");
		this.val = G.ICONES.map((f, i) => { const y = 98 + i * 56; f(G.el("g", { transform: "translate(929 " + y + ")" }, s)); G.forme(s, "M942 " + (y + 29) + "V" + (y + 38) + "H974", null, "#8b9194", 2); return [t(968, y + 17, 14, ""), t(980, y + 41, 17.6, "")]; });
	}
	/* arcs et rayons, centre 464,390 ; angles depuis le haut, sens des aiguilles */
	arcs(s) {
		const X = 464, Y = 390, c = "#c3cace", P = (r, a) => G.polaire(X, Y, r, a), arc = (r, a, b, e) => G.forme(s, G.arc(X, Y, r, a, b), null, c, e || 3), rayon = (a, r1, r2, k, e) => G.forme(s, "M" + P(r1, a) + "L" + P(r2, a), null, k || c, e || 2.4);
		arc(255, -45, 143, 4); arc(181, -48, 143); arc(108, -51, 148); arc(48, 78, 150, 2.6); arc(277, 194, 248, 3.4); arc(233, 197, 244); arc(188, 202, 237);
		rayon(-45, 84, 296, null, 2.8); [181, 255].forEach(r => G.forme(s, "M" + P(r - 8, -45) + "L" + P(r + 8, -45), null, c, 8)); rayon(41, 252, 284, null, 9);
		rayon(220, 48, 272, "#a9a3b3", 3); [188, 233, 272].forEach(r => G.forme(s, "M" + P(r - 6, 220) + "L" + P(r + 6, 220), null, "#c9c6d0", 7));
		/* texte courbe : lettres posees une a une, largeurs de notre police (milliemes de la taille) */
		const W = { W: 890, I: 265, T: 549, H: 677, E: 568, L: 501, C: 628, R: 625, O: 708, N: 673, S: 571, A: 615, B: 617, Y: 549, "&": 702, P: 542, " ": 286 }, L = [["WITH", 11, 0.95], [" ELECTRONIC STABILITY & PROTECTION", 22, 0.9]], R = 262; let a = -43;
		const tot = L.reduce((n, q) => n + q[0].split("").reduce((m, k) => m + (W[k] * q[1] * q[2]) / 1000 + 0.6, 0), 0), z = (82 * Math.PI / 180 * R) / tot;
		L.forEach(q => q[0].split("").forEach(k => { const l = ((W[k] * q[1] * q[2]) / 1000 + 0.6) * z, d = l / R * 180 / Math.PI; a += d / 2; if (k !== " ") { const e = G.el("text", { "font-size": q[1], fill: "#dfe4e6", "text-anchor": "middle", transform: "translate(" + G.polaire(X, Y, R, a) + ") rotate(" + a.toFixed(2) + ") scale(" + (q[2] * z).toFixed(3) + " 1)" }, s); e.textContent = k; } a += d / 2; }));
	}
	/* notre avion vu de dessus : contours tires de nos modeles (G.PLAN, en metres) */
	avion(s) {
		const m = 34.6, X = 464, Y = 230, P = G.PLAN, f = "url(#tbm960-blanc)", b = "#9aa6a8", c = (L, k) => L.map(q => (X - k * q[0] * m).toFixed(1) + " " + (Y - q[1] * m).toFixed(1)).join("L"), Z = (L, k, p, t, e) => G.forme(s, "M" + c(L, k) + "Z", p, t, e, { "stroke-linejoin": "round" }), L2 = L => "M" + c(L, 1) + "L" + c(L.slice().reverse(), -1) + "Z";
		[1, -1].forEach(k => { Z(P.aile, k, f, b, 0.8); Z(P.emp, k, f, b, 0.8); Z(P.echap, k, "#cfd6d7", b, 0.8); G.forme(s, "M" + c([[0.86, -4.42], [5.02, -4.21], [5.02, -4.6]], k), null, "#a9b5b7", 1); G.forme(s, "M" + c([[5.08, -4.6], [5.08, -4.2], [6.2, -4.14]], k), null, "#a9b5b7", 1); G.forme(s, "M" + c([[0.2, -9.62], [2.48, -9.5]], k), null, "#a9b5b7", 1); });
		Z(P.radar, 1, f, b, 0.8); G.forme(s, L2(P.corps), f, b, 0.8); G.forme(s, L2(P.cone.slice().reverse()), "#eef2f2", b, 0.8);
		G.forme(s, "M" + c([[0, -7.3], [0.062, -8.6], [0.062, -10.2], [0, -10.3], [-0.062, -10.2], [-0.062, -8.6]], 1) + "Z", "#ffffff", "#aab5b7", 0.8);
		[1, -1].forEach(k => { Z([[0.025, -2.44], [0.27, -2.5], [0.47, -2.72], [0.585, -3.12], [0.36, -3.2], [0.025, -3.16]], k, "#1c2326"); Z([[0.6, -3.2], [0.645, -3.22], [0.645, -3.66], [0.6, -3.62]], k, "#2c3538"); [-4.2, -4.85, -5.5, -6.1].forEach((z, i) => Z([[0.6, z], [0.645, z], [0.63 - i * 0.004, z - 0.36], [0.585, z - 0.36]], k, "#3a4548")); });
	}
	/* a chaque ouverture : valeurs du moment */
	ouvre() { G.lignesDepart(this.base).forEach((q, i) => { const v = this.val[i], c = q[2] ? G.C.jaune : "#e4e9ea"; v[0].textContent = q[0]; v[1].textContent = q[1]; v.forEach(e => e.setAttribute("fill", c)); }); }
};

/* ---------- branchement dans la page du jeu ----------
   etats de la page : 0 eteint, 1 demarrage, 2 page d'accueil, 3 marche */
G.Depart = class {
	constructor(bus, genre, base) {
		this.g = genre; this.base = base; this.inst = null; this.essais = 0; this.etat = undefined; this.t0 = 0; this.t = -1; this.ecran = null; this.page = null; this.fini = 0; this.calme = 0; this.adc = []; this.trop = false; const s = bus.getSubscriber(); let t = null;
		if (genre === "mfd") { s.on("avionics_global_power").handle(G.sur("courant general", e => { if (e && e.previous === false && e.current === true && G.lire("SIM ON GROUND", "bool") > 0.5) { this.calme = Math.max(G.TEMPS.mfd.fin, G.TEMPS.pfd.fin + G.DECALAGE.PFD_2); } else if (e && e.current === false) { this.calme = 0; } })); }
		s.on("realTime").handle(G.sur("mise sous tension", h => { const dt = t === null ? 0 : G.borner((h - t) / 1000, 0, 60); t = h; this.maj(h, dt); }));
	}
	/* page du jeu : reperes cherches pendant la premiere minute, sinon on la laisse faire */
	branche() {
		if (this.trop) { return false; } if (++this.essais > 3000) { this.trop = true; G.erreur("mise sous tension", "reperes de la page du jeu introuvables, son logo est garde"); return false; }
		const e = document.querySelector("wtg3000-" + this.g), i = e && e.fsInstrument, c = document.querySelector("." + this.g + "-boot-splash"); if (!i || !c) { return false; }
		if (typeof i.getBootDuration !== "function" || !i.avionicsStatus || typeof i.avionicsStatus.get !== "function") { this.essais = 3000; return false; }
		this.uid = this.g.toUpperCase() + "_" + (this.g === "mfd" ? 1 : Number(e.instrumentIndex) || 1); this.d = G.DECALAGE[this.uid] || 0; this.ecran = new G.EcranDepart(c, this.g);
		const a = this.g === "mfd" && document.querySelector(".startup-screen"); if (a) { this.page = new G.PageDepart(a, this.base); }
		i.getBootDuration = () => (G.TEMPS[this.g].fin + this.d) * 1000; if (typeof garmin.AdcSystem === "function" && Array.isArray(i.systems)) { this.adc = i.systems.filter(x => x instanceof garmin.AdcSystem && x.initializationTime === 15000); }
		this.inst = i; this.marque(); return true;
	}
	maj(h, dt) {
		this.calme = Math.max(0, this.calme - dt); if (!this.inst && !this.branche()) { return; }
		const q = this.inst.avionicsStatus.get(), e = q ? q.current : undefined;
		if (e !== this.etat) { if (e === 1) { this.t0 = h; } if (e === 2 && this.page) { this.page.ouvre(); } if (e === 3 || e === 0) { this.fini = 0; } this.etat = e; this.marque(); }
		/* centrale air : 23 s au lieu de 15 apres un courant coupe, pour que les ecrans pilotes s'allument vitesse et altitude barrees comme sur la figure 1-16 du guide [E] ;
		   duree d'origine rendue ensuite, pour un disjoncteur renfonce en vol */
		if (e === 3) { this.fini += dt; } const v = e !== undefined && (e !== 3 || this.fini < 8) && G.lire("SIM ON GROUND", "bool") > 0.5 ? 23000 : 15000; if (v !== this.air) { this.air = v; this.adc.forEach(x => { x.initializationTime = v; }); }
		if (e === 1) { this.t = (h - this.t0) / 1000 - this.d; this.ecran.temps(this.t); } else if (this.t !== -1) { this.t = -1; this.ecran.temps(-1); }
	}
	/* nos reperes sont reposes a chaque changement d'etat, au cas ou la page du jeu reecrirait ses classes */
	marque() { [this.ecran, this.page].forEach(x => { const p = x && x.n.parentElement; if (p) { p.classList.add("tbm960-a-nous"); } }); }
	/* vrai pendant la sequence qui suit le retour du courant general, au sol : les messages entrent deja vus et rien ne sonne */
	muet() { return this.calme > 0; }
};

/* ---------- \u00ab NO TRK/HDG \u00bb sur les cartes tant qu'aucune centrale ne donne le cap et que l'avion ne bouge pas ---------- */
G.SansCap = class {
	constructor(bus) { this.v = {}; this.oui = false; const s = bus.getSubscriber(); [1, 2].forEach(n => s.on("ahrs_heading_data_valid_" + n).handle(b => { this.v[n] = b; })); this.c = new G.Cadence(0.5); G.boucle(bus, "cap des cartes", dt => { if (this.c.maj(dt)) { this.maj(); } }); }
	maj() { const o = this.v[1] === false && this.v[2] === false && G.lire("GROUND VELOCITY", "knots") < 5; if (o !== this.oui) { this.oui = o; document.documentElement.classList.toggle("tbm960-sans-cap", o); } }
};
G.styleDepart = function () {
	if (document.getElementById("tbm960-depart-style")) { return; } const s = document.createElement("style"); s.id = "tbm960-depart-style";
	s.textContent = ".tbm960-a-nous{background:#000!important}.tbm960-a-nous>*:not(.tbm960-depart):not(.tbm960-accueil){display:none!important}.tbm960-accueil text{font-family:'TBM960 Ecran';white-space:pre}"
		+ ".tbm960-sans-cap .traffic-map::after,.tbm960-sans-cap .nav-map::after{content:'NO TRK/HDG';position:absolute;left:50%;top:50%;z-index:20;padding:0px 4px;font-size:24px;line-height:28px;white-space:nowrap;color:#ffff00;background:rgba(0,0,0,0.75);transform:translate(-50%,-50%)}.tbm960-sans-cap .traffic-map::after{transform:translate(-50%,-150%)}";
	document.head.appendChild(s);
};

/* ================ 46_liste ================ */
/* 46_liste.js : listes de controle de l'ecran central. Bouton CHECK des volants, et veille du gestionnaire des coches de la page du jeu.
   Manuel : le bouton du volant sert a valider les lignes, rien d'autre (\u00ab items acknowledgment function only \u00bb). Il ne decoche donc jamais : une ligne deja
   verte est passee. En bas de liste, il ouvre la liste suivante, comme la molette [E].
   Un appui publie le meme ordre que la molette de l'ecran tactile ; la page du jeu coche la ligne et passe elle-meme a la suivante. */
G.Listes = class {
	constructor(bus, common) {
		this.bus = bus; this.pub = bus.getPublisher(); this.n = 0; this.endormi = 0; this.sans = 0; this.reveils = 0; this.S = {}; this.dernier = 0; const I = common.DisplayPaneIndex, s = bus.getSubscriber(); this.V = [I.LeftMfd, I.RightMfd, I.LeftPfd, I.RightPfd];
		this.R = {}; this.V.forEach(v => { const r = common.DisplayPanesUserSettings.getDisplayPaneManager(bus, v); this.R[v] = [r.getSetting("displayPaneView"), r.getSetting("displayPaneVisible")]; const e = this.S[v] = { g: -1, l: -1, b: -1, i: -1 };
			s.on("checklist_pane_selected_group_index_" + v).handle(x => { e.g = x; }); s.on("checklist_pane_selected_list_index_" + v).handle(x => { e.l = x; }); s.on("checklist_pane_selected_item_index_" + v).handle(x => { e.i = x; });
			s.on("checklist_pane_selected_branch_stack_" + v).handle(x => { e.b = x && x.length ? x[x.length - 1].branchIndex : -1; }); });
		/* volet de la derniere manoeuvre : c'est lui que le volant suit si deux volets montrent une liste */
		s.on("display_pane_view_event").handle(G.sur("listes, volet", e => { if (e && /^display_pane_checklist_/.test(e.eventType)) { this.dernier = e.displayPaneIndex; } }));
		s.on("hEvent").handle(G.sur("bouton CHECK", h => { if (h === "TBM960_CHECK") { this.valide(); } }));
		G.boucle(bus, "listes", dt => this.veille(dt));
	}
	page() { const e = document.querySelector("wtg3000-mfd"); return e && e.fsInstrument || null; }
	volet() { const L = this.V.filter(v => this.R[v][0].value === "checklist" && this.R[v][1].value !== false); return L.indexOf(this.dernier) >= 0 ? this.dernier : L.length ? L[0] : -1; }
	/* ligne encadree : null au pied de la liste ou si l'etat n'est pas lisible */
	ligne(v) {
		const p = this.page(), e = this.S[v], st = p && p.checklistStateProvider && p.checklistStateProvider.state, l = st && e.i >= 0 && st.groups[e.g] && st.groups[e.g].lists[e.l]; if (!l) { return null; }
		return (e.b >= 0 && l.branches[e.b] ? l.branches[e.b].items : l.items)[e.i] || null;
	}
	valide() {
		const p = this.page(), a = p && p.avionicsStatus && p.avionicsStatus.get && p.avionicsStatus.get(); if (a && a.current !== 3) { return; }        /* ecran pas encore en marche : on ne coche rien a l'aveugle */
		const v = this.volet(); if (v < 0) { return; } this.reveille(); const q = this.ligne(v), fait = !!(q && q.isCompleted && q.isCompleted.get()); this.n++;
		this.pub.pub("display_pane_view_event", { displayPaneIndex: v, eventType: fait ? "display_pane_checklist_next" : "display_pane_checklist_push", eventData: undefined }, true, false);
	}
	/* La page du jeu reveille son gestionnaire tout a la fin de la mise sous tension. Si une etape d'avant echoue, il dort : la liste s'affiche, la ligne
	   s'encadre, et aucun appui ne coche, sans un mot. On le reveille alors nous-memes. Une demi-seconde d'attente laisse passer la mise sous tension normale. */
	veille(dt) { this.sans = this.dort() ? this.sans + dt : 0; if (this.sans > 0.5) { this.reveille(); } }
	dort() { const p = this.page(), m = p && p.checklistManager; return !!(m && m.isAwake === false && typeof m.wake === "function" && p.avionicsGlobalPowerState === true); }
	reveille() { if (this.dort()) { this.page().checklistManager.wake(); this.reveils++; this.sans = 0; G.erreur("listes", "gestionnaire des coches endormi sous tension, reveille"); } }
};

/* ================ 90_commun ================ */
/* 90_commun.js : ce que nos trois greffons ont en commun une fois dans le jeu */
G.erreur = function (ou, e) { const c = ou + " : " + (e && e.message || e); if (!G.defauts[c] && Object.keys(G.defauts).length < 60) { G.defauts[c] = 1; console.error("TBM960, " + c + "\n" + (e && e.stack || "")); } };
/* une fonction a nous qui echoue ne doit jamais arreter la page du jeu */
G.sur = function (ou, f, secours) { return function () { try { return f.apply(this, arguments); } catch (e) { G.erreur(ou, e); return secours; } }; };
/* boutons de defilement des alarmes, page d'accueil PFD des ecrans tactiles : memes sujets que la base, un par ecran pilote */
G.ecouteDefile = function (bus, L, bouge) { const s = bus.getSubscriber(); L.forEach(n => { s.on("cas_scroll_up_" + n).handle(G.sur("alarmes, monter", () => bouge(-1))); s.on("cas_scroll_down_" + n).handle(G.sur("alarmes, descendre", () => bouge(1))); }); };
/* meme protection pour les methodes que la page du jeu appelle elle-meme : une erreur a nous est ecrite dans la console, la page continue sans nous */
G.protege = function (C, noms) { noms.forEach(n => { C.prototype[n] = G.sur(n, C.prototype[n], n.slice(0, 6) === "render" ? null : undefined); }); return C; };
G.boucle = function (bus, ou, f) {
	let t0 = null;
	bus.getSubscriber().on("realTime").handle(t => { const dt = t0 === null ? 0.05 : G.borner((t - t0) / 1000, 0, 0.5); t0 = t; try { f(dt); } catch (e) { G.erreur(ou, e); } });
};
/* etat de l'ecran, envoye toutes les trois secondes aux ecrans tactiles (page Display Status) : version de nos pages, version de la page du jeu, images par
   seconde, erreurs (les notres, et celles que la page du jeu laisse echapper). Un ecran dont le greffon n'est pas charge n'envoie rien, et cela se voit */
G.statut = function (bus, common, nom) {
	const p = bus.getPublisher(), base = String(common.G3000Version && common.G3000Version.VERSION || "?"); let t = 0, n = 0;
	/* le bus du jeu avale les erreurs de ses abonnes et ne les ecrit que dans la console : on les note aussi, sans la donnee, qui change a chaque fois */
	if (!console.error.tbm960) { const vieux = console.error; console.error = function () { try { const m = /^EventBus: error in handler: (.*?)\. topic: (\w+)/.exec(String(arguments[0])); if (m) { const c = "bus " + m[2] + " : " + m[1]; if (!G.defauts[c] && Object.keys(G.defauts).length < 60) { G.defauts[c] = 1; } } } catch (x) { /* jamais d'erreur en notant une erreur */ } return vieux.apply(console, arguments); }; console.error.tbm960 = true; }
	window.addEventListener("error", e => { if (e && e.message) { G.erreur("page", e.message + ", " + String(e.filename || "").split("/").pop() + " " + e.lineno); } });
	G.boucle(bus, "etat", dt => { n++; t += dt; if (t < 3) { return; } const L = Object.keys(G.defauts); p.pub("tbm960_etat", { ecran: nom, version: G.VERSION || "?", base: base, ips: Math.round(n / t), nb: L.length, err: L.slice(0, 6).map(s => s.slice(0, 210)) }, true, false); t = 0; n = 0; });
};
/* boite noire des commandes : derniers ordres du poste recus par cet ecran (touches, boutons et molettes ; le jeu les envoie par leur nom a toutes les pages).
   Quand une commande semble sans effet, elle dit si l'ordre est arrive : page Display Status, ou lecture de greffon.commandes dans l'outil du kit */
G.Commandes = class {
	constructor(bus) { this.n = 0; this.L = []; bus.getSubscriber().on("hEvent").handle(G.sur("commandes", h => { if (/^(AS3000|TBM960)_/.test(h)) { this.n++; this.L.push([Date.now(), h]); if (this.L.length > 12) { this.L.shift(); } } })); }
	/* dernier ordre, nombre de fois de suite, age : \u00ab PFD 1 BARO INC x3, 12 s ago \u00bb */
	dernier() { const k = this.L.length; if (!k) { return ""; } const q = this.L[k - 1]; let i = k; while (i > 0 && this.L[i - 1][1] === q[1]) { i--; } return q[1].replace(/^(AS3000|TBM960)_/, "").replace(/_/g, " ") + (k - i > 1 ? " x" + (k - i) : "") + ", " + Math.max(0, Math.round((Date.now() - q[0]) / 1000)) + " s ago"; }
};
/* source de navigation au depart. La page du jeu ne la remet sur FMS qu'a une vraie mise sous tension : un vol commence au sol, courant deja mis, garde le reglage
   du fichier de depart du jeu, NAV 1. Une seule fois, a la prise en main ; en vol, rien n'est change (un vol sauvegarde peut etre sur un ILS) [E] */
G.SourceDepart = class {
	constructor(sdk, pub, enJeu) { this.sdk = sdk; this.pub = pub; this.enJeu = enJeu; this.fait = false; }
	maj() {
		if (this.fait || !this.enJeu()) { return; } this.fait = true;
		const courant = G.lire("CIRCUIT ON:" + G.num("circuit", "Circuit_MFD"), "bool") > 0.5;
		if (courant && G.lire("SIM ON GROUND", "bool") > 0.5 && !(G.lire("GPS DRIVES NAV1", "bool") > 0.5) && this.sdk.NavSourceType) { this.pub.pub("cdi_src_set", { type: this.sdk.NavSourceType.Gps, index: 1 }, true, true); }
	}
};
/* vrai quand le joueur a l'avion en main (apres \u00ab Ready to fly \u00bb). Sans cette information, on repond toujours oui */
G.enJeu = function (sdk) { let e = null; try { e = sdk.GameStateProvider.get(); } catch (x) { e = null; } return () => !e || typeof GameState === "undefined" || e.get() === GameState.ingame; };
/* cadence : vrai une fois toutes les p secondes */
G.Cadence = class { constructor(p) { this.p = p; this.t = p; } maj(dt) { this.t += dt; if (this.t < this.p) { return false; } this.t = 0; return true; } };
/* element HTML a nous, pose dans la page du jeu */
G.hote = function (sdk, style, monte) {
	const F = sdk.FSComponent, r = F.createRef();
	class Hote extends sdk.DisplayComponent {
		render() { return F.buildComponent("div", { ref: r, class: "tbm960-hote", style: style }); }
		onAfterRender() { try { monte(r.instance); } catch (e) { G.erreur("montage", e); } }
	}
	return F.buildComponent(Hote, {});
};
/* destination du plan de vol : nom et altitude du terrain, en pieds */
G.Destination = class {
	constructor(sdk, fms, chargeur) { this.sdk = sdk; this.fms = fms; this.c = chargeur; this.cle = ""; this.r = null; }
	maj() {
		let d = null; try { const p = this.fms.hasPrimaryFlightPlan() ? this.fms.getPrimaryFlightPlan() : null; d = p && p.destinationAirportIcao || null; } catch (e) { G.erreur("plan de vol", e); }
		const cle = d && d.ident ? d.type + "/" + d.region + "/" + d.ident : ""; if (cle === this.cle) { return this.r; }
		this.cle = cle; this.r = null;
		if (cle) { this.c.getFacility(this.sdk.FacilityType.Airport, d).then(a => { if (this.cle === cle && a) { this.r = { nom: d.ident, alt: Math.round(a.altitude * 3.28084) }; } }).catch(e => G.erreur("terrain " + d.ident, e)); }
		return this.r;
	}
};
/* pages de l'ecran central, montrables aussi dans le volet d'un ecran pilote. etat : { m, vues } tenu par le greffon */
G.VUES = [["tbm960-moteur", "Fuel and Powerplant", "SynMoteur"], ["tbm960-electricite", "Electrical", "SynElec"], ["tbm960-avion", "Airplane", "SynAvion"], ["tbm960-air", "Air and Ice Protection", "SynAir"]];
G.inscritVues = function (sdk, common, fabrique, etat) {
	const F = sdk.FSComponent;
	class Vue extends common.DisplayPaneView {
		constructor(p) { super(p); this.r = F.createRef(); this.page = null; this.l = 0; }
		onAfterRender() { this._title.set(this.props.titre); }
		/* la page n'est dessinee qu'a sa premiere ouverture */
		taille(l) { try { if (!this.page) { this.page = new G[this.props.dessin](this.r.instance, l); } this.page.ecran(l); this.l = l; } catch (e) { G.erreur("page " + this.props.titre, e); } }
		onResume(t, l) { this.taille(l); this.t = null; etat.vues.add(this); }
		onResize(t, l) { this.taille(l); }
		onPause() { etat.vues.delete(this); }
		onUpdate(t) { const dt = this.t === null ? 0.05 : G.borner((t - this.t) / 1000, 0, 0.5); this.t = t; if (this.page) { try { this.page.maj(etat.m, dt); } catch (e) { G.erreur("page " + this.props.titre, e); } } }
		render() { return F.buildComponent("div", { ref: this.r, class: "tbm960-page", style: "position:absolute;left:0px;top:0px;width:100%;height:100%;background:#000;overflow:hidden" }); }
	}
	G.VUES.forEach(v => fabrique.registerView(v[0], index => F.buildComponent(Vue, { index: index, titre: v[1], dessin: v[2] })));
};
/* luminosite des cinq ecrans : reglage 0 = AUTO, sinon 5 a 100 % ; la page du jeu ne fait que lire ces variables, c'est a l'avion de les ecrire.
   AUTO : capteur de lumiere du jeu, 0 a 4 000 (documentation du SDK 2024, instruments prets a poser) */
G.ECRANS = [["pfd1", "LUM_PFD1", "Pfd_Backlight_1"], ["mfd", "LUM_MFD", "Mfd_Backlight_1"], ["pfd2", "LUM_PFD2", "Pfd_Backlight_2"], ["gtc1", "LUM_GTC1", "Gtc_Backlight_1"], ["gtc2", "LUM_GTC2", "Gtc_Backlight_2"]];
G.Luminosite = class {
	constructor() { this.e = {}; this.a = null; }
	maj(dt) {
		const c = G.borner(G.lire("AMBIENT LIGHT SENSOR", "number") / 4000, 0, 1), v = 0.02 + 0.98 * c;
		this.a = this.a === null ? v : this.a + (v - this.a) * G.borner(dt / 1.5, 0, 1);        /* l'oeil et le vrai ecran s'adaptent en une seconde ou deux [E] */
		const mets = (n, x) => { x = Math.round(x * 1000) / 1000; if (this.e[n] !== x) { this.e[n] = x; G.ecrire("L:1:WTG3000_" + n, "number", x); } };
		mets("Auto_Backlight", this.a); G.ECRANS.forEach(q => { const r = G.L(q[1]); mets(q[2], r > 0 ? G.borner(r, 5, 100) / 100 : this.a); });
	}
};

/* ================ 91_mfd ================ */
/* 91_mfd.js : greffon de l'ecran central. Il porte la bande moteur, les messages, nos quatre pages, les distances de piste et les protections */
class Tbm960Mfd extends mfd.AbstractG3000MfdPlugin {
	onInstalled() { G.statut(this.binder.bus, common, "mfd"); G.style(G.ADRESSE); G.styleDepart(); this.depart = new G.Depart(this.binder.bus, "mfd", String(common.G3000Version && common.G3000Version.VERSION || "?")); this.sansCap = new G.SansCap(this.binder.bus); this.lec = new G.Lecture("MFD"); this.etat = { m: this.lec.m, vues: new Set() }; this.bande = null; this.commandes = new G.Commandes(this.binder.bus); G.sur("listes", () => { this.listes = new G.Listes(this.binder.bus, common); })(); }
	onInit() {
		const b = this.binder, m = this.lec.m, cas = new G.MoteurCas(new G.EnvoiCas(sdk, b.bus), G.enJeu(sdk)), dest = new G.Destination(sdk, b.fms, b.facLoader), lum = new G.Luminosite(), lent = new G.Cadence(1), cinq = new G.Cadence(0.2), esp = common.EspUserSettings ? common.EspUserSettings.getManager(b.bus).getSetting("espEnabled") : { value: true };
		const defile = new G.Defile(), pub = b.bus.getPublisher(), sons = new G.Sons(); let sens = -1; m.casDepuis = 0; this.source = new G.SourceDepart(sdk, pub, G.enJeu(sdk));
		G.ecouteDefile(b.bus, [1, 2], s => { if (this.bande) { m.casDepuis = G.borner(m.casDepuis + s, 0, Math.max(0, m.cas.length - this.bande.casMax)); } });
		G.sur("sons", () => sons.branche())(); G.boucle(b.bus, "sons", dt => sons.maj(dt, m.sansAudio || this.depart.muet()));
		G.boucle(b.bus, "ecran central", dt => {
			this.lec.maj(dt); m.espOff = esp.value === false ? 1 : 0; cas.silence = this.depart.muet(); cas.maj(m, dt);
			if (cinq.maj(dt)) {
				m.cas = G.listeCas(sdk, b.casSystem); lum.maj(0.2); this.source.maj();
				if (this.bande) {
					const p = this.bande.casMax; m.casDepuis = defile.maj(m.cas, m.casDepuis, p); const s = (m.casDepuis > 0 ? 2 : 0) + (m.cas.length - p > m.casDepuis ? 1 : 0);
					if (s !== sens) { sens = s; [1, 2].forEach(n => { pub.pub("cas_scroll_up_enable_" + n, s > 1, true, true); pub.pub("cas_scroll_down_enable_" + n, s % 2 === 1, true, true); }); }
				}
			}
			if (lent.maj(dt)) { this.lec.fms = dest.maj(); this.lec.ecritLfe(); }
			if (this.bande) { this.bande.maj(m, dt); }
		});
		/* copie de secours de la memoire du poste */
		G.sur("memoire du poste", () => { const me = this.memoire = new G.Memoire(G.magasinJeu(sdk, "TBM960_MEMOIRE_POSTE")); G.boucle(b.bus, "memoire du poste", dt => me.maj(dt)); })();
		/* automanette : sa boucle a elle, une erreur ici n'arrete ni la bande moteur ni les messages */
		G.sur("automanette", () => { const at = this.automanette = new G.AutomanetteJeu(sdk, common, b.bus); G.boucle(b.bus, "automanette", dt => at.maj(dt, m)); })();
		G.sur("radar", () => { const rv = this.radar = new G.RadarVol(common, b.bus); G.boucle(b.bus, "radar", dt => rv.maj(dt)); })();
		G.sur("moteur du radar", () => { this.imagesRadar = G.moteurRadar(common, b.bus, "mfd"); })();
	}
	renderEis() { return G.hote(sdk, "position:absolute;left:0px;top:0px;width:280px;height:800px;background:#000;overflow:hidden", e => { this.bande = new G.Bande(e); }); }
	registerDisplayPaneViews(fabrique) { G.inscritVues(sdk, common, fabrique, this.etat); }
	/* a la mise sous tension : carte a gauche, trafic a droite (guide Garmin du TBM 930, p. 32, et film du 960) */
	getDisplayPanePowerOnOptions() { const I = common.DisplayPaneIndex, k = {}; k[I.LeftMfd] = { displayKey: "navigation-map" }; k[I.RightMfd] = { displayKey: "traffic-map" }; return { powerOnViewKeys: k }; }
	getToldModule() { return G.moduleTold(sdk); }
	/* protections de vol : tangage, roulis, grande vitesse et incidence [p252]. Le manuel du 960 n'en donne pas les seuils. Roulis 45 et 30, tangage + 20 et - 22 :
	   ceux du 930 [E]. Grande vitesse : au-dela de VMO, 266 kt [p38], effort croissant puis constant [E]. Incidence : 0,90 du chemin entre portance nulle et
	   decrochage, comme les chiffres rouges de l'ecran pilote [E]. Le jeu prend le tangage positif vers le bas : un effort negatif leve le nez.
	   La force n'agit sur les commandes que si les gabarits ESP sont poses dans le modele (voir CONCEPTION.md).
	   Une classe absente d'un G3000 plus ancien est laissee de cote : une exception ici arreterait l'ecran central. */
	getEspDefinition() {
		const L = sdk.MathUtils.lerp, C = sdk.MathUtils.clamp, g = garmin, F = [], pose = (K, id, o) => { if (typeof K === "function") { F.push(() => new K(id, o)); } }, inc = this.inc = { e: NaN, d: NaN, s: NaN };
		pose(g.EspRollModule, "roll", { engageRoll: 45, disengageRoll: 30, canEngageWhenAglInvalid: true, getForceToApply: d => -Math.sign(d.roll) * L(Math.abs(d.roll), 30, 60, 0.1, 0.3, true, true) });
		pose(g.EspPitchModule, "pitch-up", { exceedDirection: "up", engagePitch: -20, disengagePitch: -15, canEngageWhenAglInvalid: false, getForceToApply: d => C(L(d.pitch, -15, -25, 0.1, 0.3, true, true) - 0.02 * d.pitchRate, 0.1, 0.3) });
		pose(g.EspPitchModule, "pitch-down", { exceedDirection: "down", engagePitch: 22, disengagePitch: 12, canEngageWhenAglInvalid: true, getForceToApply: d => C(L(d.pitch, 12, 27, -0.1, -0.3, true, true) - 0.02 * d.pitchRate, -0.3, -0.1) });
		pose(g.EspAirspeedModule, "vitesse", { exceedDirection: "high", engageIas: 268, disengageIas: 264, canEngageWhenAglInvalid: true, getForceToApply: d => C(L(d.ias, 264, 281, -0.1, -0.3, true, true) - 0.02 * d.pitchRate, -0.3, -0.05) });
		pose(g.EspAoaModule, "incidence", { engageAoa: { get: () => inc.e }, disengageAoa: { get: () => inc.d }, canEngageWhenAglInvalid: false, getForceToApply: d => C(L(d.aoa, inc.d, inc.s, 0.1, 0.3, true, true) - 0.02 * d.pitchRate, 0.05, 0.3) });
		if (!F.length) { return undefined; }
		return { armAglThreshold: 220, disarmAglThreshold: 200, canArmWhenAglInvalid: true, armMinPitchLimit: -50, armMaxPitchLimit: 50, armRollLimit: 75, pitchAxisMaxForceUp: 0.3, pitchAxisMaxForceDown: 0.3, rollAxisMaxForce: 0.3, engagementTimeWindow: 20, omitControlInputManager: true, moduleFactories: F };
	}
	/* seuils d'incidence, en degres : portance nulle et decrochage du vol simule, relus chaque seconde (ils changent avec les volets) */
	majIncidence() { const z = G.lire("ZERO LIFT ALPHA", "degrees"), s = G.lire("STALL ALPHA", "degrees"), i = this.inc; if (!i) { return; } if (s > z + 1) { i.e = z + 0.9 * (s - z); i.d = z + 0.85 * (s - z); i.s = s; } else { i.e = i.d = i.s = NaN; } }
	onEspCreated(esp) {
		const bus = this.binder.bus, pub = bus.getPublisher(), M = garmin.EspOperatingMode, av = {}, dit = (n, v) => { if (!(av[n] === v || (av[n] !== av[n] && v !== v)) || !(n in av)) { av[n] = v; pub.pub(n, v, true, true); } };
		esp.pitchAxisForce.sub(f => G.ecrire("L:1:Esp_Pitch_Control_Axis_Force", "number", -f), true); esp.rollAxisForce.sub(f => G.ecrire("L:1:Esp_Roll_Control_Axis_Force", "number", -f), true);
		const c = new G.Cadence(0.1), l = new G.Cadence(1);
		G.boucle(bus, "protections", dt => {
			if (l.maj(dt)) { this.majIncidence(); }
			if (!c.maj(dt)) { return; } esp.setFailed(!!this.lec.m.espPanne); const r = esp.getModule("roll"), a = r && esp.operatingMode.get() === M.Armed ? r.getEngageData() : null;
			dit("tbm960_esp_roulis_gauche", a ? (a.engageMode === "left" ? a.disengageRoll : a.engageRoll) : NaN); dit("tbm960_esp_roulis_droite", a ? (a.engageMode === "right" ? a.disengageRoll : a.engageRoll) : NaN);
		});
	}
}
sdk.registerPlugin(G.protege(Tbm960Mfd, ["onInstalled", "onInit", "renderEis", "registerDisplayPaneViews", "getDisplayPanePowerOnOptions", "getToldModule", "getEspDefinition", "onEspCreated"]));

})(msfssdk, garminsdk, wtg3000common, wtg3000mfd);
