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
