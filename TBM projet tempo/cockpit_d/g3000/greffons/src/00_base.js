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
