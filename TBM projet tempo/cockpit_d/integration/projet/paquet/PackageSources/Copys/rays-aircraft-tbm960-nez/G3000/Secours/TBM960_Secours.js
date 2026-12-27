/* TBM960_Secours.js : instrument de secours MD302 et compteur d'heures du TBM 960. Assemble par outils/assemble.py : ne pas modifier ici, mais dans greffons/src. */
(function () {
"use strict";
const G = { VERSION: "25.12 11:32 3643" };
G.ADRESSE = ((document.currentScript && document.currentScript.src) || "coui://html_ui/Pages/VCockpit/Instruments/Rays/TBM960/G3000/Secours/").replace(/[^\/]*$/, "");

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
			L(0, "trq", "TRQ_PCT"); L(0, "np", "NP_TR"); a(0, "jTrq", "ENG TORQUE:1", "foot pounds", 1 / 24.42); a(0, "jNp", "PROP RPM:1", "rpm"); L(1, "oilP", "HUILE_PSI"); L(1, "oilC", "HUILE_C"); a(1, "jOilP", "GENERAL ENG OIL PRESSURE:1", "psi"); a(1, "jOilC", "GENERAL ENG OIL TEMPERATURE:1", "celsius"); L(1, "demT", "DEM_T"); L(1, "trqMax", "TRQ_DISPO"); a(1, "gph", "ENG FUEL FLOW GPH:1", "gallons per hour");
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

/* ================ 70_secours ================ */
/* 70_secours.js : instrument de secours MD302, deux dalles de 640 x 480 cote a cote dans une page de 1 280 x 480 (assiette et cap a gauche, vitesse et altitude a droite).
   Positions, couleurs et pas des echelles releves sur la photo d'un vrai TBM 960 en vol, redressee a 640 x 480 par dalle.
   Etat attendu e : marche (0 noir, 1 accueil, 2 essai, 3 en service), roulis (degres, + = a gauche), tangage (degres, + = nez en bas), cap, bille (-1 a 1), ias, alt (ft), vz (ft/min),
   calage (hPa), pouces (vrai : calage montre en pouces de mercure), pile (null sur le secteur, sinon minutes restantes), lum (0 a 1), reglage (vrai pendant le reglage de la luminosite) */
G.SEC = { ciel: "#2f74f2", sol: "#83372c", or: "#e6ea00", cadre: "#cfc9f5", nuit: "#100f16", vert: "#7fe000", blanc: "#f4f4fb", magenta: "#c000ff", tangage: 6.7, kt: 8.45, ft: 1.06, cap: 4.77, ligne: 243 };
/* chiffres et lettres des instruments de bord (dessin de la norme MS 33558, reconnu sur la photo : 1 en simple barre, 6 et 9 a queue droite), traces au trait.
   Pour chaque signe : largeur et trace du milieu du trait, hauteur 0,845 pour une hauteur de signe de 1 et un trait de 0,155 */
G.MS = {
	"0": [0.485, "M.2425 0A.2425 .2425 0 0 1 .485 .2425V.6025A.2425 .2425 0 0 1 0 .6025V.2425A.2425 .2425 0 0 1 .2425 0Z"], "1": [0, "M0 0V.845"],
	"2": [0.485, "M0 .2425A.2425 .2425 0 0 1 .485 .2425C.485 .43 .03 .6 0 .845H.485"], "3": [0.485, "M.02 .17C.05 .06 .13 0 .2425 0C.37 0 .46 .08 .46 .2C.46 .32 .36 .395 .2 .395C.37 .395 .485 .48 .485 .615C.485 .75 .38 .845 .2425 .845C.12 .845 .03 .78 0 .67"],
	"4": [0.485, "M.37 .845V0L0 .62H.485"], "5": [0.485, "M.44 0H.06L.03 .37C.09 .32 .16 .295 .2425 .295C.39 .295 .485 .4 .485 .57C.485 .74 .38 .845 .2425 .845C.12 .845 .03 .79 0 .69"],
	"6": [0.485, "M.36 0L.04 .468M.2425 .36A.2425 .2425 0 0 1 .2425 .845A.2425 .2425 0 0 1 .2425 .36Z"], "7": [0.485, "M0 0H.485L.14 .845"],
	"8": [0.485, "M.2425 0A.205 .1975 0 0 1 .2425 .395A.205 .1975 0 0 1 .2425 0ZM.2425 .395A.2425 .225 0 0 1 .2425 .845A.2425 .225 0 0 1 .2425 .395Z"], "9": [0.485, "M.125 .845L.445 .377M.2425 0A.2425 .2425 0 0 1 .2425 .485A.2425 .2425 0 0 1 .2425 0Z"],
	".": [0.01, "M0 .845H.01"], "\u2212": [0.3, "M0 .4225H.3"], "\u2013": [0.3, "M0 .4225H.3"], " ": [0.25, ""],
	A: [0.5, "M0 .845L.25 0L.5 .845M.1 .58H.4"], B: [0.42, "M0 0V.845H.22C.35 .845 .42 .76 .42 .63C.42 .5 .35 .41 .22 .41H0M.22 .41C.33 .41 .39 .33 .39 .205C.39 .08 .33 0 .21 0H0"], R: [0.42, "M0 .845V0H.21C.35 0 .42 .09 .42 .235C.42 .38 .35 .47 .21 .47H0M.21 .47L.42 .845"],
	O: [0.65, "M.325 0C.52 0 .65 .17 .65 .4225C.65 .675 .52 .845 .325 .845C.13 .845 0 .675 0 .4225C0 .17 .13 0 .325 0Z"], K: [0.42, "M0 0V.845M.4 0L0 .5M.15 .33L.42 .845"], T: [0.42, "M0 0H.42M.21 0V.845"],
	S: [0.44, "M.41 .17C.39 .05 .32 0 .22 0C.1 0 .02 .08 .02 .2C.02 .33 .12 .37 .22 .41C.34 .45 .44 .5 .44 .635C.44 .77 .35 .845 .22 .845C.1 .845 .02 .78 0 .66"], F: [0.36, "M.36 0H0V.845M0 .41H.3"], E: [0.38, "M.37 0H0V.845H.38M0 .41H.32"], N: [0.45, "M0 .845V0L.45 .845V0"], W: [0.65, "M0 0L.16 .845L.325 .1L.49 .845L.65 0"]
};
/* meme emploi que G.Texte ; x, y : bord et bas des signes, h : leur hauteur ; o.t trait, o.e largeur, o.g vide entre deux signes (fractions de h), o.m pas fixe en px */
G.Trait = class {
	constructor(p, x, y, h, o) {
		o = o || {}; this.x = x; this.y = y; this.h = h; this.t = o.t || 0.155; this.e = o.e || 1; this.g = o.g === undefined ? 0.17 : o.g; this.m = o.m || 0; this.a = o.a || "start"; this.s = null; this.v = true;
		this.n = G.el("path", { fill: "none", stroke: o.c || G.SEC.blanc, "stroke-width": (h * this.t).toFixed(2), "stroke-linecap": "square", "stroke-linejoin": "round" }, p); if (o.s !== undefined) { this.mettre(o.s); }
	}
	largeur(k) { return ((G.MS[k] || G.MS[" "])[0] * this.e + this.t) * this.h; }
	mettre(s) {
		if (s === this.s) { return this; } this.s = s; const h = this.h, L = s.split(""), v = this.g * h, pas = L.map(k => this.m ? (k === "." ? this.m * 0.28 : this.m) : this.largeur(k) + v), w = pas.reduce((a, b) => a + b, 0) - (this.m ? 0 : v);
		let x = this.x - (this.a === "end" ? w : this.a === "middle" ? w / 2 : 0), d = ""; const ky = (1 - this.t) / 0.845 * h, y0 = this.y - h + this.t * h / 2;
		L.forEach((k, i) => { const x0 = x + (this.m ? (pas[i] - this.largeur(k)) / 2 : 0) + this.t * h / 2; d += G.Trait.pose((G.MS[k] || G.MS[" "])[1], x0, y0, this.e * h, ky); x += pas[i]; }); this.n.setAttribute("d", d || "M0 0"); return this;
	}
	voir(b) { if (b !== this.v) { this.v = b; this.n.setAttribute("visibility", b ? "inherit" : "hidden"); } return this; }
	/* met un trace a l'echelle et a sa place */
	static pose(t, x, y, kx, ky) {
		return t.replace(/([MLHVCAZ])([^MLHVCAZ]*)/g, (q, c, r) => { const n = (r.match(/-?\d*\.?\d+/g) || []).map(Number), X = v => (x + v * kx).toFixed(1), Y = v => (y + v * ky).toFixed(1); if (c === "H") { return "H" + X(n[0]); } if (c === "V") { return "V" + Y(n[0]); } if (c === "A") { return "A" + (n[0] * kx).toFixed(1) + " " + (n[1] * ky).toFixed(1) + " 0 " + n[3] + " " + n[4] + " " + X(n[5]) + " " + Y(n[6]); } return c + n.map((v, i) => i % 2 ? Y(v) : X(v)).join(" "); });
	}
};
/* rouleau de chiffres : trois lignes qui glissent dans une fenetre */
G.Rouleau = class {
	constructor(p, x, y, t, pas, o) { this.g = new G.Groupe(p); this.pas = pas; this.L = [-1, 0, 1].map(i => new G.Trait(this.g.n, x, y - i * pas, t, Object.assign({ a: "middle" }, o))); }
	/* f : fraction de pas deja franchie vers le chiffre suivant */
	maj(avant, ici, apres, f, envers) { this.L[envers ? 2 : 0].mettre(avant); this.L[1].mettre(ici); this.L[envers ? 0 : 2].mettre(apres); this.g.place("translate(0 " + (f * this.pas * (envers ? -1 : 1)).toFixed(1) + ")"); }
};
G.Md302 = class {
	constructor(hote) {
		const S = G.SEC; this.h = G.div(hote, "tbm", { left: "0px", top: "0px", width: "1280px", height: "480px" });
		const s = this.s = G.cadre(this.h, 0, 0, 1280, 480, 1); this.n = G.Md302.n = (G.Md302.n || 0) + 1; this.noir = G.el("g", {}, s); this.vol = new G.Groupe(s); this.acc = new G.Groupe(s);
		this.gauche(this.zone(this.vol.n, 0, 0, 640, 480, "g")); this.droite(G.el("g", { transform: "translate(640 0)" }, this.vol.n)); this.accueil(this.acc.n);
		this.reg = new G.Groupe(s); G.rect(this.reg.n, 170, 180, 300, 120, S.nuit, { stroke: S.cadre, "stroke-width": 3 }); new G.Texte(this.reg.n, 320, 220, 30, { s: "BRIGHTNESS", a: "middle" }); G.rect(this.reg.n, 200, 245, 240, 26, "none", { stroke: S.blanc, "stroke-width": 2 }); this.jl = G.rect(this.reg.n, 203, 248, 0, 20, S.blanc); this.reg.voir(false);
		this.ombre = G.rect(s, 0, 0, 1280, 480, "#000", { opacity: 0 }); this.o = 0; this.e = -1;
	}
	/* groupe decoupe a une fenetre fixe */
	zone(p, x, y, l, h, nom) { const c = "md" + this.n + nom, d = G.el("clipPath", { id: c }, p); G.rect(d, x, y, l, h, "#fff"); return G.el("g", { "clip-path": "url(#" + c + ")" }, p); }
	accueil(p) {
		const S = G.SEC; G.rect(p, 0, 0, 1280, 480, "#000"); new G.Texte(p, 320, 215, 92, { s: "MD302", a: "middle", c: S.blanc }); new G.Texte(p, 320, 275, 31, { s: "STANDBY ATTITUDE MODULE", a: "middle", c: "#b9bfd0" });
		this.am = new G.Texte(p, 960, 250, 36, { a: "middle", c: S.blanc });
	}
	gauche(p) {
		const S = G.SEC, B = S.blanc, cx = 320, cy = 240;
		/* monde : ciel, sol et echelle de tangage montent et descendent, puis tout tourne autour du centre */
		this.monde = new G.Groupe(p); this.glisse = new G.Groupe(this.monde.n); const g = this.glisse.n; G.rect(g, -700, -1400, 2040, 1640, S.ciel); G.rect(g, -700, 240, 2040, 1640, S.sol); G.rect(g, -700, 234, 2040, 12, B);
		this.ech = [];
		for (let a = -90; a <= 90; a += 5) { if (!a) { continue; } const y = cy - a * S.tangage, l = a % 10 ? 33 : 77, q = G.el("g", {}, g); G.rect(q, cx - l, y - 6, l * 2, 12, B); const T = a % 10 ? [] : [-1, 1].map(d => new G.Trait(q, cx + d * (l + 31), y + 14, 28, { s: "" + Math.abs(a), a: "middle", e: 0.88, t: 0.19, g: 0.14 })); this.ech.push({ a: a, n: q, v: true, T: T }); }
		/* chevrons rouges au-dela de 45 degres : ils montrent le chemin de l'horizon */
		[-80, -70, -60, -50, 50, 60, 70, 80].forEach(a => { const y = cy - a * S.tangage, d = a > 0 ? 1 : -1; G.forme(g, "M" + (cx - 46) + " " + (y - 15 * d) + "L" + cx + " " + (y + 23 * d) + "L" + (cx + 46) + " " + (y - 15 * d), "none", "#e01818", 13); });
		/* echelle de roulis : elle tourne avec l'horizon ; reperes 0, 10, 20, 30, 45, 60 */
		const r = this.monde.n, m = (a, l, e) => G.rect(r, cx - e / 2, cy - 214 - l / 2, e, l, B, { rx: 3, transform: "rotate(" + a + " " + cx + " " + cy + ")" }); G.forme(r, "M" + (cx - 17) + " 4H" + (cx + 17) + "L" + cx + " 50Z", B);
		[-1, 1].forEach(d => { m(10 * d, 30, 11); m(20 * d, 31, 11); m(30 * d, 44, 14); G.forme(r, "M" + (cx - 11) + " " + (cy - 217) + "H" + (cx + 11) + "L" + cx + " " + (cy - 194) + "Z", B).setAttribute("transform", "rotate(" + 45 * d + " " + cx + " " + cy + ")"); m(60 * d, 44, 14); });
		/* fixe : pointe de roulis, avion */
		G.forme(p, "M" + cx + " 53L" + (cx + 16) + " 95H" + (cx - 16) + "Z", B); G.forme(p, "M" + cx + " 237L" + (cx + 87) + " 285H" + (cx - 87) + "Z", S.or); G.rect(p, 92, 235, 95, 19, S.or); G.rect(p, 454, 235, 95, 19, S.or);
		/* bille */
		this.gb = new G.Groupe(p); const pb = p; p = this.gb.n; G.rect(p, 28, 402, 188, 30, "rgba(30,30,44,.62)"); this.bille = new G.Groupe(p); G.el("circle", { cx: 122, cy: 417, r: 14, fill: B }, this.bille.n); G.rect(p, 101, 402, 5, 30, B); G.rect(p, 138, 402, 5, 30, B); p = pb;
		/* cap : 4,77 px par degre, un trait tous les 10, un nom tous les 30 */
		const z = this.zone(p, 0, 424, 640, 56, "c"); this.ruban = new G.Groupe(z); const N = { 0: "N", 90: "E", 180: "S", 270: "W" };
		for (let a = -90; a <= 450; a += 10) { const x = a * S.cap, v = (a + 360) % 360; if (v % 30 === 0) { new G.Trait(this.ruban.n, x, 475, N[v] ? 43 : 39, { s: N[v] || "" + v / 10, a: "middle", e: 0.83, t: 0.18, g: 0.12 }); } else { G.rect(this.ruban.n, x - 6, 449, 12, 30, B, { rx: 4 }); } }
		G.rect(p, 260, 426, 123, 50, S.nuit, { stroke: S.cadre, "stroke-width": 9 }); this.tcap = new G.Trait(p, 321, 470.5, 39, { a: "middle", e: 0.88, t: 0.17, m: 28.5 });
		/* pile interne : dessin de pile et minutes restantes, seulement sans courant de bord [E] */
		this.pile = new G.Groupe(p); const q = this.pile.n; G.rect(q, 14, 14, 62, 30, S.nuit, { stroke: B, "stroke-width": 3 }); G.rect(q, 77, 22, 6, 14, B); this.jp = G.rect(q, 18, 18, 0, 22, "#6fd000"); this.tp = new G.Texte(q, 92, 39, 27, { c: B });
		/* croix rouge sur l'assiette pendant l'essai */
		this.croix = new G.Groupe(p); G.rect(this.croix.n, 0, 0, 640, 422, "#000"); G.forme(this.croix.n, "M40 40L600 385M600 40L40 385", "none", "#e01818", 12);
	}
	droite(p) {
		const S = G.SEC, B = S.blanc; G.rect(p, 0, 0, 640, 480, S.nuit); const z = this.zone(p, 0, 0, 640, 480, "d");
		/* vitesse : bandes du manuel p68, valables pour l'instrument de secours ; 8,45 px par noeud */
		const R = S.ligne; this.v = new G.Groupe(z); const y = k => R - k * S.kt, bande = (a, b, c) => G.rect(this.v.n, 0, y(b), 31, (b - a) * S.kt, c); bande(-10, 20, S.nuit); bande(20, 65, "#e01818"); bande(65, 122, B); bande(122, 266, S.vert);
		for (let k = 266, i = 0; k < 420; k += 2, i++) { bande(k, k + 2, i % 2 ? B : "#e01818"); }
		for (let k = 20; k <= 420; k += 5) { if (k % 10) { G.rect(this.v.n, 36, y(k) - 8, 13, 16, B, { rx: 5 }); } else { G.rect(this.v.n, 35, y(k) - 8, 26, 16, B, { rx: 3 }); new G.Trait(this.v.n, 75, y(k) + 17.5, 35, { s: "" + k, e: 0.8, t: 0.19, g: 0.08 }); } }
		/* altitude : 1,06 px par pied ; un trait tous les 100 ft, un demi-trait a 50 ft, un point a 25 et 75 ft ; sept nombres reemployes, centaines a 499 px, milliers plus grands alignes par le haut */
		this.a = new G.Groupe(z); this.na = []; for (let i = -3; i <= 3; i++) { const g = this.a.n, yy = -i * 100 * S.ft; G.rect(g, 576, yy - 8, 37, 17, B, { rx: 3 }); G.rect(g, 588, yy - 50 * S.ft - 8, 25, 16, B, { rx: 3 }); [25, 75].forEach(j => G.rect(g, 598, yy - j * S.ft - 8, 15, 16, B, { rx: 6 })); this.na.push({ i: i, m: new G.Trait(g, 494, yy + 23, 40, { a: "end", e: 0.8, t: 0.18, m: 27 }), c: new G.Trait(g, 499, yy + 17, 34, { e: 0.8, t: 0.19, g: 0.07 }) }); }
		this.tend = G.rect(z, 615, R, 25, 0, S.magenta);
		/* calage */
		new G.Trait(p, 336.5, 47.5, 35, { s: "BARO", a: "middle", t: 0.18, g: 0.17 }); G.rect(p, 268, 53, 133, 55, S.nuit, { stroke: B, "stroke-width": 4 }); this.cal = new G.Trait(p, 335, 99, 38, { a: "middle", e: 0.84, t: 0.18, m: 27.5 });
		/* le ruban d'altitude s'efface dans tout le rectangle qui contient la fenetre et le mot FEET (sur la photo, le nombre du dessous ne commence qu'a y = 333) ; celui de vitesse passe sous la fenetre seulement (photo : 110 visible entier sous la partie basse) */
		G.rect(p, 330, 160, 239, 170, S.nuit);
		/* fenetres de lecture ; leurs pointes, posees sur la fenetre, visent la reglette */
		G.forme(p, "M66 " + (R - 17) + "L49 " + R + "L66 " + (R + 17) + "Z", B, null); G.forme(p, "M68 202H180V165H243V321H180V284H68Z", S.nuit, S.cadre, 7); G.forme(p, "M565 " + (R - 17) + "L583 " + R + "L565 " + (R + 17) + "Z", B, null); G.forme(p, "M336 202H485V165H564V321H485V284H336Z", S.nuit, S.cadre, 7);
		new G.Trait(p, 209, 359, 30, { s: "KTS", a: "middle", t: 0.18, g: 0.17 }); new G.Trait(p, 400.5, 325, 31, { s: "FEET", a: "middle", t: 0.18, g: 0.17 });
		/* chiffres : hauteur 57 au pas de 67,5 pour la vitesse, 45 au pas de 62 pour l'altitude ; a l'arret sur un chiffre, les voisins restent juste caches dans la partie basse de la fenetre */
		const u = this.zone(p, 183.5, 168.5, 56, 149, "u"), d = this.zone(p, 71.5, 205.5, 105, 75, "e"), v1 = { e: 0.9, t: 0.17 }; this.ru = new G.Rouleau(u, 210, R + 28.5, 57, 67.5, v1); this.rd = new G.Rouleau(d, 159, R + 28.5, 57, 67.5, v1); this.rc = new G.Rouleau(d, 105, R + 28.5, 57, 67.5, v1);
		const a = this.zone(p, 488.5, 168.5, 72, 149, "f"), b = this.zone(p, 339.5, 205.5, 142, 75, "h"); this.a20 = new G.Rouleau(a, 524, R + 22.5, 45, 62, { m: 36.5, e: 0.97, t: 0.17 }); this.a100 = new G.Rouleau(b, 464, R + 22.5, 45, 62, { e: 0.97, t: 0.17 }); this.am2 = new G.Rouleau(b, 419, R + 22.5, 45, 62, { e: 0.97, t: 0.17 }); this.am1 = new G.Rouleau(b, 374, R + 22.5, 45, 62, { e: 0.97, t: 0.17 });
		this.moins = [419, 374].map(x => new G.Trait(b, x, R + 22.5, 45, { s: "\u2212", a: "middle", t: 0.17 })); /* signe place juste devant le premier chiffre */
	}
	/* chiffres roulants : v valeur, u unite du rouleau de droite (1 noeud, 20 pieds). Le rouleau suivant ne tourne que pendant le dernier pas */
	static suivant(v, pas, dernier) { const r = v % pas, f = r > pas - dernier ? (r - pas + dernier) / dernier : 0; return [Math.floor(v / pas), f]; }
	majVitesse(ias) {
		const hs = ias < 20, v = hs ? 0 : Math.min(ias, 419); this.v.place("translate(0 " + (Math.max(ias, 0) * G.SEC.kt).toFixed(1) + ")");
		if (hs) { if (!this.hs) { this.hs = true; [this.ru, this.rd, this.rc].forEach(r => r.maj("", "\u2013", "", 0)); } return; } this.hs = false;
		const n = Math.floor(v), D = G.Md302.suivant(v, 10, 1), C = G.Md302.suivant(v, 100, 1), t = (x, cache) => x <= 0 && cache ? "" : "" + ((x % 10) + 10) % 10; this.ru.maj(t(n + 9), t(n), t(n + 1), v - n);
		this.rd.maj(t(D[0] - 1), t(D[0], D[0] === 0), t(D[0] + 1), D[1]); this.rc.maj("", t(C[0], true), t(C[0] + 1), C[1]);
	}
	majAltitude(alt) {
		const S = G.SEC, v = Math.abs(alt), b = Math.round(alt / 100); this.a.place("translate(0 " + (S.ligne + (alt - b * 100) * S.ft).toFixed(1) + ")");
		if (b !== this.b) { this.b = b; this.na.forEach(q => { const x = (b + q.i) * 100, t = "" + Math.abs(x); q.m.mettre((x < 0 ? "\u2212" : "") + t.slice(0, -3)); q.c.x = x ? 499 : 545; q.c.mettre(t.slice(-3)); /* le zero seul se range sous les unites */ }); }
		const n = Math.floor(v / 20), p2 = k => ("0" + (((k * 20) % 100) + 100) % 100).slice(-2), C = G.Md302.suivant(v, 100, 20), M = G.Md302.suivant(v, 1000, 20), D = G.Md302.suivant(v, 10000, 20), t = (x, cache) => x <= 0 && cache ? "" : "" + ((x % 10) + 10) % 10;
		const neg = alt < 0; this.a20.maj(p2(Math.abs(n - 1)), p2(n), p2(n + 1), v / 20 - n, neg); this.a100.maj("", t(C[0]), t(C[0] + 1), C[1], neg); this.am2.maj("", t(M[0], M[0] === 0), t(M[0] + 1), M[1], neg); this.am1.maj("", t(D[0], true), t(D[0] + 1), D[1], neg); this.moins[0].voir(alt <= -1 && v < 980); this.moins[1].voir(alt <= -1 && v >= 980);
	}
	maj(e) {
		const S = G.SEC, on = e.marche > 0;
		if (e.marche !== this.e) { this.e = e.marche; this.vol.voir(e.marche >= 2); this.acc.voir(e.marche === 1); this.am.mettre("Starting"); this.croix.voir(e.marche === 2); this.gb.voir(e.marche === 3); this.noir.setAttribute("visibility", "hidden"); }
		const o = on ? Math.round((1 - G.borner(e.lum, 0.05, 1)) * 100) / 100 : 1; if (o !== this.o) { this.o = o; this.ombre.setAttribute("opacity", o); } if (!on) { return; }
		const nez = -e.tangage; this.monde.place("rotate(" + (Math.round(e.roulis * 10) / 10) + " 320 240)"); this.glisse.place("translate(0 " + (Math.round(nez * S.tangage * 4) / 4) + ")");
		this.ech.forEach(q => { const d = (nez - q.a) * S.tangage, v = d > -150 && d < 152; q.T.forEach(t => t.voir(d > -112)); /* pres de l'echelle de roulis, le vrai garde le trait sans le nombre (photos) */ if (v !== q.v) { q.v = v; q.n.setAttribute("visibility", v ? "inherit" : "hidden"); } });
		this.bille.place("translate(" + Math.round(G.borner(e.bille, -1, 1) * 78) + " 0)"); const c = ((e.cap % 360) + 360) % 360; this.ruban.place("translate(" + (321 - c * S.cap).toFixed(1) + " 0)"); this.tcap.mettre(("00" + (Math.round(c) % 360 || 360)).slice(-3));
		this.pile.voir(e.pile !== null); if (e.pile !== null) { this.tp.mettre(Math.max(0, Math.ceil(e.pile)) + " min"); const l = Math.round(G.borner(e.pile / 60, 0, 1) * 54); if (l !== this.lp) { this.lp = l; this.jp.setAttribute("width", l); this.jp.setAttribute("fill", e.pile < 15 ? "#e01818" : "#6fd000"); } }
		this.majVitesse(e.ias); this.majAltitude(e.alt); this.cal.mettre(e.pouces ? (e.calage / 33.8639).toFixed(2) : "" + Math.round(e.calage));
		const t = Math.round(G.borner(e.vz / 10 * S.ft, -236, 236)); if (t !== this.t) { this.t = t; this.tend.setAttribute("y", t > 0 ? S.ligne - t : S.ligne); this.tend.setAttribute("height", Math.abs(t) < 4 ? 0 : Math.abs(t)); }
		this.reg.voir(!!e.reglage); if (e.reglage) { const l = Math.round(e.lum * 234); if (l !== this.ll) { this.ll = l; this.jl.setAttribute("width", l); } }
	}
};
/* prise statique de secours : ecart de vitesse et d'altitude tire des tables d'etalonnage du manuel (p416 prise normale, p417 prise de secours, BLEED AUTO), vitesse corrigee en fonction de la vitesse lue */
G.STATIQUE = { normale: [[[125, 128], [150, 154], [175, 179], [200, 205], [225, 230], [250, 255], [266, 271]], [[70, 69], [80, 80], [90, 90], [100, 101], [120, 121], [140, 141], [160, 162]], [[60, 58], [70, 68], [80, 78], [90, 88], [100, 98], [110, 108], [120, 118]]], secours: [[[125, 124], [150, 149], [175, 174], [200, 199], [225, 224], [250, 249], [271, 270]], [[70, 70], [80, 80], [90, 90], [100, 100], [120, 120], [140, 139], [160, 159]], [[60, 59], [70, 69], [80, 79], [90, 90], [100, 100], [110, 110], [120, 120]]] };
G.statiqueSecours = function (ias, altP, volets) {
	const i = volets > 22 ? 2 : volets > 5 ? 1 : 0, hors = (T, v) => { const a = T[0], b = T[T.length - 1]; return v < a[0] ? v + a[1] - a[0] : v > b[0] ? v + b[1] - b[0] : G.table(T, v); }, inv = T => T.map(q => [q[1], q[0]]); if (ias < 20) { return { ias: ias, altP: altP }; }
	const lue = hors(inv(G.STATIQUE.secours[i]), hors(G.STATIQUE.normale[i], ias)), qc = v => 1013.25 * (Math.pow(1 + 0.2 * v * v / 437600, 3.5) - 1), ps = 1013.25 * Math.pow(1 - altP / 145442.16, 5.25588) - (qc(lue) - qc(ias)); /* 437 600 = carre de 661,5 kt */
	return { ias: lue, altP: 145442.16 * (1 - Math.pow(ps / 1013.25, 0.190263)) };
};
G.altCalee = (altP, hpa) => altP + 145442.16 * (Math.pow(hpa / 1013.25, 0.190263) - 1);
/* afficheur du compteur d'heures, 512 x 125 (vitre de 42,6 x 10,4 mm) : heures et dixiemes pendant 10 s apres le poussoir DISPLAY.
   Au repos, les photos 03a et 03b montrent une face gris violet unie ; sur l'avion plus ancien de la photo 03d, l'afficheur est a cristaux liquides,
   chiffres a sept segments sombres sur fond gris. D'ou le choix : segments sombres sur la meme face gris violet [E]. */
G.SEPT = ["abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgedc", "abc", "abcdefg", "abcdfg"];
G.Horametre = class {
	constructor(hote) {
		this.h = G.div(hote, "tbm", { left: "0px", top: "0px", width: "512px", height: "125px", background: "#66637a" }); const s = G.cadre(this.h, 0, 0, 512, 125, 1), c = "#14122a";
		/* un segment horizontal ou vertical, bouts en pointe */
		const H = (x, y, l, e) => "M" + x + " " + y + "l" + e + " " + -e + "h" + (l - 2 * e) + "l" + e + " " + e + "l" + -e + " " + e + "h" + -(l - 2 * e) + "Z", V = (x, y, l, e) => "M" + x + " " + y + "l" + e + " " + e + "v" + (l - 2 * e) + "l" + -e + " " + e + "l" + -e + " " + -e + "v" + -(l - 2 * e) + "Z";
		this.c = []; for (let i = 0; i < 6; i++) {
			const x = i < 5 ? 42 + 68 * i : 408, g = new G.Groupe(s), o = {}; g.voir(false);
			o.a = H(x + 1, 21, 44, 5); o.g = H(x + 1, 62.5, 44, 5); o.d = H(x + 1, 104, 44, 5); o.f = V(x, 22, 39.5, 5); o.b = V(x + 46, 22, 39.5, 5); o.e = V(x, 63.5, 39.5, 5); o.c = V(x + 46, 63.5, 39.5, 5);
			const f = {}; Object.keys(o).forEach(k => { f[k] = G.forme(g.n, o[k], c); }); this.c.push({ g: g, f: f, v: null });
		}
		this.pt = new G.Groupe(s); G.rect(this.pt.n, 382, 98, 11, 11, c); this.pt.voir(false); this.t = { s: null };
	}
	maj(heures, allume) {
		const s = allume ? (Math.floor(G.borner(heures || 0, 0, 99999.9) * 10 + 1e-6) / 10).toFixed(1) : ""; if (s === this.t.s) { return; } this.t.s = s;
		const n = s.replace(".", ""), d = 6 - n.length; this.pt.voir(s !== "");
		for (let i = 0; i < 6; i++) { const q = this.c[i], v = i >= d ? +n[i - d] : -1; if (q.v === v) { continue; } q.v = v; q.g.voir(v >= 0); if (v >= 0) { for (const k in q.f) { q.f[k].setAttribute("visibility", G.SEPT[v].indexOf(k) >= 0 ? "inherit" : "hidden"); } } }
	}
};

/* ================ 71_secours_jeu ================ */
/* 71_secours_jeu.js : pages a part, hors du G3000. ?page=md302 (1 280 x 480) ou ?page=horametre (512 x 125) */
class Tbm960Secours extends BaseInstrument {
	constructor() { super(); this.p = null; this.t0 = undefined; this.lum = 1; this.av = 0; this.depuis = 0; this.menu = 0; this.cal0 = 0; this.pas = 0; }
	get templateID() { return "TBM960_SECOURS"; }
	get isInteractive() { return false; }
	connectedCallback() {
		super.connectedCallback(); G.style(G.ADRESSE.replace(/Secours\/$/i, "")); /* memes caracteres que les pages du G3000 ; le jeu met cette adresse en minuscules */ const u = String(this.getAttribute("url") || this.getAttribute("Url") || window.location.search || ""), r = this.querySelector("#Secours");
		this.heures = /page=horametre/i.test(u); this.p = this.heures ? new G.Horametre(r) : new G.Md302(r);
	}
	Update() { super.Update(); try { this.un(); } catch (e) { const m = String(e); if (!G.defauts[m]) { G.defauts[m] = 1; console.error("TBM960_Secours : " + m + "\n" + (e.stack || "")); } } }
	un() {
		/* battement lu par la page Display Status des ecrans tactiles */
		if (!this.heures) { const k = Math.floor(performance.now() / 2000); if (k !== this.vie) { this.vie = k; G.ecrireL("SEC_VIE", k % 10000 + 1); G.ecrireL("SEC_VERSION", parseInt(String(G.VERSION).slice(-4), 16) || 0); G.ecrireL("SEC_DEFAUTS", Object.keys(G.defauts).length); } }
		if (!this.p) { return; } const t = performance.now(), dt = this.t0 === undefined ? 0 : G.borner((t - this.t0) / 1000, 0, 0.5); this.t0 = t;
		if (this.heures) { this.p.maj(G.L("HORAMETRE"), G.L("HORAMETRE_ECRAN") > 0.5); return; }
		const sec = G.lire("CIRCUIT ON:" + G.num("circuit", "Circuit_STBY_INSTR"), "bool") > 0.5, on = sec || G.L("MD302") > 0.5; /* sur le courant de bord, il est toujours allume (p151) */ this.depuis = on ? this.depuis + dt : 0; if (!on) { this.p.maj({ marche: 0, lum: 0 }); return; }
		/* accueil 5 s puis essai 3 s, comme le vrai a la mise en route ; en vol, il est deja en service quand le vol commence */
		const s = this.depuis > 8 || (this.depuis < 1 && G.lire("SIM ON GROUND", "bool") < 0.5) ? 3 : this.depuis > 5 ? 2 : 1; if (s === 3 && this.depuis < 8) { this.depuis = 9; }
		let cal = G.L("MD302_CALAGE"); if (cal < 700) { cal = 1013.25; G.ecrireL("MD302_CALAGE", cal); }
		/* un cran de molette vaut 1 hPa ou 0,01 pouce, selon l'unite montree */
		const hpa = G.L("MD302_HPA") > 0.5, pas = hpa ? 1 : 0.338639; if (pas !== this.pas) { this.pas = pas; G.ecrireL("MD302_PAS", pas); }
		/* menu ouvert : la molette regle la luminosite, le calage ne bouge pas ; fermeture apres 10 s sans y toucher */
		const m = G.L("MD302_MENU") > 0.5; if (m && !this.menu) { this.cal0 = cal; this.av = 0; } this.menu = m; if (m) { this.av += dt; if (cal !== this.cal0) { this.lum = G.borner(this.lum + (cal > this.cal0 ? 0.05 : -0.05), 0.1, 1); this.av = 0; G.ecrireL("MD302_CALAGE", this.cal0); cal = this.cal0; } if (this.av > 10) { G.ecrireL("MD302_MENU", 0); } }
		let ias = G.lire("AIRSPEED INDICATED", "knots"), alt = G.lire("PRESSURE ALTITUDE", "feet"); if (G.L("STATIQUE_SECOURS") > 0.5) { const q = G.statiqueSecours(ias, alt, G.lire("TRAILING EDGE FLAPS LEFT ANGLE", "degrees")); ias = q.ias; alt = q.altP; }
		this.p.maj({ marche: s, roulis: G.lire("PLANE BANK DEGREES", "degrees"), tangage: G.lire("PLANE PITCH DEGREES", "degrees"), cap: G.lire("PLANE HEADING DEGREES MAGNETIC", "degrees"), bille: G.lire("TURN COORDINATOR BALL", "position 128") / 127, ias: ias, alt: G.altCalee(alt, cal), vz: G.lire("VERTICAL SPEED", "feet per minute"), calage: cal, pouces: !hpa, pile: sec ? null : 60 - G.L("MD302_PILE") / 60, lum: this.lum, reglage: m });
	}
}
registerInstrument("tbm960-secours", Tbm960Secours);

})();
