/* TBM960_GTC.js : greffon du TBM 960 pour le G3000 v2 du jeu. Assemble par outils/assemble.py : ne pas modifier ici, mais dans greffons/src. */
(function (sdk, garmin, common, gtc) {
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

/* ================ 40_gtc ================ */
/* 40_gtc.js : nos pages tactiles. Zone utile 990 x 768, titre compris (la page du jeu dessine le titre, la barre de boutons et les etiquettes).
   Aspect : photos du vrai GTC (fond noir, lisere clair, reflet bleu-vert en haut, double lisere turquoise quand le volet montre deja la page).
   Les pages parlent au simulateur par sv : sv.va(cle), sv.volet(cle de vue, cle de page), sv.voletEst(cle), sv.lit(nom), sv.ecrit(nom, valeur), sv.reglage(...) */
G.styleGtc = function () {
	if (document.getElementById("tbm960-style-gtc")) { return; }
	const s = document.createElement("style"); s.id = "tbm960-style-gtc";
	s.textContent = ".tbm-g{position:absolute;left:0;top:0;width:990px;height:768px;font-family:'TBM960 Ecran';color:#fff}"
		+ ".tbm-g svg{position:absolute;overflow:visible;pointer-events:none}.tbm-g text{font-family:'TBM960 Ecran';white-space:pre}"
		+ ".tbm-b{position:absolute;box-sizing:border-box;border:2px solid #cfe5e3;border-radius:4px;overflow:hidden;background:linear-gradient(#3b7c8c 0%,#17414c 6%,#061317 13%,#000 20%,#000 100%)}"
		+ ".tbm-b.appui{background:linear-gradient(#73ccf2 0%,#3e9cce 6%,#167ab4 12%,#0061a0 20%,#005594 87%,#004482 100%)}"
		+ ".tbm-b.choisi{border-color:#8ff7f0;box-shadow:0 0 0 3px #17b5ab inset}"
		+ ".tbm-b.inactif{opacity:.38}"
		+ ".tbm-b .l{position:absolute;left:0;width:100%;text-align:center;white-space:pre;line-height:1.12;pointer-events:none;text-shadow:0 0 2px #000}"
		+ ".tbm-b .v{color:#00ffff}.tbm-b .z{position:absolute;left:25%;width:50%;height:7px;border-radius:3px;background:#5a5a5a;pointer-events:none}.tbm-b .z.on{background:#00e000}"
		+ ".tbm-c{position:absolute;box-sizing:border-box;border:2px solid #6f8f92;border-radius:5px;background:linear-gradient(#16303a 0%,#050c0f 7%,#000 12%)}"
		+ ".tbm-c .ti{position:absolute;left:0;top:8px;width:100%;text-align:center;font-size:28px}"
		+ ".tbm-t{position:absolute;white-space:pre;line-height:1.1}";
	document.head.appendChild(s);
};
/* bouton : o = { x, y, l, h, t texte, p taille, i dessin, v valeur bleue, z temoin vert, f action } */
G.Bouton = class {
	constructor(parent, o) {
		this.o = o; const b = this.n = G.div(parent, "tbm-b", { left: o.x + "px", top: o.y + "px", width: o.l + "px", height: o.h + "px" });
		const p = o.p || 29, lignes = (o.t || "").split("\n").length, bas = o.i ? (lignes > 1 ? 9 : 24) : 0;
		if (o.i) { const w = lignes > 1 ? 132 : 152, s = G.el("svg", { viewBox: "0 0 120 72", width: w, height: w * 0.6 }, b); s.style.left = (o.l - 4 - w) / 2 + "px"; s.style.top = (lignes > 1 ? 4 : 13) + "px"; G.ICO[o.i](s); this.svg = s; }
		this.t = G.div(b, "l", o.i ? { bottom: bas + "px", fontSize: p + "px" } : { fontSize: p + "px" }); this.t.textContent = o.t || "";
		if (!o.i) { const n = lignes + (o.v !== undefined ? 1 : 0); this.t.style.top = (o.h - 4 - n * p * 1.12 - (o.z ? 12 : 0)) / 2 + "px"; }
		if (o.v !== undefined) { this.v = G.div(b, "l v", { fontSize: (o.pv || p) + "px", top: (o.h - 4 - (lignes + 1) * p * 1.12) / 2 + lignes * p * 1.12 + "px" }); this.v.textContent = o.v; }
		if (o.z) { this.z = G.div(b, "z", { bottom: "12px" }); }
		this.actif = true; this.e = {}; let bas2 = false;
		b.addEventListener("mousedown", () => { if (this.actif) { bas2 = true; b.classList.add("appui"); } });
		b.addEventListener("mouseleave", () => { bas2 = false; b.classList.remove("appui"); });
		b.addEventListener("mouseup", () => { if (bas2) { bas2 = false; b.classList.remove("appui"); if (this.actif && o.f) { o.f(this); } } });
	}
	classe(c, oui) { if (this.e[c] !== !!oui) { this.e[c] = !!oui; this.n.classList.toggle(c, !!oui); } return this; }
	choisi(oui) { return this.classe("choisi", oui); }
	activer(oui) { this.actif = !!oui; return this.classe("inactif", !oui); }
	allume(oui) { if (this.z && this.e.z !== !!oui) { this.e.z = !!oui; this.z.classList.toggle("on", !!oui); } return this; }
	valeur(s) { if (this.v && this.s !== s) { this.s = s; this.v.textContent = s; } return this; }
	texte(s) { if (this.st !== s) { this.st = s; this.t.textContent = s; } return this; }
};
/* cadre avec titre, texte simple */
G.Cadre = function (p, x, y, l, h, titre) { const c = G.div(p, "tbm-c", { left: x + "px", top: y + "px", width: l + "px", height: h + "px" }); if (titre) { const t = G.div(c, "ti"); t.textContent = titre; } return c; };
G.Mot = class {
	constructor(p, x, y, t, o) { o = o || {}; const s = { left: x + "px", top: y + "px", fontSize: t + "px", color: o.c || "#fff" }; if (o.l) { s.width = o.l + "px"; s.textAlign = o.a || "left"; } this.n = G.div(p, "tbm-t", s); this.c = s.color; this.s = null; if (o.s !== undefined) { this.mettre(o.s); } }
	mettre(s) { if (s !== this.s) { this.s = s; this.n.textContent = s; } return this; }
	couleur(c) { if (c !== this.c) { this.c = c; this.n.style.color = c; } return this; }
};

/* ---------- dessins des boutons, 120 x 72, faits par nous ---------- */
(function () {
	const F = G.forme, R = G.rect, C = (p, x, y, r, f, s, e) => G.el("circle", { cx: x, cy: y, r: r, fill: f || "none", stroke: s || "none", "stroke-width": e || 0 }, p), T = (p, s, x, y, t, c) => new G.Texte(p, x, y, t, { s: s, a: "middle", c: c });
	const tur = "#7fe9e0", mag = "#e86be8", bl = "#d8f3ee", ver = "#6fc36a", or = "#f0a23a";
	const avion = (p, x, y, e, a, c) => { const g = G.el("g", { transform: "translate(" + x + " " + y + ") rotate(" + a + ") scale(" + e + ")" }, p); F(g, "M0-20C2.4-18 3-14 3-9L20 1V5L3 1.5L2 13L8 17V20L0 18L-8 20V17L-2 13L-3 1.5L-20 5V1L-3-9C-3-14-2.4-18 0-20Z", c || bl); return g; };
	const roue = (p, x, y, r, c) => { let d = ""; for (let i = 0; i < 16; i++) { const a = i * Math.PI / 8, q = i % 2 ? r : r * 0.76; d += (i ? "L" : "M") + (x + q * Math.cos(a - 0.13)).toFixed(1) + " " + (y + q * Math.sin(a - 0.13)).toFixed(1) + "L" + (x + q * Math.cos(a + 0.13)).toFixed(1) + " " + (y + q * Math.sin(a + 0.13)).toFixed(1); } F(p, d + "Z", c); C(p, x, y, r * 0.36, "#000"); };
	const batt = (p, x, y, l, h) => { R(p, x, y, l, h, or, { rx: 2 }); R(p, x + l * 0.16, y - 6, l * 0.2, 6, bl); R(p, x + l * 0.64, y - 6, l * 0.2, 6, bl); T(p, "\u2212", x + l * 0.27, y + h * 0.68, h * 0.62, "#3a1c00"); T(p, "+", x + l * 0.73, y + h * 0.68, h * 0.62, "#3a1c00"); };
	const goutte = (p, x, y, e, c) => F(p, "M" + x + " " + (y - 9 * e) + "C" + (x + 7 * e) + " " + (y + 1 * e) + " " + (x + 6 * e) + " " + (y + 8 * e) + " " + x + " " + (y + 8 * e) + "C" + (x - 6 * e) + " " + (y + 8 * e) + " " + (x - 7 * e) + " " + (y + 1 * e) + " " + x + " " + (y - 9 * e) + "Z", c);
	G.ICO = {
		carte: p => { C(p, 36, 34, 22, "#3f7f86"); F(p, "M22 24C30 14 40 14 46 20C40 30 34 26 30 34C26 38 22 32 22 24Z", ver); F(p, "M36 42C44 36 52 38 54 44C48 54 42 56 38 54Z", ver); F(p, "M52 22L68 16L84 22L100 16V54L84 60L68 54L52 60Z", "#e9f0dc", "#33585c", 1.6); F(p, "M68 16V54M84 22V60", null, "#7c9a90", 1.4); F(p, "M56 48C64 40 70 44 76 36C84 30 90 40 97 28", null, "#4a7a86", 2); F(p, "M20 50L42 28C40 20 46 13 54 14L48 21L51 26L57 25L62 18C65 26 58 34 50 33L28 56C22 60 15 55 20 50Z", bl, "#23464c", 1.4); },
		trafic: p => { F(p, "M40 14L54 28L40 42L26 28Z", bl); T(p, "\u221220", 38, 60, 16, bl); F(p, "M62 40V16M62 16L56 25M62 16L68 25", null, bl, 3); F(p, "M86 32L98 44L86 56L74 44Z", null, bl, 3); },
		meteo: p => { C(p, 48, 28, 14, "#9aa5a8"); C(p, 66, 22, 16, "#b7c2c4"); C(p, 82, 30, 12, "#9aa5a8"); R(p, 40, 28, 48, 14, "#a7b2b5", { rx: 7 }); F(p, "M68 42L56 60H64L58 74L80 53H70L77 42Z", "#ffd23a", "#c98a00", 1.2); goutte(p, 38, 56, 0.9, "#43b7e8"); goutte(p, 50, 62, 0.8, "#43b7e8"); },
		taws: p => { F(p, "M14 62L52 28L64 34L74 12L108 62Z", "#c9b45c"); F(p, "M36 42L52 28L64 34L74 12L92 38L80 44L68 40L56 48Z", "#f08a28"); F(p, "M64 34L74 12L84 27L74 32Z", "#e8322a"); },
		infos: p => { F(p, "M22 12H34V30H44M38 24L45 30L38 36", null, mag, 4.4); [[52, 14], [52, 30], [52, 46], [52, 60]].forEach((q, i) => { const c = i === 1 ? mag : bl; F(p, "M" + q[0] + " " + q[1] + "H66M72 " + q[1] + "H84", null, c, 3.4); }); C(p, 98, 38, 15, "none", bl, 3.4); F(p, "M98 28V38L104 43", null, bl, 3); },
		plan: p => { F(p, "M24 58L68 24", null, mag, 3.4); F(p, "M68 24L98 50", null, tur, 3.4); C(p, 24, 58, 5, mag); C(p, 68, 24, 5, tur); C(p, 98, 50, 5, tur); avion(p, 50, 34, 0.86, 52); },
		proc: p => { R(p, 54, 32, 52, 18, "none", { rx: 9, stroke: bl, "stroke-width": 3 }); F(p, "M20 66L52 40", null, mag, 4); avion(p, 50, 30, 0.86, 40); },
		cartes: p => { F(p, "M22 32L52 14L70 22L38 46Z", "#5bbf52"); F(p, "M22 32V42L42 60L46 48Z", "#3a8f38"); F(p, "M40 26L78 12L104 32L64 50Z", "#eef5ec", "#4c7a72", 1.4); F(p, "M40 26V33L64 58V50Z", "#b9cfc6"); F(p, "M64 58L104 39V32L64 50Z", "#d6e6df", "#4c7a72", 1.2); },
		systemes: p => { roue(p, 34, 24, 15, bl); roue(p, 50, 48, 15, bl); batt(p, 66, 30, 40, 30); },
		liste: p => { R(p, 40, 12, 42, 56, "#e7c98a", { rx: 3 }); R(p, 44, 18, 34, 46, "#f2f6ea"); R(p, 52, 8, 18, 9, tur, { rx: 3 }); [28, 40, 52].forEach(y => { F(p, "M48 " + y + "l3 4l6 -8", null, "#2f8f4a", 2.4); F(p, "M61 " + y + "H74", null, "#5b7b80", 2.4); }); },
		services: p => { F(p, "M30 14C20 26 20 46 30 58L37 52L34 46L30 46C28 40 28 32 30 26L34 26L37 20Z", bl); C(p, 62, 38, 15, "#35c8e0"); F(p, "M70 44C62 52 52 46 53 37C55 28 68 28 70 36C70 44 62 44 61 39", null, "#04343d", 3); F(p, "M92 54V16C94 26 104 24 103 36", null, "#46d2e8", 3.6); G.el("ellipse", { cx: 86, cy: 55, rx: 7.5, ry: 5.4, fill: "#46d2e8" }, p); },
		utilitaires: p => { C(p, 50, 38, 20, "#cfe8ea", "#e0a83a", 5); R(p, 45, 8, 10, 8, "#e0a83a"); F(p, "M50 38V24M50 38L60 44", null, "#24464c", 3); F(p, "M60 60H104V54C100 42 88 40 80 50Z", "#e9f0e8", "#5a7a7a", 1.4); R(p, 34, 60, 72, 6, "#d8e4da"); F(p, "M66 62L94 24L99 28L71 66L64 68Z", "#f2c94a", "#8a6a10", 1.2); },
		liaison: p => { F(p, "M46 30H74V66H46Z", "#35c8e0"); F(p, "M44 12H76L70 30H50Z", "none", tur, 3); F(p, "M55 12L56 30M65 12L64 30", null, tur, 3); R(p, 40, 9, 40, 4, tur); },
		perf: p => { F(p, "M34 56L52 26", null, mag, 4); F(p, "M52 26L82 28", null, tur, 4); F(p, "M82 28L98 58", null, mag, 4); C(p, 34, 58, 5, mag); C(p, 52, 26, 5, tur); C(p, 82, 28, 5, tur); C(p, 98, 58, 5, mag); const g = avion(p, 36, 34, 0.62, 78); g.firstChild.setAttribute("fill", bl); },
		points: p => { C(p, 28, 38, 11, "#e6a2ee"); F(p, "M28 22V54M12 38H44", null, "#e6a2ee", 5); F(p, "M52 38L59 26H73L80 38L73 50H59Z", "none", "#35dcd4", 6); C(p, 66, 38, 4, "#35dcd4"); F(p, "M98 24L110 50H86Z", "#35dcd4"); },
		proche: p => { C(p, 34, 52, 9, "#e6a2ee"); F(p, "M34 38V66M20 52H48", null, "#e6a2ee", 4); F(p, "M46 46L66 38", null, "#e0467a", 3, { "stroke-dasharray": "5 3" }); avion(p, 82, 32, 0.95, 82); },
		moteur: p => { F(p, "M14 30C28 24 42 25 52 28L54 40C42 42 26 40 14 37Z", null, bl, 2.4); F(p, "M106 30C92 24 78 25 68 28L66 40C78 42 94 40 106 37Z", null, bl, 2.4); F(p, "M60 8C68 20 71 34 72 42H48C49 34 52 20 60 8Z", "#2c3d42", bl, 2.4); F(p, "M50 42H70L77 60V70H43V60Z", "#1c2a2e", bl, 2.4); },
		carburant: p => { R(p, 36, 12, 32, 52, "#3fae4a", { rx: 4 }); R(p, 41, 18, 22, 15, "#dff3e2"); F(p, "M68 26H76L82 34V56C82 62 90 62 90 56V30L82 20", null, bl, 3.6); R(p, 32, 62, 40, 6, "#8aa0a2"); goutte(p, 52, 50, 0.9, "#eaf6ee"); },
		batterie: p => { batt(p, 32, 26, 56, 38); },
		avion: p => { avion(p, 60, 38, 1.7, 0); },
		givre: p => { const g = G.el("g", { transform: "translate(40 38)" }, p); for (let i = 0; i < 6; i++) { F(g, "M0 0V-25M0 -17L-6 -23M0 -17L6 -23M0 -9L-5 -14M0 -9L5 -14", null, "#9fe9ff", 2.8, { transform: "rotate(" + i * 60 + ")" }); } F(p, "M74 26C82 20 88 32 96 26C102 21 106 28 108 26M74 40C82 34 88 46 96 40C102 35 106 42 108 40M74 54C82 48 88 60 96 54C102 49 106 56 108 54", null, "#ff9a5a", 3.4); },
		pression: p => { C(p, 34, 32, 20, "#0a1a1e", bl, 3); F(p, "M34 32L44 20", null, "#ff6a5a", 3.4); C(p, 34, 32, 3, bl); [-130, -90, -50, -10].forEach(a => F(p, "M" + G.polaire(34, 32, 13, a + 70) + "L" + G.polaire(34, 32, 17, a + 70), null, bl, 2)); F(p, "M56 58H108M62 58L74 44L82 50L94 34L106 58Z", "#4f8f58", bl, 2); F(p, "M78 26V8M78 8L72 15M78 8L84 15", null, tur, 3); },
		brassage: p => { F(p, "M22 30C32 26 40 27 46 29L47 38C38 40 28 39 22 36Z", null, bl, 2.4); F(p, "M82 30C72 26 64 27 58 29L57 38C66 40 76 39 82 36Z", null, bl, 2.4); F(p, "M52 12C59 22 61 32 62 40H42C43 32 45 22 52 12Z", "#2c3d42", bl, 2.4); F(p, "M22 52A34 20 0 0 0 82 52", null, "#ffb03a", 4); F(p, "M82 52L74 52M82 52L82 61", null, "#ffb03a", 4); T(p, "30s", 102, 44, 16, "#ffb03a"); },
		eclairage: p => { F(p, "M60 8C74 8 82 18 82 29C82 39 74 43 72 51H48C46 43 38 39 38 29C38 18 46 8 60 8Z", "#ffe27a", "#b98a1a", 1.6); R(p, 49, 53, 22, 5, "#aab8ba"); R(p, 50, 60, 20, 5, "#8a999b"); R(p, 54, 66, 12, 4, "#6a797b"); F(p, "M26 28H14M31 12L22 4M94 28H106M89 12L98 4", null, "#ffe27a", 3.4); },
		entretien: p => { F(p, "M30 62L62 30C58 20 66 9 78 11L69 20L74 27L83 25L89 16C95 27 86 39 74 36L42 69C34 75 23 69 30 62Z", bl, "#23464c", 1.4); F(p, "M32 14L38 8L58 30L52 36Z", "#b0bcbd"); F(p, "M60 40L68 34L92 58C97 64 90 72 84 67Z", "#3f9fd0", "#174a66", 1.4); },
		masse: p => { F(p, "M24 34H62L68 66H18Z", "#8a5a34", "#3c2410", 1.6); F(p, "M34 34C34 24 52 24 52 34", null, "#8a5a34", 4); T(p, "KG", 43, 57, 17, "#f4e2cc"); R(p, 78, 26, 26, 40, "#c9d2d3", { rx: 4 }); F(p, "M84 26V18H94L100 26", null, "#c9d2d3", 4); F(p, "M84 40L98 58M98 40L84 58", null, "#6b7b7d", 3); },
		profil: p => { F(p, "M12 62H108", null, "#7a5a34", 4); F(p, "M12 62L30 46L44 56L62 40L80 58L96 50L108 62Z", "#8a6a3c"); F(p, "M20 40L60 16L104 34", null, mag, 3.4); avion(p, 60, 18, 0.62, 100); },
		ecrans: p => { [8, 80].forEach(x => { R(p, x, 10, 32, 24, "#2c7fc0", { rx: 2 }); R(p, x, 23, 32, 11, "#8a5a34"); R(p, x, 10, 32, 24, "none", { rx: 2, stroke: bl, "stroke-width": 2.4 }); }); R(p, 44, 10, 32, 24, "#0a1a1e", { rx: 2, stroke: bl, "stroke-width": 2.4 }); R(p, 41, 44, 16, 20, "#0a1a1e", { rx: 2, stroke: bl, "stroke-width": 2.4 }); R(p, 63, 44, 16, 20, "#0a1a1e", { rx: 2, stroke: bl, "stroke-width": 2.4 }); F(p, "M52 21L58 28L69 15", null, ver, 4); },
		texte: p => { [14, 28, 42, 56].forEach((y, i) => F(p, "M26 " + y + "H" + (i === 1 ? 94 : 86), null, i === 1 ? mag : bl, 4)); F(p, "M14 22V28H22", null, mag, 3); },
		progres: p => { F(p, "M16 38H104", null, bl, 3); C(p, 16, 38, 5, tur); C(p, 104, 38, 5, mag); F(p, "M16 38H64", null, mag, 5); avion(p, 64, 38, 0.8, 90); },
		rien: p => { R(p, 28, 14, 64, 48, "none", { stroke: "#8aa0a2", "stroke-width": 3, rx: 3 }); F(p, "M28 14L92 62", null, "#8aa0a2", 3); }
	};
})();

/* ---------- pages ---------- */
G.PageGtc = class {
	constructor(hote, sv) { G.styleGtc(); this.sv = sv; this.h = G.div(hote, "tbm-g"); this.B = []; this.dessin(this.h, sv); }
	/* grille de boutons : l'emplacement des 16 boutons de la page d'accueil, 200 x 165 */
	grille(p, L, col, y0) {
		L.forEach((b, i) => { if (!b) { return; } const c = i % col, r = Math.floor(i / col), l = 200, x0 = (990 - (col * 218 - 18)) / 2; b.x = Math.round(x0 + c * 218); b.y = Math.round((y0 || 55) + r * 177.7); b.l = l; b.h = 165; const o = new G.Bouton(p, b); if (b.off) { o.activer(false); } this.B.push(o); });
	}
	/* boutons lies a une vue de volet : double lisere quand le volet la montre */
	volets() { this.B.forEach(b => { if (b.o.vues) { b.choisi(this.sv.voletEst(b.o.vues)); } }); }
	maj() { this.volets(); }
	reprise() { }
};
G.PageAccueil = class extends G.PageGtc {
	get titre() { return "MFW Home"; }
	dessin(p, sv) {
		const va = c => () => sv.va(c), vol = (vue, page) => () => sv.volet(vue, page);
		this.grille(p, [
			{ t: "Map\nSelection", i: "carte", vues: ["navigation-map"], f: vol("navigation-map", "MapSettings") }, { t: "Traffic", i: "trafic", vues: ["traffic-map"], f: vol("traffic-map", "TrafficSettings") },
			{ t: "Weather", i: "meteo", vues: ["weather-map", "weather-radar"], f: vol("weather-map", "WeatherSelection") }, { t: "TAWS", i: "taws", f: va("TerrainSettings") },
			{ t: "Flight Plan\nInformation", i: "infos", f: va("Tbm960PlanInfo") }, { t: "Flight Plan", i: "plan", f: va("FlightPlan") }, { t: "PROC", i: "proc", f: va("Procedures") }, { t: "Charts", i: "cartes", vues: ["charts"], f: va("Charts") },
			{ t: "Aircraft\nSystems", i: "systemes", f: va("AircraftSystems") }, { t: "Checklist", i: "liste", vues: ["checklist"], f: va("Checklist"), liste: 1 }, { t: "Services", i: "services", off: 1 }, { t: "Utilities", i: "utilitaires", f: va("Utilities") },
			{ t: "ATC\nDatalink", i: "liaison", off: 1 }, { t: "PERF", i: "perf", f: va("Perf") }, { t: "Waypoint\nInfo", i: "points", f: va("WaypointInfo") }, { t: "Nearest", i: "proche", f: va("Nearest") }], 4);
	}
	/* la liste de verification n'est cliquable que si l'avion en fournit une */
	maj() { this.volets(); const b = this.B.find(x => x.o.liste); b.activer(!!this.sv.liste); }
};
G.PageSystemes = class extends G.PageGtc {
	get titre() { return "Aircraft Systems"; }
	dessin(p, sv) {
		const v = c => () => sv.volet(c, null), va = c => () => sv.va(c);
		this.grille(p, [
			{ t: "Fuel and\nPowerplant", i: "moteur", vues: ["tbm960-moteur"], f: v("tbm960-moteur") }, { t: "Electrical", i: "batterie", vues: ["tbm960-electricite"], f: v("tbm960-electricite") }, { t: "Airplane", i: "avion", vues: ["tbm960-avion"], f: v("tbm960-avion") }, { t: "Air and\nIce Prot", i: "givre", vues: ["tbm960-air"], f: v("tbm960-air") },
			{ t: "Pressu", i: "pression", f: va("Tbm960Pressu") }, { t: "Engine\nCrank", i: "brassage", f: va("Tbm960Brassage") }, { t: "Weight &\nFuel", i: "masse", f: va("WeightAndFuel") }, { t: "Maintenance", p: 27, i: "entretien", f: va("Tbm960Entretien") },
			{ t: "Lighting\nConfig", i: "eclairage", f: va("Tbm960Eclairage") }, { t: "Display\nStatus", i: "ecrans", f: va("Tbm960Etat") }], 4);
	}
};
/* encart de la carte : ce que la carte de base sait montrer sous le plan (p16b des photos : Flight Plan Progress) */
G.PagePlanInfo = class extends G.PageGtc {
	get titre() { return "Flight Plan Information"; }
	dessin(p, sv) {
		const L = [["None", "rien", "Off"], ["FlightPlanText", "texte", "Active\nFlight Plan"], ["VertSituationDisplay", "profil", "Vertical\nSituation"], ["FlightPlanProgress", "progres", "Flight Plan\nProgress"]];
		this.grille(p, L.map(q => ({ t: q[2], i: q[1], cle: q[0], f: () => sv.encart(q[0]) })), 4, 200);
		new G.Mot(p, 0, 400, 27, { l: 990, a: "center", c: "#b8c8ca", s: "Inset shown under the navigation map of the selected pane" });
	}
	maj() { const e = this.sv.encart(); this.B.forEach(b => b.choisi(b.o.cle === e)); }
};
/* altitude du terrain d'arrivee : automatique par le plan de vol, ou a la main (p830) */
G.PagePressu = class extends G.PageGtc {
	get titre() { return "Pressu"; }
	dessin(p, sv) {
		this.saisie = null;
		const g = G.Cadre(p, 30, 60, 440, 390, "Landing Field Elevation"), d = G.Cadre(p, 30, 470, 440, 270, "Cabin");
		this.auto = new G.Bouton(g, { x: 22, y: 62, l: 190, h: 100, t: "Flight Plan", p: 27, z: 1, f: () => { this.saisie = null; sv.ecrit("LFE_SOURCE", 1); } });
		this.main = new G.Bouton(g, { x: 224, y: 62, l: 190, h: 100, t: "Manual", p: 27, z: 1, f: () => { if (!sv.lit("LFE_SAISIE")) { sv.ecrit("LFE_SAISIE", Math.max(0, Math.round(sv.lit("LFE")))); } sv.ecrit("LFE_SOURCE", 2); } });
		this.val = new G.Mot(g, 0, 196, 64, { l: 436, a: "center", c: G.C.cyan }); this.src = new G.Mot(g, 0, 290, 26, { l: 436, a: "center", c: "#b8c8ca" });
		this.L = ["Altitude", "Rate", "Differential"].map((t, i) => { new G.Mot(d, 24, 66 + 58 * i, 29, { s: t }); return new G.Mot(d, 200, 66 + 58 * i, 29, { l: 212, a: "right", c: G.C.vert }); });
		const c = G.Cadre(p, 490, 60, 470, 680), t = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "+/\u2212", "0", "BKSP"];
		this.ecr = G.div(c, "tbm-c", { left: "22px", top: "20px", width: "422px", height: "84px" }); this.cif = new G.Mot(this.ecr, 0, 18, 42, { l: 400, a: "right", c: G.C.cyan });
		t.forEach((s, i) => new G.Bouton(c, { x: 22 + (i % 3) * 144, y: 122 + Math.floor(i / 3) * 110, l: 134, h: 100, t: s, p: s.length > 1 ? 30 : 42, f: () => this.touche(s) }));
		this.ok = new G.Bouton(c, { x: 22, y: 566, l: 422, h: 92, t: "Enter", p: 34, f: () => this.valide() });
	}
	touche(s) {
		let v = this.saisie === null ? "" : this.saisie;
		if (s === "BKSP") { v = v.slice(0, -1); } else if (s === "+/\u2212") { v = v[0] === "-" ? v.slice(1) : "-" + v; } else if (v.replace("-", "").length < 5) { v = v.replace(/^(-?)0+(?=\d)/, "$1") + s; }
		this.saisie = v;
	}
	/* bornes : -1 000 a 14 000 ft, celles de la page de base */
	valeur() { const n = parseInt(this.saisie, 10); return isNaN(n) || n < -1000 || n > 14000 ? null : n; }
	valide() { const n = this.valeur(); if (n !== null) { this.sv.ecrit("LFE_SAISIE", n); this.sv.ecrit("LFE_SOURCE", 2); this.saisie = null; } }
	maj(m) {
		const s = m.lfeSource || 0, moins = v => String(v).replace("-", "\u2212"); this.auto.allume(s === 1).activer(m.lfeDest !== null && m.lfeDest !== undefined); this.main.allume(s === 2);
		this.val.mettre(m.lfe === null || m.lfe === undefined ? "\u2013\u2013\u2013\u2013 FT" : moins(m.lfe) + " FT").couleur(s === 1 ? G.C.magenta : G.C.cyan); this.src.mettre(s === 1 ? "Destination " + (m.lfeNom || "") : s === 2 ? "Set by pilot" : "Departure airport");
		this.L[0].mettre(moins(G.pas(m.cabAlt, 100)) + " FT").couleur(m.cabAlt > 10000 ? G.C.rouge : G.C.vert); this.L[1].mettre(moins(G.pas(m.cabTaux, 10)) + " FPM"); this.L[2].mettre(Math.max(0, m.cabDiff).toFixed(1) + " PSI").couleur(m.cabDiff > 6.4 ? G.C.rouge : G.C.vert);
		this.cif.mettre(this.saisie === null ? "\u2013\u2013\u2013\u2013\u2013 FT" : moins(this.saisie) + "_ FT"); this.ok.activer(this.saisie !== null && this.valeur() !== null);
	}
	reprise() { this.saisie = null; }
};
/* ventilation seche a la main : p337, p338, p758 */
G.PageBrassage = class extends G.PageGtc {
	get titre() { return "Engine Crank"; }
	dessin(p, sv) {
		const c = G.Cadre(p, 30, 60, 560, 500, "Before crank"), d = G.Cadre(p, 610, 60, 350, 500, "Motoring");
		this.L = ["THROTTLE", "ENGINE MODE", "IGNITION", "FUEL TANK SELECTOR", "AUX BP ON", "FUEL PRESS"].map((t, i) => { const y = 66 + 66 * i; new G.Mot(c, 24, y, 29, { s: t }); return new G.Mot(c, 330, y, 29, { l: 204, a: "right" }); });
		this.D = ["Ng", "ITT", "Time left"].map((t, i) => { const y = 76 + 104 * i; new G.Mot(d, 24, y, 27, { s: t, c: "#b8c8ca" }); return new G.Mot(d, 24, y + 34, 42, { c: G.C.vert }); });
		this.att = new G.Mot(d, 24, 400, 25, { c: G.C.jaune });
		this.b = new G.Bouton(p, { x: 30, y: 580, l: 930, h: 100, t: "Engine Crank Mode", p: 36, z: 1, f: () => sv.ecrit("VENTIL_MANUELLE", sv.lit("VENTIL_MANUELLE") ? 0 : 1) });
		this.n = new G.Mot(p, 30, 700, 25, { l: 930, a: "center", c: "#b8c8ca" });
	}
	maj(m) {
		const V = G.C.vert, J = G.C.jaune, C = [[m.manetteRalenti, "IDLE", "MOVE TO IDLE"], [m.modeMoteur === 0, "OFF", "SET TO OFF"], [!m.allumage, "OFF", "ON"], [!m.reservoir, "OFF", "SET TO OFF"], [!m.pompe, "OFF", "ON"], [m.casFuelP === 3 || m.fuelPsi < 10, "ON", "OFF"]];
		C.forEach((q, i) => this.L[i].mettre(q[0] ? q[1] : q[2]).couleur(q[0] ? V : J)); const pret = C.every(q => q[0]), on = !!m.ventilManuelle || m.etat === 7;
		this.D[0].mettre(m.ng.toFixed(1) + " %"); this.D[1].mettre(Math.round(m.itt) + " \u00b0C"); this.D[2].mettre(m.etat === 7 ? Math.ceil(m.ventilT || 0) + " s" : "30 s max");
		this.att.mettre(m.demAttente > 0 ? "Starter cooling:\n" + Math.floor(m.demAttente / 60) + " min " + Math.round(m.demAttente % 60) + " s" : "");
		this.b.allume(on).activer(pret || on); this.n.mettre(on ? "Hold STARTER on ON, 30 s maximum. Release at once if ITT rises." : pret ? "Propeller area clear, then press. Two runs maximum between two starts." : "Set the items in yellow first");
	}
};
/* carnet de l'avion : nos variables d'usure (systemes/CONTRAT.md) */
G.PageEntretien = class extends G.PageGtc {
	get titre() { return "Maintenance"; }
	dessin(p) {
		const c = G.Cadre(p, 30, 60, 455, 330, "Airframe and engine"), d = G.Cadre(p, 505, 60, 455, 330, "Exceedances"), e = G.Cadre(p, 30, 410, 930, 330, "Condition");
		const lig = (q, x, l, y, t) => { new G.Mot(q, x, y, 27, { s: t }); return new G.Mot(q, x, y, 27, { l: l, a: "right", c: G.C.vert }); };
		this.a = ["Airframe hours", "Engine hours", "Engine starts", "Landings", "Oil below MAX HOT"].map((t, i) => lig(c, 24, 404, 62 + 52 * i, t));
		this.x = ["ITT", "Ng", "Torque", "Propeller"].map((t, i) => lig(d, 24, 404, 62 + 52 * i, t));
		this.u = ["Nose tire", "Left tire", "Right tire", "Left brake", "Right brake", "Battery", "Starter gen", "Igniters", "Fuel filter", "Hot section", "Compressor", "Propeller"].map((t, i) => { const x = 24 + (i % 3) * 300, y = 64 + Math.floor(i / 3) * 64; new G.Mot(e, x, y, 24, { s: t }); const v = new G.Mot(e, x, y, 24, { l: 276, a: "right", c: G.C.vert }); G.div(e, "", { position: "absolute", left: x + "px", top: y + 32 + "px", width: "276px", height: "8px", background: "#333" }); return { v: v, b: G.div(e, "", { position: "absolute", left: x + "px", top: y + 32 + "px", width: "0px", height: "8px", background: G.C.vert }), p: -1 }; });
	}
	maj(m) {
		const U = m.usure || {}, n = (v, d) => (v || 0).toFixed(d); [n(U.hCell, 1) + " H", n(U.hMot, 1) + " H", n(U.departs, 0), n(U.atter, 0) + (U.durs ? "  (" + n(U.durs, 0) + " hard)" : ""), n(U.huile, 1) + " QT"].forEach((s, i) => this.a[i].mettre(s)); this.a[4].couleur(U.huile >= 4 ? G.C.jaune : G.C.vert);
		[U.xItt, U.xNg, U.xTrq, U.xNp].forEach((v, i) => this.x[i].mettre(v > 0 ? "RECORDED" : "NONE").couleur(v > 0 ? G.C.jaune : G.C.vert));
		[U.pneuN, U.pneuG, U.pneuD, U.freinG, U.freinD, U.batt, U.demar, U.bougies, U.filtre, U.chaud, U.compr, U.helice].forEach((v, i) => { const r = Math.round(G.borner(v || 0, 0, 100)), q = this.u[i]; if (r !== q.p) { q.p = r; const c = r >= 90 ? G.C.rouge : r >= 70 ? G.C.jaune : G.C.vert; q.v.mettre(100 - r + " %").couleur(c); q.b.style.width = (100 - r) * 2.76 + "px"; q.b.style.background = c; } });
	}
};
/* luminosite des ecrans : la base suit la lumiere du jour ; ici, choix a la main par ecran */
G.PageEclairage = class extends G.PageGtc {
	get titre() { return "Lighting Config"; }
	dessin(p, sv) {
		this.lig = [["PFD 1", "pfd1"], ["MFD", "mfd"], ["PFD 2", "pfd2"], ["Left GTC", "gtc1"], ["Right GTC", "gtc2"]].map((q, i) => {
			const c = G.Cadre(p, 30, 60 + 134 * i, 930, 122), k = q[1]; new G.Mot(c, 24, 42, 32, { s: q[0] });
			const a = new G.Bouton(c, { x: 210, y: 13, l: 150, h: 92, t: "Auto", p: 28, z: 1, f: () => sv.lumiere(k, "auto") }), b = new G.Bouton(c, { x: 384, y: 13, l: 100, h: 92, t: "\u2212", p: 46, f: () => sv.lumiere(k, -10) }), d = new G.Bouton(c, { x: 800, y: 13, l: 100, h: 92, t: "+", p: 46, f: () => sv.lumiere(k, 10) });
			G.div(c, "", { position: "absolute", left: "506px", top: "50px", width: "190px", height: "18px", background: "#26363a", border: "1px solid #7f9a9d" });
			return { k: k, a: a, b: b, d: d, j: G.div(c, "", { position: "absolute", left: "507px", top: "51px", width: "0px", height: "18px", background: G.C.cyan }), v: new G.Mot(c, 700, 42, 30, { l: 90, a: "right", c: G.C.cyan }), s: "" };
		});
	}
	maj() { this.lig.forEach(q => { const e = this.sv.lumiere(q.k), s = e.v + "/" + e.auto; if (s !== q.s) { q.s = s; q.a.allume(e.auto); q.b.activer(!e.auto); q.d.activer(!e.auto); q.j.style.width = e.v * 1.9 + "px"; q.v.mettre(Math.round(e.v) + " %"); } }); }
};
/* pourquoi la touche AT a ete refusee : numeros de this.refus, 55_automanette.js */
G.REFUS_AT = ["", "no power on AFCS panel (AP CTRL)", "AP SERVOS breaker open", "AP/TRIMS switch not ON", "engine not running or not in flight mode", "throttle below idle (reverse)", "GS/GP captured in FMS speed mode: select MAN speed"];
/* etat des ecrans : ce que chaque greffon dit de lui-meme, pour les essais dans le jeu. Le vrai G3000 a une page du meme genre pour ses boitiers ; celle-ci est la notre [E] */
G.PageEtat = class extends G.PageGtc {
	get titre() { return "Display Status"; }
	dessin(p) {
		const c = G.Cadre(p, 30, 60, 930, 346), d = G.Cadre(p, 30, 420, 930, 266, "Messages"), X = [24, 180, 342, 612, 748, 846];
		["Display", "Status", "TBM 960 pages", "G3000", "Rate", "Faults"].forEach((t, i) => new G.Mot(c, X[i], 16, 24, { s: t, c: "#b8c8ca" }));
		this.R = [["PFD 1", "pfd1"], ["MFD", "mfd"], ["PFD 2", "pfd2"], ["Left GTC", "gtc1"], ["Right GTC", "gtc2"], ["Standby", "sec"]].map((q, i) => { const y = 62 + 47 * i; new G.Mot(c, X[0], y, 28, { s: q[0] }); return { n: q[0], k: q[1], M: X.slice(1).map((x, j) => new G.Mot(c, x, j === 1 ? y + 3 : y, j === 1 ? 24 : 28, {})) }; });
		this.F = [0, 1, 2, 3, 4, 5, 6].map(i => new G.Mot(d, 20, 42 + 31 * i, 21, {})); this.n = 0;
		/* pour les essais dans le jeu : revenir a l'image du radar de la base, et comparer */
		this.wx = new G.Bouton(p, { x: 30, y: 698, l: 930, h: 54, p: 24, t: "Weather radar image", f: () => { const v = G.wxr("BASE", 2) > 0.5 ? 0 : 1; [1, 2, 3, 4].forEach(k => G.ecrireWxr("BASE", k, v)); this.n = 0; } }); this.B.push(this.wx);
	}
	reprise() { this.n = 0; }
	/* une fois par seconde */
	maj() {
		if (this.n-- > 0) { return; } this.n = 9; this.wx.texte("Weather radar image: " + (G.wxr("BASE", 2) > 0.5 ? "basic G3000" : "TBM 960 engine")); const e = this.sv.etat(), V = G.C.vert, J = G.C.jaune, L = [], met = (t, c) => { for (let i = 0; i < t.length; i += 76) { L.push([(i ? "    " : "") + t.slice(i, i + 76), c]); } };
		if (e.cle) { met("Last key: " + e.cle, "#fff"); }
		if (e.at && e.at[0] > 0 && e.at[1] > 0) { met("AT key refused: " + G.REFUS_AT[e.at[1]], J); }
		if (e.coupes.length) { met("No power: " + e.coupes.join(", "), "#fff"); }
		this.R.forEach(r => {
			const q = e.E[r.k], perdu = q && e.t - q.t > 10, s = !q ? "NO DATA" : perdu ? "LOST" : q.version !== e.version ? "VERSION" : q.nb ? "FAULT" : "OK";
			[s, q ? q.version : "", q ? q.base : "", q && !perdu && q.ips !== null ? q.ips + "/s" : "", q ? String(q.nb) : ""].forEach((t, i) => r.M[i].mettre(t).couleur(i === 0 ? (s === "OK" ? V : J) : i === 4 && q && q.nb ? J : "#fff"));
			if (q) { q.err.forEach(t => met(r.n + ": " + t, J)); }
		});
		if (!L.length) { met("None", V); } if (L.length > 7) { L.length = 6; met("\u2026", "#fff"); } this.F.forEach((f, i) => { const q = L[i]; f.mettre(q ? q[0] : ""); if (q) { f.couleur(q[1]); } });
	}
};

/* ================ 41_habillage ================ */
/* 41_habillage.js : couleurs du vrai GTC du TBM 960 posees sur les pages du jeu.
   La page de base prend ses couleurs dans des variables de style : on ne change que ces variables et les deux bandes de droite.
   Teintes relevees sur la photo du GTC allume, blanc ramene a 255 [E : photo, donc a quelques niveaux pres]. */
G.habillage = function () {
	if (document.getElementById("tbm960-habillage")) { return; }
	const s = document.createElement("style"); s.id = "tbm960-habillage";
	s.textContent = "html:root{--touch-button-background:linear-gradient(#3b7c8c 0%,#17414c 6%,#061317 13%,#000 20%,#000 100%);--touch-button-border:2px solid #cfe5e3}"
		+ "html:root .gtc-main{--gtc-black-background-gradient:linear-gradient(#16303a 0px,#050c0f 28px,#000 48px);--gtc-black-background-border:2px solid #6f8f92}"
		+ ".gtc-horizontal .button-bar{--touch-button-border:2px solid #2f5358;background:linear-gradient(#6d999c,#3f7076)}"
		+ ".gtc-horizontal .label-bar{background:#5fd3cd}";
	document.head.appendChild(s);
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

/* ================ 67_radar_page ================ */
/* 67_radar_page.js : page tactile du radar meteo (ecrans tactiles seulement) ; le moteur est dans 66_radar_moteur.js */
/* ---------- page tactile, a la place de celle de la base, ou secteur, stabilisation et inclinaison sont fixes ---------- */
G.PageRadar = class extends G.PageGtc {
	get titre() { return "Weather Radar Settings"; }
	dessin(p, sv) {
		const r = this.r = sv.radar, n = r.n, S = r.S, B = (x, y, l, h, o) => { const b = new G.Bouton(p, Object.assign({ x: x, y: y, l: l, h: h }, o)); this.B.push(b); return b; }, bascule = s => () => { s.value = !s.value; }, X = i => 30 + i * 235, L = 225;
		this.att = 0; this.b = {
			actif: B(X(0), 56, L, 112, { t: "Radar On", z: 1, f: bascule(S.actif) }), mode: B(X(1), 56, L, 112, { t: "Display Mode", v: "Standby", f: () => this.mode() }),
			coupe: B(X(2), 56, L, 112, { t: "Scan", v: "Horizontal", f: () => { S.coupe.value = S.coupe.value === r.V ? r.H : r.V; } }), secteur: B(X(3), 56, L, 112, { t: "Sector Scan", v: "FULL", f: () => { const T = G.WXR.SECTEURS, i = T.indexOf(Math.round(G.wxr("SECTEUR", n))); G.ecrireWxr("SECTEUR", n, T[(i + 1) % T.length]); } }),
			stab: B(X(0), 178, L, 112, { t: "Stabilizer", z: 1, f: () => G.ecrireWxr("STAB", n, G.wxr("STAB", n) > 0.5 ? 0 : 1) }), calibre: B(X(1), 178, L, 112, { t: "Calibrated\nGain", z: 1, f: bascule(S.calibre) }),
			ligne: B(X(2), 178, L, 112, { t: "Bearing Line", z: 1, f: () => { const s = S.coupe.value === r.V ? S.ligneTilt : S.ligneCap; s.value = !s.value; } }), zero: B(X(3), 178, L, 112, { t: "Center\nTilt / BRG", f: () => { this.tPousse = 0; G.ecrireWxr("TILT", n, 0); G.ecrireWxr("CAP", n, 0); } })
		};
		const cadre = (x, titre) => { const c = G.Cadre(p, x, 306, 304, 380, titre); return new G.Mot(c, 0, 176, 42, { l: 300, a: "center", c: G.C.cyan }); };
		this.v = { tilt: cadre(30, "Tilt"), cap: cadre(343, "Bearing"), gain: cadre(656, "Gain") };
		this.b.tiltP = B(82, 356, 200, 110, { t: "UP", p: 34, f: () => this.pousse("TILT", 1) }); this.b.tiltM = B(82, 558, 200, 110, { t: "DN", p: 34, f: () => this.pousse("TILT", -1) });
		this.b.capM = B(357, 538, 132, 130, { t: "L", p: 40, f: () => this.pousse("CAP", -1) }); this.b.capP = B(501, 538, 132, 130, { t: "R", p: 40, f: () => this.pousse("CAP", 1) });
		this.b.gainM = B(670, 538, 132, 130, { t: "\u2212", p: 46, f: () => this.gain(-1) }); this.b.gainP = B(814, 538, 132, 130, { t: "+", p: 46, f: () => this.gain(1) });
		this.note = new G.Mot(p, 30, 702, 25, { l: 930, a: "center", c: "#b8c8ca" });
	}
	/* appuis rapproches : le pas grandit, comme sur un bouton tenu */
	pousse(k, s) { const t = Date.now(), W = G.WXR; this.serie = t - (this.tPousse || 0) < 400 && this.kPousse === k + s ? this.serie + 1 : 0; this.tPousse = t; this.kPousse = k + s; const pas = (k === "TILT" ? W.PAS_TILT : W.PAS_CAP) * (this.serie > 5 ? 4 : 1), m = k === "TILT" ? W.TILT : W.CAP; G.ecrireWxr(k, this.r.n, G.borner(Math.round((G.wxr(k, this.r.n) + s * pas) / pas) * pas, -m, m)); }
	gain(s) { const g = this.r.S.gain; g.value = G.borner(Math.round(g.value) + s, this.r.gMin, this.r.gMax); }
	/* au sol, le manuel demande une confirmation : le radar rayonne devant l'avion */
	mode() {
		const S = this.r.S, M = G.RADAR; if (S.mode.value !== M.VEILLE) { S.mode.value = M.VEILLE; return; }
		if (!G.radarAuSol() || this.r.balaye()) { S.mode.value = M.METEO; return; }
		this.r.demande("CAUTION: Activating radar on ground. Read and follow all safety precautions.\nContinue activating radar?", () => { S.mode.value = M.METEO; }, () => { if (this.att > 0) { this.att = 0; S.mode.value = M.METEO; } else { this.att = 6; } });
	}
	/* joystick : BRG a gauche et a droite, TILT en haut et en bas (figure 7.15.1) */
	evenement(e) { const q = { JoystickLeft: ["CAP", -1], JoystickRight: ["CAP", 1], JoystickUp: ["TILT", 1], JoystickDown: ["TILT", -1] }[e]; if (!q || !this.r.S.actif.value || !this.moteur) { return false; } this.pousse(q[0], q[1]); return true; }
	maj() {
		const r = this.r, S = r.S, b = this.b, n = r.n, on = !!S.actif.value, coupe = S.coupe.value === r.V, vie = G.wxr("VIE", n), des = G.wxr("DESSIN", n); if (des !== this.des) { this.des = des; this.fige = 0; } else { this.fige = (this.fige || 0) + 0.1; } if (vie !== this.vie) { this.vie = vie; this.muet = 0; } else { this.muet = (this.muet === undefined ? 9 : this.muet) + 0.1; } this.att = Math.max(0, this.att - 0.1);
		const mo = this.moteur = this.muet < 2 && G.wxr("ETAT", n) > -0.5 && !(G.wxr("ETAT", n) > 1.5 && this.fige > 2) && G.wxr("BASE", n) < 0.5, tilt = G.wxr("TILT", n), cap = G.wxr("CAP", n), cal = !!S.calibre.value;
		b.actif.allume(on); b.mode.activer(on).valeur(S.mode.value === G.RADAR.METEO ? "Weather" : "Standby"); b.coupe.activer(on).valeur(coupe ? "Vertical" : "Horizontal"); b.secteur.activer(on && mo && !coupe).valeur(G.WXR.texteSecteur(G.wxr("SECTEUR", n)));
		b.stab.activer(on && mo).allume(mo && G.wxr("STAB", n) > 0.5); b.calibre.activer(on).allume(cal); b.ligne.activer(on).texte(coupe ? "Tilt Line" : "Bearing Line").allume(!!(coupe ? S.ligneTilt : S.ligneCap).value); b.zero.activer(on && mo && (tilt !== 0 || cap !== 0));
		[b.tiltP, b.tiltM, b.capM, b.capP].forEach(q => q.activer(on && mo)); [b.gainM, b.gainP].forEach(q => q.activer(on && !cal));
		this.v.tilt.mettre(G.WXR.texteTilt(mo ? tilt : 0)); this.v.cap.mettre(G.WXR.texteCap(mo ? cap : 0)); this.v.gain.mettre(cal ? "CALIBRATED" : (S.gain.value > 0 ? "+" : "") + Math.round(S.gain.value) + " dB");
		const J = this.att > 0; this.note.mettre(J ? "CAUTION: radar on ground. Press Display Mode again to radiate." : !on ? "Press Radar On to start the weather radar" : S.mode.value !== G.RADAR.METEO ? (G.radarAuSol() ? "On ground the radar stays in standby. It radiates by itself after takeoff." : "Press Display Mode to radiate") : mo ? "Joystick: BRG left / right, TILT up / down" : "Basic radar image: tilt, bearing and sector scan not available").couleur(J ? G.C.jaune : "#b8c8ca");
	}
};
/* le radar emet-il deja ? un seul abonne par ecran, quel que soit le nombre d'ouvertures de la page */
G.balayageRadar = bus => { let q = G.balaye1; if (!q || q.bus !== bus) { q = G.balaye1 = { bus: bus, v: false }; bus.getSubscriber().on("wx_radar_is_scan_active").handle(v => { q.v = !!v; }); } return q; };
/* ce que la page demande au jeu ; dialogue : la boite de confirmation de la base si elle est la */
G.serviceRadar = function (common, bus, pane, dialogue) {
	G.modesRadar(common); const R = common.WeatherRadarUserSettings.getDisplayPaneManager(bus, pane), C = G.WXR.coupe(), s = n => R.getSetting(n), o = { n: G.WXR.voletDe(common)[pane] || 2, H: C.Horizontal, V: C.Vertical, gMin: -64, gMax: 12 };
	o.S = { actif: common.WeatherRadarUserSettings.getMasterManager(bus).getSetting("wxrActive"), mode: s("wxrOperatingMode"), coupe: s("wxrScanMode"), calibre: s("wxrCalibratedGain"), gain: s("wxrGain"), ligneCap: s("wxrShowBearingLine"), ligneTilt: s("wxrShowTiltLine") };
	const q = G.balayageRadar(bus); o.balaye = () => q.v;
	o.demande = (t, oui, sinon) => { let p = null; try { p = dialogue && dialogue(t); } catch (e) { p = null; } if (p && p.then) { p.then(v => { if (v) { oui(); } }, () => { }); } else { sinon(); } }; return o;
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

/* ================ 93_gtc ================ */
/* 93_gtc.js : greffon des deux controleurs tactiles. Nos pages s'inscrivent a cote de celles du jeu, dans la pile de l'ecran central */
class Tbm960Gtc extends gtc.AbstractG3000GtcPlugin {
	onInstalled() { G.style(G.ADRESSE); G.styleDepart(); this.depart = new G.Depart(this.binder.bus, "gtc"); G.styleGtc(); G.habillage(); this.liste = false; this.lec = null; this.vues = new Set(); this.temps = 0; this.E = {}; }
	onChecklistInit(def) { this.liste = !!def; }
	/* ce que nos pages demandent au jeu ; pane : volet que la page commande */
	service(s, pane) {
		const moi = this, bus = this.binder.bus, V = common.DisplayPanesUserSettings.getDisplayPaneManager(bus, pane), choisi = V.getSetting("displayPaneDesignatedView"), montre = V.getSetting("displayPaneView"), meteo = V.getSetting("displayPaneDesignatedWeatherView"), M = common.MapUserSettings.getDisplayPaneManager(bus, pane).getSetting("mapInsetMode"), va = c => { s.changePageTo(c); };
		const sv = {
			get liste() { return moi.liste; }, va: va, lit: G.L, ecrit: G.ecrireL, voletEst: L => L.indexOf(choisi.value) >= 0,
			volet: (vue, page) => { const m = vue === "weather-map", L = m ? ["weather-map", "weather-radar"] : [vue]; if (sv.voletEst(L)) { if (page) { va(page); } return; } const c = m ? meteo.value || vue : vue; choisi.value = c; montre.value = c; },
			encart: c => { if (c !== undefined) { M.value = c; } return M.value; },
			lumiere: (k, a) => { const q = G.ECRANS.find(x => x[0] === k), n = q[1], r = G.L(n), v = G.lire("L:1:WTG3000_" + q[2], "number") * 100; if (a === "auto") { G.ecrireL(n, r > 0 ? 0 : G.borner(Math.round(v / 10) * 10, 5, 100)); } else if (a) { G.ecrireL(n, G.borner(Math.round((r > 0 ? r : v) / 10) * 10 + a, 5, 100)); } return { v: r > 0 ? r : v, auto: !(r > 0) }; },
			etat: () => moi.etatEcrans(),
			get radar() { return this.rad || (this.rad = G.serviceRadar(common, bus, pane, gtc.GtcDialogs ? t => gtc.GtcDialogs.openMessageDialog(s, t) : null)); }
		};
		return sv;
	}
	/* page Display Status : dernier message de chaque ecran, battement de l'instrument de secours, appareils sans courant */
	etatEcrans() {
		const v = G.L("SEC_VIE"); if (v !== this.secV) { if (this.secV !== undefined) { const n = G.L("SEC_VERSION"), k = parseInt(String(G.VERSION).slice(-4), 16); this.E.sec = { t: this.temps, version: n === k ? G.VERSION : "#" + n.toString(16), base: "\u2013", ips: null, nb: G.L("SEC_DEFAUTS"), err: [] }; } this.secV = v; }
		return { t: this.temps, version: G.VERSION, E: this.E, cle: this.commandes ? this.commandes.dernier() : "", at: [G.L("AT_RECUES"), G.L("AT_REFUS")], coupes: ["PFD_1", "MFD", "PFD_2", "TOUCH_CTRL_1", "TOUCH_CTRL_2", "STBY_INSTR", "ADC_1", "ADC_2", "AHRS_1", "AHRS_2", "GPS_1", "GPS_2", "GPS_NAV_1", "GPS_NAV_2", "COM_1", "COM_2", "XPDR_1", "XPDR_2", "AUDIO", "AOA", "RADIO_ALTI", "WXR", "TAS", "AP_CTRL", "AP_SERVOS", "ENGINE_AIRFRAME_1", "ENGINE_AIRFRAME_2", "FUEL_GAGE_1", "FUEL_GAGE_2"].filter(n => G.lire("CIRCUIT ON:" + G.num("circuit", "Circuit_" + n), "bool") < 0.5).map(n => n.replace(/_/g, " ")) };
	}
	registerGtcViews(s) {
		G.sur("etat", () => { const b = this.binder.bus; b.getSubscriber().on("tbm960_etat").handle(d => { this.E[d.ecran] = Object.assign({}, d, { t: this.temps }); }); G.statut(b, common, "gtc" + (s.instrumentIndex || 1)); this.commandes = new G.Commandes(b); })();
		G.sur("radar", () => { G.ecouteRadar(common, this.binder.bus, s); })();
		const F = sdk.FSComponent, moi = this, P = gtc.GtcViewLifecyclePolicy, dest = new G.Destination(sdk, this.binder.fms, this.binder.facLoader);
		class Vue extends gtc.GtcView {
			constructor(p) { super(p); this.r = F.createRef(); this.page = null; }
			onAfterRender() { G.sur("page tactile", () => { this.page = new this.props.dessin(this.r.instance, moi.service(s, this.props.displayPaneIndex)); this._title.set(this.page.titre); })(); }
			onResume() { moi.vues.add(this); if (this.page) { this.page.reprise(); } }
			onPause() { moi.vues.delete(this); }
			onGtcInteractionEvent(e) { return !!G.sur("touche tactile", () => this.page && this.page.evenement && this.page.evenement(e), false)(); }
			render() { return F.buildComponent("div", { ref: this.r, class: "tbm960-hote", style: "position:absolute;left:0px;top:0px;width:990px;height:768px" }); }
			destroy() { moi.vues.delete(this); super.destroy(); }
		}
		const K = common.GtcViewKeys, pages = [[K.WeatherRadarSettings, G.PageRadar, P.Transient], [K.MfdHome, G.PageAccueil, P.Static], [K.AircraftSystems, G.PageSystemes, P.Persistent], ["Tbm960PlanInfo", G.PagePlanInfo, P.Transient], ["Tbm960Pressu", G.PagePressu, P.Transient], ["Tbm960Brassage", G.PageBrassage, P.Transient], ["Tbm960Entretien", G.PageEntretien, P.Transient], ["Tbm960Eclairage", G.PageEclairage, P.Transient], ["Tbm960Etat", G.PageEtat, P.Transient]];
		pages.forEach(q => s.registerView(q[2], q[0], "MFD", (service, mode, pane) => F.buildComponent(Vue, { gtcService: service, controlMode: mode, displayPaneIndex: pane, dessin: q[1] })));
		const c = new G.Cadence(0.1), lent = new G.Cadence(1);
		G.boucle(this.binder.bus, "controleur tactile", dt => { this.temps += dt; if (!this.vues.size || !c.maj(dt)) { return; } if (!this.lec) { this.lec = new G.Lecture("GTC"); } if (lent.maj(0.1)) { this.lec.fms = dest.maj(); } const m = this.lec.maj(0.1); this.vues.forEach(v => { if (v.page) { v.page.maj(m); } }); });
	}
}
sdk.registerPlugin(G.protege(Tbm960Gtc, ["onInstalled", "onChecklistInit", "registerGtcViews"]));

})(msfssdk, garminsdk, wtg3000common, wtg3000gtc);
