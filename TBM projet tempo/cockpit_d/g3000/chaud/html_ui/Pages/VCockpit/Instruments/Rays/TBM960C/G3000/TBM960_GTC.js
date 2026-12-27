(function (sdk, garmin, common, gtc) {
"use strict";
const G = { VERSION: "24.12 22:53 f6d1" };
G.ADRESSE = ((document.currentScript && document.currentScript.src) || "coui://html_ui/Pages/VCockpit/Instruments/Rays/TBM960C/G3000/").replace(/[^\/]*$/, "");
G.VERSION = G.VERSION || "?";
G.K = 2 / 3;
G.NS = "http://www.w3.org/2000/svg";
G.C = { vert: "#00ff00", jaune: "#ffff00", rouge: "#e11414", cyan: "#00ffff", magenta: "#ff00ff", blanc: "#ffffff", gris: "#808080", cadre: "#555555", noir: "#000000", bleu: "#0000ff" };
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
G.cadre = function (parent, x, y, l, h, k) {
const s = G.el("svg", { viewBox: x + " " + y + " " + l + " " + h, width: l * k, height: h * k }, parent);
s.style.position = "absolute"; s.style.left = x * k + "px"; s.style.top = y * k + "px"; s.style.width = l * k + "px"; s.style.height = h * k + "px";
return s;
};
G.rect = (p, x, y, l, h, c, att) => { const e = G.el("rect", { x: x, y: y, width: l, height: h, fill: c }, p); for (const k in att) { e.setAttribute(k, att[k]); } return e; };
G.trait = (p, x1, y1, x2, y2, c, e, att) => { const o = G.el("line", { x1: x1, y1: y1, x2: x2, y2: y2, stroke: c, "stroke-width": e }, p); for (const k in att) { o.setAttribute(k, att[k]); } return o; };
G.forme = (p, d, plein, trait, e, att) => { const o = G.el("path", { d: d, fill: plein || "none" }, p); if (trait) { o.setAttribute("stroke", trait); o.setAttribute("stroke-width", e || 1); } for (const k in att) { o.setAttribute(k, att[k]); } return o; };
G.vider = e => { while (e.firstChild) { e.removeChild(e.firstChild); } };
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
G.fixes = (p, L) => { for (let i = 0; i < L.length; i++) { new G.Texte(p, L[i][1], L[i][2], L[i][3], { s: L[i][0], e: L[i][4], c: L[i][5], a: L[i][6] }); } };
G.Groupe = class {
constructor(p) { this.n = G.el("g", {}, p); this.v = true; this.t = ""; }
voir(b) { if (b !== this.v) { this.v = b; this.n.setAttribute("visibility", b ? "inherit" : "hidden"); } return this; }
place(t) { if (t !== this.t) { this.t = t; this.n.setAttribute("transform", t); } return this; }
en(x, y) { return this.place("translate(" + Math.round(x * 4) / 4 + " " + Math.round(y * 4) / 4 + ")"); }
tour(a, x, y) { return this.place("rotate(" + Math.round(a * 10) / 10 + " " + x + " " + y + ")"); }
};
G.borner = (v, a, b) => v < a ? a : v > b ? b : v;
G.table = (T, v) => {
if (v <= T[0][0]) { return T[0][1]; }
for (let i = 1; i < T.length; i++) { if (v <= T[i][0]) { return T[i - 1][1] + (T[i][1] - T[i - 1][1]) * (v - T[i - 1][0]) / (T[i][0] - T[i - 1][0]); } }
return T[T.length - 1][1];
};
G.pas = (v, p) => Math.round(v / p) * p;
G.Duree = class { constructor() { this.t = 0; } maj(vrai, dt) { this.t = vrai ? this.t + dt : 0; return this.t; } };
G.teinte = (c, f) => { let s = "#"; for (let i = 1; i < 7; i += 2) { const h = Math.round(parseInt(c.substr(i, 2), 16) * f).toString(16); s += h.length < 2 ? "0" + h : h; } return s; };
G.polaire = (cx, cy, r, a) => { const t = a * Math.PI / 180; return (cx + r * Math.sin(t)).toFixed(2) + " " + (cy - r * Math.cos(t)).toFixed(2); };
G.arc = (cx, cy, r, a, b) => "M" + G.polaire(cx, cy, r, a) + "A" + r + " " + r + " 0 " + (b - a > 180 ? 1 : 0) + " 1 " + G.polaire(cx, cy, r, b);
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
G.index = function (p, sens, L, E, P, c, lettre) {
const g = new G.Groupe(p), e = E / 2, t = sens === "d" ? "" : sens === "g" ? "rotate(180)" : sens === "h" ? "rotate(-90)" : "rotate(90)", f = G.el("g", t ? { transform: t } : {}, g.n);
G.forme(f, "M0 0L" + -P + " " + -e + "H" + -L + "V" + e + "H" + -P + "Z", c, G.C.noir, 2.4, { "stroke-linejoin": "miter" });
G.forme(f, "M0 0L" + -P + " " + -e + "H" + -L + "V" + e + "H" + -P + "Z", c);
const o = [0.66, 0.78, 0.9];
for (let i = 0; i < 3; i++) { G.rect(f, -L, -e + i, L - P, 1, G.teinte(c, o[i])); G.rect(f, -L, e - 1 - i, L - P, 1, G.teinte(c, o[i])); }
if (lettre) { new G.Texte(g.n, 0, sens === "b" ? -6 : 18.8, 15.7, { s: lettre, a: "middle", c: G.C.noir }); }
return g;
};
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
G.style = function (adresse) {
if (document.getElementById("tbm960-style")) { return; }
const s = document.createElement("style");
s.id = "tbm960-style";
s.textContent = "@font-face{font-family:'TBM960 Ecran';src:url('" + adresse + "Fonts/TBM960Ecran.ttf') format('truetype')}"
+ "@font-face{font-family:'TBM960 Ecran Fin';src:url('" + adresse + "Fonts/TBM960EcranFin.ttf') format('truetype')}"
+ ".tbm{position:absolute;overflow:hidden;background:#000;font-family:'TBM960 Ecran'}.tbm svg{overflow:hidden}.tbm text{font-family:'TBM960 Ecran';white-space:pre}.tbm text.tbm-fin{font-family:'TBM960 Ecran Fin'}";
document.head.appendChild(s);
};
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
G.Seuil = class { constructor(a, b) { this.a = a; this.b = b; this.v = false; } maj(x) { const bas = this.a < this.b; if (this.v ? (bas ? x > this.b : x < this.b) : (bas ? x < this.a : x > this.a)) { this.v = !this.v; } return this.v; } };
G.MESURES = ["cMesures1", "cMesures2", "cJauge1", "cJauge2"];
G.Lecture = class {
constructor(role) {
const m = this.m = { cas: [], casDepuis: 0, lfe: null, lfeNom: "", lfeDest: null, repere: null, vBus: [0, 0, 0, 0, 0], portes: [0, 0, 0, 0, 0], usure: {}, comRx1: 0, comRx2: 0, comTx1: 0, comTx2: 0 };
this.v = {}; this.T = [{ p: 0, L: [], i: 0, r: 0 }, { p: 0.2, L: [], i: 0, r: 0 }, { p: 1, L: [], i: 0, r: 0 }]; this.fms = null; this.gpsVu = 0;
const tout = role !== "GTC", a = (g, c, n, u, f) => { this.T[g].L.push([c, n, u || "number", f || 1]); this.v[c] = 0; }, L = (g, c, n) => a(g, c, G.PRE + n), e = (genre, nom) => ":" + G.num(genre, nom);
L(1, "sys", "SYS_T1"); L(1, "etat", "FADEC_ETAT"); L(0, "ng", "NG_PCT"); L(0, "itt", "ITT_C"); L(1, "ventilT", "VENTIL_T"); L(1, "demAttente", "DEM_ATTENTE"); L(1, "ventilManuelle", "VENTIL_MANUELLE"); L(1, "modeMoteur", "ENGINE_MODE");
a(1, "manette", "GENERAL ENG THROTTLE LEVER POSITION:1", "percent"); a(1, "feu", "GENERAL ENG COMBUSTION:1", "bool"); a(1, "allumage", "TURB ENG IS IGNITING:1", "bool"); a(1, "starter", "GENERAL ENG STARTER:1", "bool"); a(1, "jNg", "TURB ENG N1:1", "percent");
L(1, "selecteur", "SELECTEUR"); a(1, "pompe", "FUELSYSTEM PUMP ACTIVE:1", "bool"); a(1, "fuelPsi", "GENERAL ENG FUEL PRESSURE:1", "psi"); L(1, "lfeV", "LFE"); L(1, "lfeSource", "LFE_SOURCE"); L(1, "lfeSaisie", "LFE_SAISIE"); L(1, "cabAlt", "CAB_ALT"); L(1, "cabTaux", "CAB_VZ"); L(1, "cabDiff", "CAB_DP");
if (!tout) {
[["hCell", "U_H_CELL"], ["hMot", "U_H_MOT"], ["departs", "U_DEPARTS"], ["atter", "U_ATTER"], ["durs", "U_DURS"], ["huile", "U_HUILE"], ["xItt", "DEP_ITT_S"], ["xNg", "DEP_NG_S"], ["xTrq", "DEP_TRQ_S"], ["xNp", "DEP_NP_S"], ["pneuN", "U_PNEU_N"], ["pneuG", "U_PNEU_G"], ["pneuD", "U_PNEU_D"], ["freinG", "U_FREIN_G"], ["freinD", "U_FREIN_D"], ["batt", "U_BATT"], ["demar", "U_DEMAR"], ["bougies", "U_BOUGIES"], ["filtre", "U_FILTRE"], ["chaud", "U_CHAUD"], ["compr", "U_COMPR"], ["helice", "U_HELICE"]].forEach(q => L(2, "u_" + q[0], q[1]));
} else {
L(0, "trq", "TRQ_PCT"); L(0, "np", "NP_TR"); a(0, "jTrq", "ENG TORQUE:1", "foot pounds", 1 / 24.42); a(0, "jNp", "PROP RPM:1", "rpm"); L(1, "oilP", "HUILE_PSI"); L(1, "oilC", "HUILE_C"); a(1, "jOilP", "GENERAL ENG OIL PRESSURE:1", "psi"); a(1, "jOilC", "GENERAL ENG OIL TEMPERATURE:1", "celsius"); L(1, "demT", "DEM_T"); L(1, "trqMax", "TRQ_DISPO"); a(1, "gph", "ENG FUEL FLOW GPH:1", "gallons per hour");
a(1, "com1", "COM ACTIVE FREQUENCY:1", "MHz"); a(1, "com1s", "COM STANDBY FREQUENCY:1", "MHz"); a(1, "com2", "COM ACTIVE FREQUENCY:2", "MHz"); a(1, "com2s", "COM STANDBY FREQUENCY:2", "MHz"); a(1, "emet2", "COM TRANSMIT:2", "bool");
a(1, "carbG", "FUELSYSTEM TANK QUANTITY:1", "gallons"); a(1, "carbD", "FUELSYSTEM TANK QUANTITY:2", "gallons"); L(1, "auxBp", "AUX_BP"); L(1, "selMan", "FUEL_MAN"); a(2, "masse", "TOTAL WEIGHT", "pounds", 0.45359237); a(2, "utilise", "GENERAL ENG FUEL USED SINCE START:1", "pounds", 1 / 6.7);
L(1, "genSel", "GENERATRICE"); L(1, "source", "SOURCE"); L(1, "barre", "BARRE"); L(1, "essTie", "ESS_TIE"); a(1, "g1i", "ELECTRICAL GENERATOR SWITCH:1", "bool"); a(1, "g1a", "ELECTRICAL GENERATOR ACTIVE:1", "bool"); a(1, "g1A", "ELECTRICAL GENERATOR AMPS:1", "amperes"); a(1, "g2i", "ELECTRICAL GENERATOR SWITCH:2", "bool"); a(1, "g2a", "ELECTRICAL GENERATOR ACTIVE:2", "bool"); a(1, "g2A", "ELECTRICAL GENERATOR AMPS:2", "amperes");
a(1, "batOn", "ELECTRICAL MASTER BATTERY:1", "bool"); a(1, "batV", "ELECTRICAL BATTERY VOLTAGE:1", "volts"); a(1, "batA", "ELECTRICAL BATTERY LOAD:1", "amperes"); a(1, "gpuOn", "EXTERNAL POWER ON:1", "bool"); a(1, "gpuPrise", "EXTERNAL POWER AVAILABLE:1", "bool"); L(1, "gpuCable", "GPU_CABLE");
["BusPrincipal", "ESS_BUS_1", "ESS_BUS_2", "BATT_BUS", "BUS_1", "BUS_2", "BUS_3", "BUS_4", "BUS_5"].forEach(n => a(1, "V_" + n, "ELECTRICAL BUS VOLTAGE" + e("bus", n), "volts"));
for (let i = 0; i < 5; i++) { a(1, "porte" + i, "INTERACTIVE POINT OPEN EX1:" + i, "percent over 100"); }
a(1, "volets", "TRAILING EDGE FLAPS LEFT ANGLE", "degrees"); a(1, "trimP", "ELEVATOR TRIM PCT EX2", "percent"); a(1, "trimD", "RUDDER TRIM PCT", "percent"); a(1, "trimG", "AILERON TRIM PCT", "percent"); a(1, "sol", "SIM ON GROUND", "bool"); a(1, "parc", "BRAKE PARKING POSITION", "bool"); a(1, "trainL", "GEAR HANDLE POSITION", "percent over 100");
a(1, "train0", "GEAR CENTER POSITION", "percent over 100"); a(1, "train1", "GEAR LEFT POSITION", "percent over 100"); a(1, "train2", "GEAR RIGHT POSITION", "percent over 100"); a(1, "ap", "AUTOPILOT MASTER", "bool"); a(1, "yd", "AUTOPILOT YAW DAMPER", "bool"); a(1, "alt", "PRESSURE ALTITUDE", "feet"); a(1, "ias", "AIRSPEED INDICATED", "knots");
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
const f = this.fms; m.lfeDest = f ? f.alt : null; m.lfeSource = Math.round(v.lfeSource); m.lfe = Math.round(v.lfeV); m.lfeNom = m.lfeSource === 1 && f ? f.nom : "";
if (!this.tout) { return; }
m.trq = Math.max(0, sys ? v.trq : v.jTrq); m.np = sys ? v.np : v.jNp; m.oilP = sys ? v.oilP : v.jOilP; m.oilC = sys ? v.oilC : v.jOilC; m.trqMax = v.trqMax > 5 ? v.trqMax : 100; m.comActif = v.emet2 ? 2 : 1;
m.pompeMode = v.auxBp > 1.5 ? "AUTO" : v.auxBp > 0.5 ? "ON" : "OFF"; m.selMode = m.reservoir === 0 ? "" : v.selMan ? "MAN" : "AUTO"; m.gwKg = v.masse; m.fuelUsed = v.utilise;
const sain = v.cAdc1 > 0 || G.MESURES.some(n => v[n] > 0); m.sansMesure = 0;
for (k = 0; k < 4; k++) { const on = v[G.MESURES[k]] > 0; if (on) { this.vuMes[k] = true; } if (this.durMes[k].maj(!on && (sain || this.vuMes[k]), this.dt) > 1.2) { m.sansMesure |= 1 << k; } }
if (v.cAudio > 0) { this.vuAudio = true; } m.sansAudio = this.vuAudio && !(v.cAudio > 0) ? 1 : 0;
m.genPri = v.g1i && v.g1a && v.jNg > 40 ? 1 : 0; m.genSec = v.g2i && v.g2a && v.jNg > 40 ? 1 : 0; m.genA = m.genPri ? Math.max(0, v.g1A) : m.genSec ? Math.max(0, v.g2A) : 0; m.genSel = Math.round(v.genSel);
m.vMain = v.V_BusPrincipal; m.vEss1 = v.V_ESS_BUS_1; m.vEss2 = v.V_ESS_BUS_2; m.vBattBus = v.V_BATT_BUS; for (k = 0; k < 5; k++) { m.vBus[k] = v["V_BUS_" + (k + 1)]; m.portes[k] = v["porte" + k]; }
m.vBatt = m.battV = v.batV > 1 ? v.batV : v.batOn ? m.vMain : 0; m.essV = m.vEss1; m.battA = v.batA; m.coupure = v.barre > 0.5 ? 0 : 1; m.gpuPrise = v.gpuPrise && v.gpuCable < 1 ? 1 : v.gpuCable > 0 ? 1 : 0;
m.p3 = m.etat === 4 && v.bleedAir && this.p3.maj(m.ng) ? 1 : 0; m.p25 = 0;
m.pitotG = v.cPitotG; m.pitotD = v.cPitotD; m.palette = v.cPitotD; m.trainFaux = Math.max(Math.abs(v.train0 - v.trainL), Math.abs(v.train1 - v.trainL), Math.abs(v.train2 - v.trainL)) > 0.01 ? 1 : 0;
}
ecritLfe() {
const f = this.fms, s = Math.round(this.v.lfeSource); if (s === 2) { return; }
if (f && (s !== 1 || Math.abs(this.v.lfeSaisie - f.alt) > 0.5)) { G.ecrireL("LFE_SAISIE", f.alt); G.ecrireL("LFE_SOURCE", 1); this.v.lfeSaisie = f.alt; this.v.lfeSource = 1; }
if (!f && s === 1) { G.ecrireL("LFE_SOURCE", 0); this.v.lfeSource = 0; }
}
};
G.NUM = {"bus":{"BusPrincipal":1,"BATT_BUS":2,"ESS_BUS_1":3,"ESS_BUS_2":4,"BusDeleste":5,"BUS_1":6,"BUS_2":7,"BUS_3":8,"BUS_4":9,"BUS_5":10,"Bus_GPS_NAV_1":11,"Bus_GPS_NAV_2":12,"Bus_NAV_RECOG_LIGHT":13,"Bus_CABIN":14,"Bus_PANEL_LIGHT":15,"Bus_ACCESS":16},"circuit":{"CircuitPanneau":1,"CircuitDemarreur":2,"CircuitAvionique":3,"Circuit_AP_SERVOS":4,"CircuitVolets":5,"Circuit_AIL_TRIM":6,"Circuit_RUD_TRIM":7,"CircuitTrain":8,"Circuit_MASTER":9,"Circuit_PFD_1":10,"Circuit_PFD_2":11,"Circuit_COM_1":12,"Circuit_COM_2":13,"Circuit_GPS_NAV_1":14,"Circuit_GPS_NAV_2":15,"Circuit_GPS_1":16,"Circuit_GPS_2":17,"Circuit_ADC_1":18,"Circuit_AHRS_1":19,"Circuit_ADC_2":20,"Circuit_AHRS_2":21,"Circuit_ENGINE_AIRFRAME_1":22,"Circuit_ENGINE_AIRFRAME_2":23,"Circuit_FUEL_GAGE_1":24,"Circuit_FUEL_GAGE_2":25,"Circuit_FADEC_CH_A":26,"Circuit_PASS_MASKS":27,"Circuit_STBY_INSTR":28,"Circuit_AUDIO":29,"Circuit_TOUCH_CTRL_1":30,"Circuit_XPDR_1":31,"Circuit_LDG_SIG":32,"Circuit_CPCS_PWR1":33,"Circuit_CAB_BLEED":34,"Circuit_AP_CTRL":35,"Circuit_XPDR_2":36,"Circuit_VDL":37,"Circuit_IGNITION":38,"Circuit_AIRFRAME_DE_ICE":39,"Circuit_INERT_DE_ICE":40,"Circuit_R_WS_DE_ICE":41,"Circuit_PITOT_L":42,"Circuit_PITOT_R_STALL":43,"Circuit_TOUCH_CTRL_2":44,"CircuitEclats":45,"Circuit_SHAKER":46,"Circuit_HOME_SAFE":47,"Circuit_ICE_DETEC":48,"Circuit_PROP_DE_ICE":49,"CircuitGivre":50,"Circuit_FLAPS_SIG":51,"Circuit_AIR_COND":52,"Circuit_CPCS_PWR2":53,"Circuit_A_C_COMP":54,"CircuitNavigation":55,"CircuitCabine":56,"CircuitReconnaissance":57,"Circuit_CABIN_DOORS":58,"Circuit_FADEC_CH_B":59,"Circuit_MFD":60,"Circuit_CABIN":61,"Circuit_ACCESS":62,"Circuit_PLAFONNIER_G":63,"Circuit_PLAFONNIER_D":64,"Circuit_PANEL_LIGHT":65,"Circuit_CB_LIGHT":66,"Circuit_PEDESTAL":67,"Circuit_TAS":68,"Circuit_WXR":69,"Circuit_DATA_LINK":70,"Circuit_LDG_CONT":71,"Circuit_SATCOM":72,"Circuit_SATCOM_HEATER":73,"Circuit_OXYGEN_PRESS":74,"Circuit_L_WS_DE_ICE":75,"Circuit_AOA":76,"Circuit_RADIO_ALTI":77,"Circuit_DME":78,"Circuit_FUEL_SEL":79,"CircuitPompeCarburant":80,"Circuit_EMER_LIGHT":81,"Circuit_GND_CLR":82,"CircuitCoffre":83,"Circuit_EPS":84,"CircuitPhareTrain":85,"CircuitAtterrissage":86,"CircuitAtterrissageDroit":87,"Circuit_PULSE_SYST":88,"Circuit_GND_FAN":89,"Circuit_CKPT_FAN":90,"Circuit_CAB_FAN":91,"Circuit_COND_FAN":92,"Circuit_CABINET":93,"Circuit_115_VAC_INVERTER":94,"Circuit_USB":95,"Circuit_SEATS_HEATERS":96,"Circuit_DATA_HUB":97,"Circuit_DIM_WINDOWS":98,"Circuit_115_VAC_PLUG":99,"Circuit_HEATERS_CMD":100},"line":{"Ligne_AP_SERVOS":1,"Ligne_FLAPS":2,"Ligne_AIL_TRIM":3,"Ligne_RUD_TRIM":4,"Ligne_LDG_GEAR":5,"Ligne_MASTER":6,"Ligne_PFD_1":7,"Ligne_COM_1":8,"Ligne_GPS_NAV_1":9,"Fil_GPS_NAV_1":10,"Fil_GPS_1":11,"Ligne_ADC_1":12,"Ligne_ENGINE_AIRFRAME_1":13,"Ligne_ENGINE_AIRFRAME_2":14,"Ligne_FUEL_GAGE_1":15,"Ligne_FUEL_GAGE_2":16,"Ligne_FADEC_CH_A":17,"Ligne_PASS_MASKS":18,"Ligne_STBY_INSTR":19,"Ligne_AUDIO":20,"Ligne_TOUCH_CTRL_1":21,"Ligne_XPDR_1":22,"Ligne_AHRS_1":23,"Ligne_LDG_SIG":24,"Ligne_CPCS_PWR1":25,"Ligne_CAB_BLEED":26,"Ligne_AP_CTRL":27,"Ligne_PFD_2":28,"Ligne_COM_2":29,"Ligne_GPS_NAV_2":30,"Fil_GPS_NAV_2":31,"Fil_GPS_2":32,"Ligne_ADC_2":33,"Ligne_XPDR_2":34,"Ligne_VDL":35,"Ligne_IGNITION":36,"Ligne_AIRFRAME_DE_ICE":37,"Ligne_INERT_DE_ICE":38,"Ligne_R_WS_DE_ICE":39,"Ligne_PITOT_L":40,"Ligne_TOUCH_CTRL_2":41,"Ligne_AHRS_2":42,"Ligne_STROBE_LIGHT":43,"Ligne_SHAKER":44,"Ligne_HOME_SAFE":45,"Ligne_ICE_DETEC":46,"Ligne_PROP_DE_ICE":47,"Ligne_ICE_LIGHT":48,"Ligne_FLAPS_SIG":49,"Ligne_AIR_COND":50,"Ligne_CPCS_PWR2":51,"Ligne_A_C_COMP":52,"Ligne_NAV_RECOG_LIGHT":53,"Fil_Navigation":54,"Fil_Reconnaissance":55,"Ligne_CABIN_DOORS":56,"Ligne_FADEC_CH_B":57,"Ligne_MFD":58,"Ligne_CABIN":59,"Fil_Cabine":60,"Fil_CABIN":61,"Fil_PLAFONNIER_G":62,"Fil_PLAFONNIER_D":63,"Ligne_PANEL_LIGHT":64,"Fil_PANEL_LIGHT":65,"Fil_PEDESTAL":66,"Fil_CB_LIGHT":67,"Ligne_TAS":68,"Ligne_WXR":69,"Ligne_DATA_LINK":70,"Ligne_LDG_CONT":71,"Ligne_SATCOM":72,"Ligne_SATCOM_HEATER":73,"Ligne_OXYGEN_PRESS":74,"Ligne_L_WS_DE_ICE":75,"Ligne_PITOT_R_STALL":76,"Ligne_AOA":77,"Ligne_RADIO_ALTI":78,"Ligne_DME":79,"Ligne_FUEL_SEL":80,"Ligne_AUX_BP":81,"Ligne_EMER_LIGHT":82,"Ligne_GND_CLR":83,"Ligne_ACCESS":84,"Fil_Coffre":85,"Fil_ACCESS":86,"Ligne_EPS":87,"Ligne_TAXI_LIGHT":88,"Ligne_LH_LDG_LIGHT":89,"Ligne_RH_LDG_LIGHT":90,"Ligne_PULSE_SYST":91,"Ligne_ESS_BUS_1":92,"Ligne_ESS_BUS_2":93,"Ligne_GND_FAN":94,"Ligne_CKPT_FAN":95,"Ligne_CAB_FAN":96,"Ligne_COND_FAN":97,"Ligne_CABINET":98,"Ligne_115_VAC_INVERTER":99,"Ligne_USB":100,"Ligne_SEATS_HEATERS":101,"Ligne_DATA_HUB":102,"Ligne_DIM_WINDOWS":103,"Ligne_115_VAC_PLUG":104,"Ligne_HEATERS_CMD":105,"LignePanneau":106,"LigneDemarreur":107,"LigneAvionique":108,"LigneBatterie":109,"LigneBatterieDirecte":110,"LigneBattBus":111,"LigneGeneratrice":112,"LigneGeneratriceSecours":113,"LigneGroupeParc":114,"Ligne_TIE":115,"Ligne_BUS_1":116,"Ligne_BUS_2":117,"Ligne_BUS_3":118,"Ligne_BUS_4":119,"Ligne_BUS_5":120}};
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
G.Cadre = function (p, x, y, l, h, titre) { const c = G.div(p, "tbm-c", { left: x + "px", top: y + "px", width: l + "px", height: h + "px" }); if (titre) { const t = G.div(c, "ti"); t.textContent = titre; } return c; };
G.Mot = class {
constructor(p, x, y, t, o) { o = o || {}; const s = { left: x + "px", top: y + "px", fontSize: t + "px", color: o.c || "#fff" }; if (o.l) { s.width = o.l + "px"; s.textAlign = o.a || "left"; } this.n = G.div(p, "tbm-t", s); this.c = s.color; this.s = null; if (o.s !== undefined) { this.mettre(o.s); } }
mettre(s) { if (s !== this.s) { this.s = s; this.n.textContent = s; } return this; }
couleur(c) { if (c !== this.c) { this.c = c; this.n.style.color = c; } return this; }
};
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
G.PageGtc = class {
constructor(hote, sv) { G.styleGtc(); this.sv = sv; this.h = G.div(hote, "tbm-g"); this.B = []; this.dessin(this.h, sv); }
grille(p, L, col, y0) {
L.forEach((b, i) => { if (!b) { return; } const c = i % col, r = Math.floor(i / col), l = 200, x0 = (990 - (col * 218 - 18)) / 2; b.x = Math.round(x0 + c * 218); b.y = Math.round((y0 || 55) + r * 177.7); b.l = l; b.h = 165; const o = new G.Bouton(p, b); if (b.off) { o.activer(false); } this.B.push(o); });
}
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
G.PagePlanInfo = class extends G.PageGtc {
get titre() { return "Flight Plan Information"; }
dessin(p, sv) {
const L = [["None", "rien", "Off"], ["FlightPlanText", "texte", "Active\nFlight Plan"], ["VertSituationDisplay", "profil", "Vertical\nSituation"], ["FlightPlanProgress", "progres", "Flight Plan\nProgress"]];
this.grille(p, L.map(q => ({ t: q[2], i: q[1], cle: q[0], f: () => sv.encart(q[0]) })), 4, 200);
new G.Mot(p, 0, 400, 27, { l: 990, a: "center", c: "#b8c8ca", s: "Inset shown under the navigation map of the selected pane" });
}
maj() { const e = this.sv.encart(); this.B.forEach(b => b.choisi(b.o.cle === e)); }
};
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
G.PageEtat = class extends G.PageGtc {
get titre() { return "Display Status"; }
dessin(p) {
const c = G.Cadre(p, 30, 60, 930, 392), d = G.Cadre(p, 30, 466, 930, 286, "Messages"), X = [24, 180, 342, 612, 748, 846];
["Display", "Status", "TBM 960 pages", "G3000", "Rate", "Faults"].forEach((t, i) => new G.Mot(c, X[i], 16, 24, { s: t, c: "#b8c8ca" }));
this.R = [["PFD 1", "pfd1"], ["MFD", "mfd"], ["PFD 2", "pfd2"], ["Left GTC", "gtc1"], ["Right GTC", "gtc2"], ["Standby", "sec"]].map((q, i) => { const y = 62 + 54 * i; new G.Mot(c, X[0], y, 28, { s: q[0] }); return { n: q[0], k: q[1], M: X.slice(1).map((x, j) => new G.Mot(c, x, j === 1 ? y + 3 : y, j === 1 ? 24 : 28, {})) }; });
this.F = [0, 1, 2, 3, 4, 5, 6].map(i => new G.Mot(d, 20, 50 + 32 * i, 21, {})); this.n = 0;
}
reprise() { this.n = 0; }
maj() {
if (this.n-- > 0) { return; } this.n = 9; const e = this.sv.etat(), V = G.C.vert, J = G.C.jaune, L = [], met = (t, c) => { for (let i = 0; i < t.length; i += 76) { L.push([(i ? "    " : "") + t.slice(i, i + 76), c]); } };
if (e.coupes.length) { met("No power: " + e.coupes.join(", "), "#fff"); }
this.R.forEach(r => {
const q = e.E[r.k], perdu = q && e.t - q.t > 10, s = !q ? "NO DATA" : perdu ? "LOST" : q.version !== e.version ? "VERSION" : q.nb ? "FAULT" : "OK";
[s, q ? q.version : "", q ? q.base : "", q && !perdu && q.ips !== null ? q.ips + "/s" : "", q ? String(q.nb) : ""].forEach((t, i) => r.M[i].mettre(t).couleur(i === 0 ? (s === "OK" ? V : J) : i === 4 && q && q.nb ? J : "#fff"));
if (q) { q.err.forEach(t => met(r.n + ": " + t, J)); }
});
if (!L.length) { met("None", V); } if (L.length > 7) { L.length = 6; met("\u2026", "#fff"); } this.F.forEach((f, i) => { const q = L[i]; f.mettre(q ? q[0] : ""); if (q) { f.couleur(q[1]); } });
}
};
G.habillage = function () {
if (document.getElementById("tbm960-habillage")) { return; }
const s = document.createElement("style"); s.id = "tbm960-habillage";
s.textContent = "html:root{--touch-button-background:linear-gradient(#3b7c8c 0%,#17414c 6%,#061317 13%,#000 20%,#000 100%);--touch-button-border:2px solid #cfe5e3}"
+ "html:root .gtc-main{--gtc-black-background-gradient:linear-gradient(#16303a 0px,#050c0f 28px,#000 48px);--gtc-black-background-border:2px solid #6f8f92}"
+ ".gtc-horizontal .button-bar{--touch-button-border:2px solid #2f5358;background:linear-gradient(#6d999c,#3f7076)}"
+ ".gtc-horizontal .label-bar{background:#5fd3cd}";
document.head.appendChild(s);
};
G.erreur = function (ou, e) { const c = ou + " : " + (e && e.message || e); if (!G.defauts[c] && Object.keys(G.defauts).length < 60) { G.defauts[c] = 1; console.error("TBM960, " + c + "\n" + (e && e.stack || "")); } };
G.sur = function (ou, f, secours) { return function () { try { return f.apply(this, arguments); } catch (e) { G.erreur(ou, e); return secours; } }; };
G.ecouteDefile = function (bus, L, bouge) { const s = bus.getSubscriber(); L.forEach(n => { s.on("cas_scroll_up_" + n).handle(G.sur("alarmes, monter", () => bouge(-1))); s.on("cas_scroll_down_" + n).handle(G.sur("alarmes, descendre", () => bouge(1))); }); };
G.protege = function (C, noms) { noms.forEach(n => { C.prototype[n] = G.sur(n, C.prototype[n], n.slice(0, 6) === "render" ? null : undefined); }); return C; };
G.boucle = function (bus, ou, f) {
let t0 = null;
bus.getSubscriber().on("realTime").handle(t => { const dt = t0 === null ? 0.05 : G.borner((t - t0) / 1000, 0, 0.5); t0 = t; try { f(dt); } catch (e) { G.erreur(ou, e); } });
};
G.statut = function (bus, common, nom) {
const p = bus.getPublisher(), base = String(common.G3000Version && common.G3000Version.VERSION || "?"); let t = 0, n = 0;
window.addEventListener("error", e => { if (e && e.message) { G.erreur("page", e.message + ", " + String(e.filename || "").split("/").pop() + " " + e.lineno); } });
G.boucle(bus, "etat", dt => { n++; t += dt; if (t < 3) { return; } const L = Object.keys(G.defauts); p.pub("tbm960_etat", { ecran: nom, version: G.VERSION || "?", base: base, ips: Math.round(n / t), nb: L.length, err: L.slice(0, 6).map(s => s.slice(0, 210)) }, true, false); t = 0; n = 0; });
};
G.Cadence = class { constructor(p) { this.p = p; this.t = p; } maj(dt) { this.t += dt; if (this.t < this.p) { return false; } this.t = 0; return true; } };
G.hote = function (sdk, style, monte) {
const F = sdk.FSComponent, r = F.createRef();
class Hote extends sdk.DisplayComponent {
render() { return F.buildComponent("div", { ref: r, class: "tbm960-hote", style: style }); }
onAfterRender() { try { monte(r.instance); } catch (e) { G.erreur("montage", e); } }
}
return F.buildComponent(Hote, {});
};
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
G.VUES = [["tbm960-moteur", "Fuel and Powerplant", "SynMoteur"], ["tbm960-electricite", "Electrical", "SynElec"], ["tbm960-avion", "Airplane", "SynAvion"], ["tbm960-air", "Air and Ice Protection", "SynAir"]];
G.inscritVues = function (sdk, common, fabrique, etat) {
const F = sdk.FSComponent;
class Vue extends common.DisplayPaneView {
constructor(p) { super(p); this.r = F.createRef(); this.page = null; this.l = 0; }
onAfterRender() { this._title.set(this.props.titre); }
taille(l) { try { if (!this.page) { this.page = new G[this.props.dessin](this.r.instance, l); } this.page.ecran(l); this.l = l; } catch (e) { G.erreur("page " + this.props.titre, e); } }
onResume(t, l) { this.taille(l); this.t = null; etat.vues.add(this); }
onResize(t, l) { this.taille(l); }
onPause() { etat.vues.delete(this); }
onUpdate(t) { const dt = this.t === null ? 0.05 : G.borner((t - this.t) / 1000, 0, 0.5); this.t = t; if (this.page) { try { this.page.maj(etat.m, dt); } catch (e) { G.erreur("page " + this.props.titre, e); } } }
render() { return F.buildComponent("div", { ref: this.r, class: "tbm960-page", style: "position:absolute;left:0px;top:0px;width:100%;height:100%;background:#000;overflow:hidden" }); }
}
G.VUES.forEach(v => fabrique.registerView(v[0], index => F.buildComponent(Vue, { index: index, titre: v[1], dessin: v[2] })));
};
G.ECRANS = [["pfd1", "LUM_PFD1", "Pfd_Backlight_1"], ["mfd", "LUM_MFD", "Mfd_Backlight_1"], ["pfd2", "LUM_PFD2", "Pfd_Backlight_2"], ["gtc1", "LUM_GTC1", "Gtc_Backlight_1"], ["gtc2", "LUM_GTC2", "Gtc_Backlight_2"]];
G.Luminosite = class {
constructor() { this.e = {}; this.a = null; }
maj(dt) {
const c = G.borner(G.lire("AMBIENT LIGHT SENSOR", "number") / 4000, 0, 1), v = 0.02 + 0.98 * c;
this.a = this.a === null ? v : this.a + (v - this.a) * G.borner(dt / 1.5, 0, 1);
const mets = (n, x) => { x = Math.round(x * 1000) / 1000; if (this.e[n] !== x) { this.e[n] = x; G.ecrire("L:1:WTG3000_" + n, "number", x); } };
mets("Auto_Backlight", this.a); G.ECRANS.forEach(q => { const r = G.L(q[1]); mets(q[2], r > 0 ? G.borner(r, 5, 100) / 100 : this.a); });
}
};
class Tbm960Gtc extends gtc.AbstractG3000GtcPlugin {
onInstalled() { G.style(G.ADRESSE); G.styleGtc(); G.habillage(); this.liste = false; this.lec = null; this.vues = new Set(); this.temps = 0; this.E = {}; }
onChecklistInit(def) { this.liste = !!def; }
service(s, pane) {
const moi = this, bus = this.binder.bus, V = common.DisplayPanesUserSettings.getDisplayPaneManager(bus, pane), choisi = V.getSetting("displayPaneDesignatedView"), montre = V.getSetting("displayPaneView"), meteo = V.getSetting("displayPaneDesignatedWeatherView"), M = common.MapUserSettings.getDisplayPaneManager(bus, pane).getSetting("mapInsetMode"), va = c => { s.changePageTo(c); };
const sv = {
get liste() { return moi.liste; }, va: va, lit: G.L, ecrit: G.ecrireL, voletEst: L => L.indexOf(choisi.value) >= 0,
volet: (vue, page) => { const m = vue === "weather-map", L = m ? ["weather-map", "weather-radar"] : [vue]; if (sv.voletEst(L)) { if (page) { va(page); } return; } const c = m ? meteo.value || vue : vue; choisi.value = c; montre.value = c; },
encart: c => { if (c !== undefined) { M.value = c; } return M.value; },
lumiere: (k, a) => { const q = G.ECRANS.find(x => x[0] === k), n = q[1], r = G.L(n), v = G.lire("L:1:WTG3000_" + q[2], "number") * 100; if (a === "auto") { G.ecrireL(n, r > 0 ? 0 : G.borner(Math.round(v / 10) * 10, 5, 100)); } else if (a) { G.ecrireL(n, G.borner(Math.round((r > 0 ? r : v) / 10) * 10 + a, 5, 100)); } return { v: r > 0 ? r : v, auto: !(r > 0) }; },
etat: () => moi.etatEcrans()
};
return sv;
}
etatEcrans() {
const v = G.L("SEC_VIE"); if (v !== this.secV) { if (this.secV !== undefined) { const n = G.L("SEC_VERSION"), k = parseInt(String(G.VERSION).slice(-4), 16); this.E.sec = { t: this.temps, version: n === k ? G.VERSION : "#" + n.toString(16), base: "\u2013", ips: null, nb: G.L("SEC_DEFAUTS"), err: [] }; } this.secV = v; }
return { t: this.temps, version: G.VERSION, E: this.E, coupes: ["PFD_1", "MFD", "PFD_2", "TOUCH_CTRL_1", "TOUCH_CTRL_2", "STBY_INSTR", "ADC_1", "ADC_2", "AHRS_1", "AHRS_2", "GPS_1", "GPS_2", "GPS_NAV_1", "GPS_NAV_2", "COM_1", "COM_2", "XPDR_1", "XPDR_2", "AUDIO", "AOA", "RADIO_ALTI", "WXR", "TAS", "AP_CTRL", "AP_SERVOS", "ENGINE_AIRFRAME_1", "ENGINE_AIRFRAME_2", "FUEL_GAGE_1", "FUEL_GAGE_2"].filter(n => G.lire("CIRCUIT ON:" + G.num("circuit", "Circuit_" + n), "bool") < 0.5).map(n => n.replace(/_/g, " ")) };
}
registerGtcViews(s) {
G.sur("etat", () => { const b = this.binder.bus; b.getSubscriber().on("tbm960_etat").handle(d => { this.E[d.ecran] = Object.assign({}, d, { t: this.temps }); }); G.statut(b, common, "gtc" + (s.instrumentIndex || 1)); })();
const F = sdk.FSComponent, moi = this, P = gtc.GtcViewLifecyclePolicy, dest = new G.Destination(sdk, this.binder.fms, this.binder.facLoader);
class Vue extends gtc.GtcView {
constructor(p) { super(p); this.r = F.createRef(); this.page = null; }
onAfterRender() { G.sur("page tactile", () => { this.page = new this.props.dessin(this.r.instance, moi.service(s, this.props.displayPaneIndex)); this._title.set(this.page.titre); })(); }
onResume() { moi.vues.add(this); if (this.page) { this.page.reprise(); } }
onPause() { moi.vues.delete(this); }
render() { return F.buildComponent("div", { ref: this.r, class: "tbm960-hote", style: "position:absolute;left:0px;top:0px;width:990px;height:768px" }); }
destroy() { moi.vues.delete(this); super.destroy(); }
}
const K = common.GtcViewKeys, pages = [[K.MfdHome, G.PageAccueil, P.Static], [K.AircraftSystems, G.PageSystemes, P.Persistent], ["Tbm960PlanInfo", G.PagePlanInfo, P.Transient], ["Tbm960Pressu", G.PagePressu, P.Transient], ["Tbm960Brassage", G.PageBrassage, P.Transient], ["Tbm960Entretien", G.PageEntretien, P.Transient], ["Tbm960Eclairage", G.PageEclairage, P.Transient], ["Tbm960Etat", G.PageEtat, P.Transient]];
pages.forEach(q => s.registerView(q[2], q[0], "MFD", (service, mode, pane) => F.buildComponent(Vue, { gtcService: service, controlMode: mode, displayPaneIndex: pane, dessin: q[1] })));
const c = new G.Cadence(0.1), lent = new G.Cadence(1);
G.boucle(this.binder.bus, "controleur tactile", dt => { this.temps += dt; if (!this.vues.size || !c.maj(dt)) { return; } if (!this.lec) { this.lec = new G.Lecture("GTC"); } if (lent.maj(0.1)) { this.lec.fms = dest.maj(); } const m = this.lec.maj(0.1); this.vues.forEach(v => { if (v.page) { v.page.maj(m); } }); });
}
}
sdk.registerPlugin(G.protege(Tbm960Gtc, ["onInstalled", "onChecklistInit", "registerGtcViews"]));
})(msfssdk, garminsdk, wtg3000common, wtg3000gtc);
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               