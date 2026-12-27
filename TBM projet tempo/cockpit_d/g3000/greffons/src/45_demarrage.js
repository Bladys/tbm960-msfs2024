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
/* date de fin de la base de navigation, donnee par le jeu : « 05DEC02JAN/26 » ou « DEC05JAN02/26 », dernier jour valable ; perimee le lendemain */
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

/* ---------- « NO TRK/HDG » sur les cartes tant qu'aucune centrale ne donne le cap et que l'avion ne bouge pas ---------- */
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
