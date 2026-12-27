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
