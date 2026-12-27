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
