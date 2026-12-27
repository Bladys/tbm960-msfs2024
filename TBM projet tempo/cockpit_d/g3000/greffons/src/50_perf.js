/* 50_perf.js : distances de decollage et d'atterrissage, d'apres les tables du manuel (49_tables_perf.js).
   Le manuel ne donne que : piste dure, seche et horizontale ; masses de 5 512 a 7 615 lb au decollage, de 5 071 a 7 110 lb a l'atterrissage ;
   altitude-pression de 0 a 8 000 ft ; ISA - 35 a ISA + 37. Entre les cases : interpolation droite. Hors des tables : bord de la table, et depassement signale. */
G.perf = (function () {
	const P = G.PERF, KT = 10, TERRE = { hard: 1, wet: 1.15, hardGrass: 1.07, shortGrass: 1.10, highGrass: 1.25, slippery: 1.30 };        /* p478 et p566 */
	const isa = alt => 15 - 1.98 * alt / 1000;
	/* place de v dans la liste croissante T : [indice, fraction], serre aux bords */
	const place = (T, v) => { v = G.borner(v, T[0], T[T.length - 1]); let i = 0; while (i < T.length - 2 && v > T[i + 1]) { i++; } return [i, (v - T[i]) / (T[i + 1] - T[i])]; };
	const carre = (M, a, t) => { const x = a[0], y = t[0], f = a[1], g = t[1]; return (M[x][y] * (1 - g) + M[x][y + 1] * g) * (1 - f) + (M[x + 1][y] * (1 - g) + M[x + 1][y + 1] * g) * f; };
	/* lit la grandeur c ("g" roulage, "d" passage a 50 ft, "q" couple) dans un jeu de tables rangees par masse */
	const lit = (J, c, masse, alt, ecart) => { const a = place(P.alt, alt), t = place(P.temps, ecart), w = place(J.map(x => x.w), masse); return carre(J[w[0]][c], a, t) * (1 - w[1]) + carre(J[w[0] + 1][c], a, t) * w[1]; };
	/* vent : - 10 % par 10 kt de face, + 30 % par 10 kt dans le dos (p478, p566) */
	const vent = face => face >= 0 ? Math.max(0.5, 1 - 0.1 * face / KT) : 1 + 0.3 * -face / KT;
	const VR = [[5136, 75], [5512, 77], [5844, 80], [6140, 82], [6289, 83], [6588, 85], [7394, 90]], VREF = [[6250, 80], [7110, 85]];       /* p479 ; p567 a p569 */
	/* plus grande masse dont la distance tient dans la piste */
	const masseMax = (calc, longueur, bas, haut) => { if (!(longueur > 0)) { return -1; } if (calc(haut) <= longueur) { return haut; } if (calc(bas) > longueur) { return -1; } let a = bas, b = haut; for (let i = 0; i < 24; i++) { const c = (a + b) / 2; if (calc(c) <= longueur) { a = c; } else { b = c; } } return Math.floor(a / 5) * 5; };
	return {
		isa: isa, vr: m => Math.round(G.table(VR, m)), vref: m => Math.round(G.table(VREF, m)), v50: m => Math.round(G.table(P.dec.map(x => [x.w, x.v[1]]), m)), surfaces: TERRE,
		/* o = { masse lb, alt ft, temp C, face kt, surface, sep, longueur ft, facteur } */
		decollage(o) {
			const e = o.temp - isa(o.alt), J = o.sep ? P.decSep : P.dec, k = vent(o.face || 0) * (TERRE[o.surface] || 1) * (o.facteur || 1), d = m => lit(J, "d", m, o.alt, e) * k;
			return { ecart: e, roulage: Math.round(lit(J, "g", o.masse, o.alt, e) * k), distance: Math.round(d(o.masse)), couple: Math.round(lit(J, "q", o.masse, o.alt, e)), vr: this.vr(o.masse), v50: this.v50(o.masse), masseMax: masseMax(d, o.longueur, P.dec[0].w, 7615) };
		},
		atterrissage(o) {
			const e = o.temp - isa(o.alt), k = vent(o.face || 0) * (TERRE[o.surface] || 1) * (o.facteur || 1), d = m => lit(P.att, "d", m, o.alt, e) * k;
			return { ecart: e, roulage: Math.round(lit(P.att, "g", o.masse, o.alt, e) * k), distance: Math.round(d(o.masse)), vref: this.vref(o.masse), masseMax: masseMax(d, o.longueur, P.att[0].w, 7110) };
		}
	};
})();
/* module de calcul attendu par le G3000 : getToldModule() du greffon de l'ecran central. Les pages « Takeoff Data » et « Landing Data » sont celles de la base */
G.moduleTold = function (sdk) {
	const U = sdk.UnitType, D = { L: 1, W: 2, Pb: 4, Ph: 8, Tb: 16, Th: 32, F: 64, Q: 128, X: 256 }, RAD = Math.PI / 180, val = (u, k) => { const v = u.asUnit(k); return isFinite(v) ? v : NaN; };
	const commun = (p, out) => {
		const o = { masse: val(p.weight, U.POUND), alt: val(p.pressureAltitude, U.FOOT), temp: val(p.temperature, U.CELSIUS), longueur: val(p.runwayLength, U.FOOT), surface: p.runwaySurface === "Wet" ? "wet" : "hard", sep: !!p.antiIceOn, facteur: p.factor || 1 }, a = (p.windDirection - p.runwayHeading) * RAD, w = val(p.windSpeed, U.KNOT) || 0;
		o.face = isFinite(a) ? w * Math.cos(a) : 0;
		out.runwayLengthAvailable = o.longueur; out.weight = o.masse; out.pressure = val(p.pressure, U.HPA); out.pressureAltitude = o.alt; out.temperature = o.temp; out.headwind = o.face; out.crosswind = isFinite(a) ? -w * Math.sin(a) : 0; out.flaps = p.flaps;
		out.minPressureAltitude = -1000; out.maxPressureAltitude = 8000; out.minTemperature = -40; out.maxTemperature = Math.round(G.perf.isa(o.alt) + 37); out.maxHeadwind = undefined; out.maxTailwind = 10; out.maxCrosswind = undefined; out.limitsExceeded = 0;
		return o;
	};
	const limites = (o, out, dist, mmax) => {
		let f = 0; if (dist > o.longueur) { f |= D.L; } if (o.masse > mmax) { f |= D.W; } if (o.alt < out.minPressureAltitude) { f |= D.Pb; } if (o.alt > out.maxPressureAltitude) { f |= D.Ph; } if (o.temp < out.minTemperature) { f |= D.Tb; } if (o.temp > out.maxTemperature) { f |= D.Th; }
		if (-o.face > out.maxTailwind) { f |= D.Q; } out.limitsExceeded = f;
	};
	const pose = (out, V) => { for (let i = 0; i < out.vSpeeds.length; i++) { const v = V[out.vSpeeds[i].name]; out.vSpeeds[i].value = v === undefined ? -1 : v; } };
	const base = {
		getVersionString: () => "TBM 960 PIM E0R04",
		calculateTakeoffPerformance: (p, out) => { const o = commun(p, out), r = G.perf.decollage(o); out.runwayLengthRequired = isFinite(r.distance) ? r.distance : -1; out.maxRunwayWeight = r.masseMax; out.maxWeight = r.masseMax > 0 ? Math.min(7615, r.masseMax) : 7615; limites(o, out, r.distance, 7615); pose(out, { r: r.vr, x: 100, y: 124 }); return out; },
		calculateLandingPerformance: (p, out) => { const o = commun(p, out), r = G.perf.atterrissage(o); out.runwayLengthRequiredRef = isFinite(r.distance) ? r.distance : -1; out.runwayLengthRequiredRef10 = undefined; out.maxRunwayWeight = r.masseMax; out.maxWeight = r.masseMax > 0 ? Math.min(7110, r.masseMax) : 7110; limites(o, out, r.distance, 7110); pose(out, { app: r.vref }); return out; }
	};
	return { getDatabase: () => base, canUpdateTakeoffResult: () => true, canUpdateLandingResult: () => true };
};
