/* Vol d'essai joue par le faux simulateur : courbes par points, temps en secondes. Terrain a 490 ft, piste 27. */
"use strict";

/* interpolation cubique monotone : pas de depassement entre deux points */
function courbe(points) {
	const n = points.length, x = points.map(p => p[0]), y = points.map(p => p[1]), d = [], m = new Array(n).fill(0);
	for (let i = 0; i < n - 1; i++) { d.push((y[i + 1] - y[i]) / (x[i + 1] - x[i])); }
	for (let i = 1; i < n - 1; i++) {
		if (d[i - 1] * d[i] > 0) { const a = x[i] - x[i - 1], b = x[i + 1] - x[i]; m[i] = 3 * (a + b) / ((2 * b + a) / d[i - 1] + (b + 2 * a) / d[i]); }
	}
	return t => {
		if (t <= x[0]) { return y[0]; }
		if (t >= x[n - 1]) { return y[n - 1]; }
		let i = 0;
		while (t > x[i + 1]) { i++; }
		const h = x[i + 1] - x[i], s = (t - x[i]) / h, s2 = s * s, s3 = s2 * s;
		return (2 * s3 - 3 * s2 + 1) * y[i] + (s3 - 2 * s2 + s) * h * m[i] + (-2 * s3 + 3 * s2) * y[i + 1] + (s3 - s2) * h * m[i + 1];
	};
}
/* interrupteur : [instant, valeur], ... */
function palier(points) { return t => { let v = points[0][1]; for (const p of points) { if (t >= p[0]) { v = p[1]; } } return v; }; }
/* mouvement a vitesse constante */
function rampe(points) {
	return t => {
		if (t <= points[0][0]) { return points[0][1]; }
		for (let i = 1; i < points.length; i++) { const a = points[i - 1], b = points[i]; if (t <= b[0]) { return a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]); } }
		return points[points.length - 1][1];
	};
}

const TERRAIN = 490;
const COURBES = {
	altitude: courbe([[0, 490], [160, 490], [163, 510], [175, 900], [190, 1400], [230, 2800], [300, 5300], [330, 6000], [420, 6000], [430, 5900], [500, 3100], [530, 2300], [560, 1720], [600, 1010], [630, 545], [636, 495], [638, 490], [900, 490]]),
	ias: courbe([[0, 0], [84, 0], [88, 8], [110, 14], [126, 10], [132, 0], [140, 0], [146, 30], [152, 60], [158, 84], [163, 96], [175, 124], [200, 150], [300, 165], [330, 172], [380, 230], [418, 238], [440, 205], [480, 172], [510, 158], [530, 128], [545, 116], [565, 96], [590, 84], [628, 83], [636, 77], [648, 42], [660, 12], [700, 12], [712, 0], [900, 0]]),
	cap: courbe([[0, 182], [92, 182], [104, 245], [112, 262], [124, 268], [132, 270], [195, 270], [240, 340], [250, 352], [420, 352], [470, 430], [520, 452], [560, 540], [590, 628], [600, 630], [900, 630]]),
	cabre: courbe([[0, 0], [155, 0], [158, 2], [162, 9.5], [180, 9], [200, 8], [320, 6.5], [335, 2.2], [420, 1.2], [435, -3.5], [500, -1.5], [530, 1.5], [560, 1], [600, 2], [630, 3], [636, 4.5], [642, 0.5], [646, 0], [900, 0]]),
	couple: courbe([[0, 0], [40, 0], [66, 7], [84, 7], [86, 14], [92, 9], [126, 9], [136, 9], [141, 45], [146, 97], [160, 100], [330, 100], [345, 88], [418, 86], [428, 28], [500, 25], [530, 30], [560, 34], [600, 33], [626, 28], [634, 6], [642, 10], [650, 7], [790, 7], [794, 0], [900, 0]]),
	itt: courbe([[0, 24], [40, 25], [43, 420], [50, 775], [58, 700], [68, 590], [84, 580], [140, 580], [146, 770], [330, 795], [345, 745], [418, 740], [430, 600], [630, 610], [640, 570], [790, 575], [794, 420], [830, 180], [900, 110]]),
	ng: courbe([[0, 0], [30, 0], [33, 7], [36, 12.5], [40, 14.8], [62, 46.5], [67, 58.5], [84, 58.5], [86, 66], [92, 60], [126, 60], [140, 66], [146, 99.5], [330, 100.8], [345, 97], [418, 96.5], [430, 80], [560, 83], [630, 78], [640, 62], [660, 59], [790, 58.6], [800, 20], [812, 0], [900, 0]]),
	np: courbe([[0, 0], [40, 0], [48, 250], [62, 900], [70, 1060], [84, 1080], [92, 1070], [136, 1080], [141, 1600], [144, 1920], [330, 1925], [418, 1925], [430, 1900], [600, 1900], [628, 1840], [636, 1500], [650, 1100], [790, 1060], [806, 200], [815, 0], [900, 0]]),
	debit: courbe([[0, 0], [40, 0], [42, 12], [50, 24], [67, 21], [84, 21], [140, 24], [146, 84], [160, 88.5], [330, 74], [345, 66], [418, 65], [430, 34], [560, 38], [630, 30], [640, 22], [790, 21], [793, 0], [900, 0]]),
	huileP: courbe([[0, 0], [32, 0], [45, 60], [62, 112], [67, 118], [146, 123], [418, 122], [630, 119], [790, 118], [806, 20], [815, 0], [900, 0]]),
	huileT: courbe([[0, 12], [40, 12], [84, 28], [146, 46], [230, 78], [330, 82], [630, 80], [790, 77], [900, 70]]),
	manette: courbe([[0, 0], [84, 0], [86, 9], [92, 2], [136, 2], [141, 60], [146, 100], [330, 100], [340, 84], [420, 82], [428, 22], [530, 28], [600, 31], [626, 24], [634, 0], [900, 0]]),
	voletsAngle: rampe([[114, 0], [118, 10], [178, 10], [182, 0], [520, 0], [524, 10], [553, 10], [561, 34], [676, 34], [688, 0]]),
	trainAv: rampe([[165, 1], [170.5, 0], [500, 0], [505.5, 1]]),
	trainG: rampe([[165, 1], [175, 0], [500, 0], [509, 1]]),
	trainD: rampe([[165, 1], [174.5, 0], [500, 0], [509.6, 1]]),
	porteCabine: rampe([[0, 1], [7, 1], [15, 0], [818, 0], [828, 1]]),
	freinG: courbe([[0, 0], [87, 0], [88.5, 45], [90, 45], [91, 0], [126, 0], [131, 60], [139, 60], [140, 0], [163, 0], [164, 30], [165, 0], [644, 0], [648, 35], [658, 20], [664, 0], [708, 0], [712, 50], [716, 0], [900, 0]]),
	bille: courbe([[0, 0], [92, 0], [98, 0.35], [106, 0.1], [140, 0], [148, -0.25], [158, 0.18], [170, 0.3], [185, 0.05], [420, 0], [430, -0.15], [445, 0], [900, 0]]),
	trimTangage: courbe([[0, 0], [108, 0], [112, 22], [165, 22], [190, 10], [300, 4], [380, -6], [430, 2], [530, 16], [570, 28], [676, 28], [690, 22], [900, 22]]),
	trimLacet: courbe([[0, 0], [109, 0], [113, 20], [165, 20], [200, 10], [430, 0], [900, 0]]),
	roueAv: courbe([[0, 0], [92, 0], [97, 0.5], [106, 0.3], [112, 0], [900, 0]])
};
const PALIERS = {
	battOk: palier([[0, 0], [4, 1], [836, 0]]),
	freinParc: palier([[0, 1], [80, 0], [716, 1]]),
	robinet: palier([[0, 0], [17, 1], [812, 0]]),
	geneInter: palier([[0, 0], [20, 1], [822, 0]]),
	pompe: palier([[0, 0], [24, 1], [72, 0]]),
	demarreur: palier([[0, 0], [30, 1], [62, 0]]),
	allumage: palier([[0, 0], [38, 1], [62, 0]]),
	combustion: palier([[0, 0], [40, 1], [791, 0]]),
	phareRoulage: palier([[0, 0], [75, 1], [816, 0]]),
	separateur: palier([[0, 0], [77, 1], [178, 0], [440, 1], [816, 0]]),
	feuxNav: palier([[0, 0], [22, 1], [830, 0]]),
	eclats: palier([[0, 0], [121, 1], [668, 0]]),
	phares: palier([[0, 0], [122, 1], [330, 0], [450, 1], [672, 0]]),
	pitot: palier([[0, 0], [123, 1], [670, 0]]),
	voletsIndex: palier([[0, 0], [114, 1], [178, 0], [520, 1], [553, 2], [676, 0]]),
	trainLevier: palier([[0, 1], [165, 0], [500, 1]])
};

/* carburant brule depuis le depart, seconde par seconde */
const BRULE = [0];
for (let s = 1; s <= 900; s++) { BRULE.push(BRULE[s - 1] + COURBES.debit(s) / 3600); }

function etatDuVol(t, calage) {
	const e = {};
	for (const k in COURBES) { e[k] = COURBES[k](t); }
	for (const k in PALIERS) { e[k] = PALIERS[k](t); }
	const p = (f, h) => (f(t + h) - f(t - h)) / (2 * h);
	e.vs = p(COURBES.altitude, 0.5) * 60;
	e.hauteur = Math.max(0, e.altitude - TERRAIN);
	e.auSol = e.hauteur < 0.5 ? 1 : 0;
	e.tangage = e.cabre;
	const taux = p(COURBES.cap, 1);
	e.cap = ((e.cap % 360) + 360) % 360;
	e.tas = e.ias * (1 + e.altitude * 0.0000165);
	e.roulis = e.auSol ? 0 : Math.atan(e.tas * 0.5144 * taux * D2R / 9.81) / D2R;
	e.g = e.auSol ? 1 : 1 / Math.cos(e.roulis * D2R) + p(COURBES.altitude, 1.5) * 0 + (COURBES.altitude(t + 1) - 2 * COURBES.altitude(t) + COURBES.altitude(t - 1)) * 0.3048 / 9.81;
	e.declinaison = 2; e.vent = 12; e.ventDe = 242; e.qnh = 1018; e.air = 12 - e.altitude * 0.00198;
	const a = (e.cap + e.declinaison) * D2R, w = e.ventDe * D2R, v = e.auSol ? Math.max(0, e.ias) : e.tas;
	if (e.auSol) { e.vsol = Math.max(0, e.ias - (e.ias > 40 ? 10 : 0)); e.route = e.cap; }
	else { const x = v * Math.sin(a) - e.vent * Math.sin(w), y = v * Math.cos(a) - e.vent * Math.cos(w); e.vsol = Math.hypot(x, y); e.route = (Math.atan2(x, y) / D2R - e.declinaison + 720) % 360; }
	const b = BRULE[Math.min(900, Math.floor(t))];
	e.gauche = 92 - b * 0.55; e.droite = 88 - b * 0.45;
	e.masse = 5230 + (e.gauche + e.droite) * 6.7;
	e.freinD = e.freinG; e.trimRoulis = 0;
	e.geneOk = e.geneInter && e.ng > 50 ? 1 : 0;
	e.geneV = e.geneOk ? 28.2 : e.geneInter ? e.ng * 0.5 : 0;
	e.geneA = e.geneOk ? 62 + 90 * Math.exp(-(t - 67) / 40) : 0;
	/* circuit moderne : tension et courant a 0 quand la batterie n'alimente pas (documentation des variables electriques) */
	e.battV = e.battOk && !e.geneOk ? (e.demarreur ? 21.4 : 24.8) : 0;
	e.battA = e.battOk && !e.geneOk ? (e.demarreur ? 380 : 14) : 0;
	e.busV = e.geneOk ? 28.1 : e.battV;
	e.parcOk = 0; e.prise = 0; e.portePilote = 0; e.coffre = 0; e.issue = 0; e.selecteur = 1; e.decrochage = 0;
	e.calageMb = calage.mb; e.calageStd = calage.std ? 1 : 0;
	return e;
}

/* instants nommes, pour les captures */
const MOMENTS = {
	eteint: 2, parking: 12, demarrage: 50, ralenti: 74, roulage: 100, alignement: 134, decollage: 156, rentree: 170, montee: 215, palier: 390,
	descente: 465, train: 506, approche: 540, finale: 612, arrondi: 634, freinage: 650, arrivee: 720, arret: 800
};

/* alarmes provoquees : ce qui change par rapport au vol */
const CAS = {
	decrochage: { t: 540, e: { ias: 58, decrochage: 1, tangage: 15, vs: -900, couple: 8, manette: 0, voletsIndex: 1, voletsAngle: 10 } },
	survitesse: { t: 390, e: { ias: 272, tangage: -9, vs: -4200, couple: 98 } },
	couple: { t: 215, e: { couple: 119.4, itt: 842 } },
	itt: { t: 215, e: { itt: 912, couple: 99 } },
	train: { t: 600, e: { trainAv: 0, trainG: 0, trainD: 0, trainLevier: 0 } },
	frein: { t: 144, e: { freinParc: 1, ias: 12, vsol: 2 } },
	config: { t: 146, e: { voletsIndex: 0, voletsAngle: 0, trimTangage: -30 } },
	portes: { t: 25, e: { porteCabine: 1, coffre: 0.6, prise: 1 } },
	carburant: { t: 390, e: { gauche: 6.4, droite: 31.2 } },
	courant: { t: 390, e: { geneOk: 0, geneV: 0, geneA: 0, battV: 23.4, battA: 78, busV: 23.4 } },
	huile: { t: 390, e: { huileP: 34, huileT: 113 } },
	helice: { t: 390, e: { np: 2115, ng: 104.6 } },
	virage: { t: 215, e: { roulis: 64, g: 2.3, tangage: -14, vs: -2500 } },
	pique: { t: 390, e: { tangage: -52, roulis: -38, vs: -6000, ias: 262, g: 0.4 } },
	arretmoteur: { t: 390, e: { combustion: 0, ng: 12, couple: 0, itt: 260, np: 0, debit: 0, huileP: 22, geneOk: 0, geneV: 0, geneA: 0, battV: 24.1, battA: 46, busV: 24.1, ias: 121, tangage: -2, vs: -900 } },
	haut: { t: 390, e: { altitude: 28040, hauteur: 27000, ias: 214, tas: 322, air: -41, calageMb: 1013.25, calageStd: 1, qnh: 1013.25, vsol: 334 } }
};
