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
