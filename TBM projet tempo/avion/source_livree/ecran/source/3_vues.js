
	/* ============================== 7. Elements dessines ============================== */

	/* jauge ronde : arc ouvert vers le bas, valeur au centre */
	class JaugeArc {
		constructor(parent, x, y, l, h, o) {
			const b = boite(parent, "jauge", x, y, l, h), cx = l / 2, cy = o.cy, r = o.r;
			this.ouverture = 114;
			this.echelles = o.autre ? [o.jauge, o.autre] : [o.jauge];
			this.fonds = this.echelles.map((j, i) => {
				const f = boite(b, "", 0, 0, l, h), s = dessin(f, l, h);
				for (let k = 0; k < j.zones.length; k++) {
					const z = j.zones[k];
					arc(s, cx, cy, r, this.angle(j, z[0]), this.angle(j, z[1]), "s-" + z[2], o.epaisseur);
				}
				const reperes = o.reperes && o.reperes[i] ? o.reperes[i] : [];
				for (let k = 0; k < reperes.length; k++) {
					const a = this.angle(j, reperes[k]), p = polaire(cx, cy, r - o.epaisseur / 2, a), q = polaire(cx, cy, r + o.epaisseur / 2 + 4, a), t = polaire(cx, cy, r + o.epaisseur / 2 + 19, a);
					trait(s, p[0], p[1], q[0], q[1], "s-blanc", 2);
					etiquette(f, "t18 leg c", t[0] - 30, t[1] - 11, 60, 22, String(reperes[k]));
				}
				f.style.visibility = i === 0 ? "inherit" : "hidden";
				return f;
			});
			this.choix = 0;
			const pivot = boite(b, "", cx, cy, 0, 0), s = dessin(pivot, 24, 40), t = r - o.epaisseur / 2 - 2;
			s.style.left = "-12px";
			s.style.top = -t + "px";
			forme(s, "path", "index", { d: "M12 0L22 " + o.index + "L2 " + o.index + "Z" });
			this.index = new Mobile(pivot);
			const libre = Math.round(t - o.index) - 2;
			this.valeur = new Texte(b, o.police + " gras c", cx - libre, cy - 26, 2 * libre, 50);
			etiquette(b, "t18 leg c", cx - r, cy + o.bas, 2 * r, 24, o.titre);
			this.decimales = o.decimales || 0;
		}
		angle(j, v) { return -this.ouverture + 2 * this.ouverture * (borner(v, j.min, j.max) - j.min) / (j.max - j.min); }
		maj(v, couleur, choix) {
			if (choix !== undefined && choix !== this.choix) {
				this.fonds[this.choix].style.visibility = "hidden";
				this.fonds[choix].style.visibility = "inherit";
				this.choix = choix;
			}
			this.index.tourner(this.angle(this.echelles[this.choix], v));
			this.valeur.mettre(fixe(v, this.decimales), couleur);
		}
	}

	/* jauge en ligne : nom, valeur, bande de couleur et curseur */
	class JaugeBarre {
		constructor(parent, x, y, l, h, o) {
			const b = boite(parent, "jauge trait", x, y, l, h), g = 12, lb = l - 2 * g, yb = Math.round(h * 0.76), j = o.jauge;
			etiquette(b, "t20 leg g", g, 6, l * 0.56, 30, o.titre);
			this.valeur = new Texte(b, "t30 gras d", l - g - 88, 3, 88, 36);
			for (let k = 0; k < j.zones.length; k++) {
				const z = j.zones[k], x0 = lb * (z[0] - j.min) / (j.max - j.min), x1 = lb * (z[1] - j.min) / (j.max - j.min);
				boite(b, "f-" + z[2], g + x0, yb, Math.max(x1 - x0, 1), 8);
			}
			this.index = new Mobile(boite(b, "curseur", g - 9, yb - 12, 18, 12));
			this.j = j;
			this.lb = lb;
			this.decimales = o.decimales || 0;
		}
		maj(v, couleur) {
			const j = this.j;
			this.index.placer(this.lb * (borner(v, j.min, j.max) - j.min) / (j.max - j.min), 0);
			this.valeur.mettre(this.decimales ? fixe(v, this.decimales) : milliers(v), couleur);
		}
	}

	/* ------------------------------ horizon ------------------------------ */
	class Horizon {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "horizon", x, y, l, h), ppd = REGLAGES.pixelsTangage;
			const cx = l / 2, cy = Math.round(h / 2 + 4);
			this.butee = cy - 58;
			/* le plan ciel et sol couvre toujours l'ecran, meme incline et en butee */
			const r = Math.ceil(Math.sqrt(cx * cx + (cy + 4) * (cy + 4))) + 12, demi = r + this.butee;
			const monde = boite(b, "", cx - r, cy - demi, 2 * r, 2 * demi);
			boite(monde, "ciel", 0, 0, 2 * r, demi);
			boite(monde, "sol", 0, demi, 2 * r, demi);
			boite(monde, "ligne", 0, demi - 1.5, 2 * r, 3);
			this.monde = new Mobile(monde);

			/* echelle de tangage, dans une fenetre fixe */
			const fy = 104, fh = h - 104 - 92, fl = Math.min(l - 40, 300);
			const fenetre = boite(b, "fenetre", cx - fl / 2, fy, fl, fh);
			const he = 2 * 92 * ppd, le = 300;
			const echelle = boite(fenetre, "", fl / 2 - le / 2, cy - fy - he / 2, le, he), s = dessin(echelle, le, he);
			for (let a = -90; a <= 90; a += 2.5) {
				if (a === 0 || (Math.abs(a) > 30 && a % 10 !== 0)) { continue; }
				const yl = he / 2 - a * ppd, d = a % 10 === 0 ? 52 : a % 5 === 0 ? 32 : 16;
				trait(s, le / 2 - d, yl, le / 2 + d, yl, "s-noir", 5);
				trait(s, le / 2 - d, yl, le / 2 + d, yl, "s-blanc", 3);
				if (a % 10 === 0) {
					/* petits retours vers l'horizon : on voit de quel cote il est */
					const v = a > 0 ? 9 : -9;
					trait(s, le / 2 - d, yl, le / 2 - d, yl + v, "s-blanc", 3);
					trait(s, le / 2 + d, yl, le / 2 + d, yl + v, "s-blanc", 3);
					etiquette(echelle, "t22 gras d ombre", le / 2 - d - 48, yl - 14, 40, 28, String(Math.abs(a)));
					etiquette(echelle, "t22 gras g ombre", le / 2 + d + 8, yl - 14, 40, 28, String(Math.abs(a)));
				}
			}
			/* fleches rouges vers l'horizon aux grandes assiettes */
			for (let a = 35; a <= 75; a += 20) {
				for (let c = -1; c <= 1; c += 2) {
					const yf = he / 2 - c * a * ppd, sens = c * 42;
					forme(s, "path", "fleche", { d: "M" + (le / 2 - 46) + " " + (yf - sens) + "L" + le / 2 + " " + yf + "L" + (le / 2 + 46) + " " + (yf - sens) });
				}
			}
			this.echelle = new Mobile(echelle);

			/* echelle d'inclinaison fixe et index mobile */
			const R = Math.min(cx - 14, cy - 68), fixeDessin = dessin(b, l, h);
			const marques = [10, 20, 30, 45, 60];
			for (let i = 0; i < marques.length; i++) {
				for (let c = -1; c <= 1; c += 2) {
					const a = c * marques[i], q = marques[i] % 30 === 0 ? 20 : 12, p0 = polaire(cx, cy, R, a), p1 = polaire(cx, cy, R + q, a);
					trait(fixeDessin, p0[0], p0[1], p1[0], p1[1], "s-noir", 6);
					trait(fixeDessin, p0[0], p0[1], p1[0], p1[1], "s-blanc", 3);
				}
			}
			forme(fixeDessin, "path", "repere", { d: "M" + cx + " " + (cy - R) + "l-11 -18h22Z" });
			const pivot = boite(b, "", cx, cy, 0, 0), si = dessin(pivot, 30, 24);
			si.style.left = "-15px";
			si.style.top = -R + 2 + "px";
			this.triangle = forme(si, "path", "sonde", { d: "M15 1L27 21H3Z" });
			this.etatTriangle = new Etat(this.triangle);
			this.pointeur = new Mobile(pivot);

			/* maquette de l'avion : fixe */
			const aile = "M" + (cx - 172) + " " + cy + "h72v18M" + (cx + 172) + " " + cy + "h-72v18";
			forme(fixeDessin, "path", "maquette-fond", { d: aile });
			forme(fixeDessin, "path", "maquette", { d: aile });
			forme(fixeDessin, "circle", "maquette-centre", { cx: cx, cy: cy, r: 5 });

			/* bille dans son tube */
			const yb = h - 34, lt = 196;
			boite(b, "tube", cx - lt / 2, yb, lt, 28);
			this.demiBille = lt / 2 - 14;
			this.bille = new Mobile(boite(b, "bille", cx - 11, yb + 3, 22, 22));
			boite(b, "f-noir", cx - 17, yb, 3, 28);
			boite(b, "f-noir", cx + 14, yb, 3, 28);
			this.diviseur = 1;

			/* hauteur au-dessus du sol */
			const hs = boite(b, "cartouche", cx - 88, h - 82, 176, 42);
			etiquette(hs, "t18 leg g", 10, 0, 50, 40, "SOL");
			this.hauteur = new Texte(hs, "t32 gras d", 46, 0, 92, 40);
			etiquette(hs, "t18 leg g", 144, 0, 30, 42, "ft");
			this.cadreHauteur = new Mobile(hs, false);

			/* facteur de charge, discret */
			this.g = new Texte(b, "t22 g ombre", 10, h - 34, 72, 28);

			const lb = Math.min(l - 12, 440);
			this.bandeau = new Texte(b, "t32 gras c bandeau", cx - lb / 2, 5, lb, 46);
			this.cadreBandeau = new Mobile(this.bandeau.e, false);
			this.cadreBandeau.montrer(false);
		}
		rapide(V) {
			const p = V.tangage * REGLAGES.pixelsTangage;
			this.monde.tourner(-V.roulis, borner(p, -this.butee, this.butee));
			this.echelle.tourner(-V.roulis, p);
			this.pointeur.tourner(-V.roulis);
		}
		lent(V, volets) {
			/* la documentation annonce -127 a 127, le code publie par Microsoft lit -1 a 1 : on accepte les deux */
			if (this.diviseur === 1 && Math.abs(V.bille) > 1.5) { this.diviseur = 127; }
			this.bille.placer(borner(V.bille / this.diviseur, -1, 1) * this.demiBille, 0);
			const i = Math.abs(V.roulis);
			this.etatTriangle.mettre(i > 60 ? "rouge" : i > 45 ? "ambre" : "blanc");
			const haut = V.hauteur;
			this.cadreHauteur.montrer(haut < REGLAGES.hauteurMax);
			if (haut < REGLAGES.hauteurMax) {
				const pas = haut < 200 ? 1 : haut < 1000 ? 10 : 50;
				this.hauteur.mettre(milliers(Math.max(0, Math.round(haut / pas) * pas)));
			}
			/* limites : -1.5 a 3.8 g volets rentres (3.5 au-dessus de 6 579 lb), 0 a 2 g volets sortis [O] */
			const maxi = volets ? 2 : V.masse > 6579 ? 3.5 : 3.8, mini = volets ? 0 : -1.5, g = V.g;
			this.g.mettre(fixe(g, 1) + " g", g > maxi || g < mini ? "rouge" : g > maxi - 0.4 || g < mini + 0.4 ? "ambre" : "blanc");
		}
		alarme(a) {
			this.cadreBandeau.montrer(!!a);
			if (a) { this.bandeau.mettre(a); }
		}
	}

	/* ------------------------------ vitesse ------------------------------ */
	class RubanVitesse {
		constructor(parent, x, y, l, h) {
			const k = this.k = REGLAGES.pixelsNoeud, vm = this.vm = 330, N = VITESSES;
			const b = boite(parent, "ruban", x, y, l, h), haut = vm * k + 40;
			const bande = boite(b, "", 0, 0, l, haut), s = dessin(bande, l, haut);
			this.yc = Math.round(h / 2);
			const yDe = v => (vm - v) * k;
			for (let v = 0; v <= vm; v += 5) {
				const long = v % 10 === 0;
				trait(s, long ? 56 : 64, yDe(v), 74, yDe(v), "s-blanc", 2);
				if (v % 20 === 0) { etiquette(bande, "t24 d", 0, yDe(v) - 15, 52, 30, String(v)); }
			}
			/* arcs du manuel : rouge, blanc epais, blanc et vert, vert, hachures */
			const segment = (v0, v1, classe, dx, la) => boite(bande, "f-" + classe, 75 + dx, yDe(v1), la, (v1 - v0) * k);
			segment(0, N.rougeBas, "rouge", 0, 13);
			segment(N.rougeBas, N.blancEpais, "blanc", 0, 13);
			segment(N.blancEpais, N.vfeLdg, "blanc", 0, 5);
			segment(N.blancEpais, N.vfeLdg, "vert", 6, 7);
			segment(N.vfeLdg, N.vmo, "vert", 0, 13);
			segment(N.vmo, vm, "blanc", 0, 13);
			for (let yy = 0; yy < yDe(N.vmo) - 6; yy += 16) {
				forme(s, "path", "hachure", { d: "M75 " + (yy + 8) + "l13 -8v8l-13 8Z" });
			}
			s.style.zIndex = 1;
			trait(s, 70, yDe(N.vfeTo), 94, yDe(N.vfeTo), "s-blanc", 4);
			this.bande = new Mobile(bande);

			/* reperes : rotation, montee, approche */
			this.reperes = {};
			const poser = (cle, lettre) => {
				const e = boite(bande, "drapeau", 90, 0, l - 90, 24);
				boite(e, "pointe", 0, 4, 8, 16);
				etiquette(e, "t18 gras c", 2, 0, l - 96, 24, lettre);
				this.reperes[cle] = { e: e, v: -1, vu: true };
			};
			poser("r", "R");
			poser("y", "Y");
			poser("a", "A");

			this.tendance = new Mobile(boite(b, "f-cyan pose", 89, 0, 6, 1));
			this.tendance.montrer(false);

			const c = boite(b, "lecture", 0, this.yc - 29, 72, 58);
			boite(b, "bec-droit", 72, this.yc - 9, 10, 18);
			this.lecture = new Texte(c, "t36 gras c", 0, 0, 70, 54);
			etiquette(b, "t18 leg c entete", 0, 0, l, 26, "kt");

			this.precedente = null;
			this.acceleration = 0;
		}
		placerRepere(cle, v, montrer) {
			const r = this.reperes[cle];
			if (v !== r.v) { r.v = v; r.e.style.top = (this.vm - v) * this.k - 12 + "px"; }
			if (montrer !== r.vu) { r.vu = montrer; r.e.style.visibility = montrer ? "inherit" : "hidden"; }
		}
		rapide(V, dt) {
			const v = borner(V.ias, 0, this.vm);
			this.bande.placer(0, this.yc - (this.vm - v) * this.k);
			/* tendance : vitesse atteinte dans six secondes si l'acceleration dure */
			if (this.precedente !== null && dt > 0) {
				const brute = (V.ias - this.precedente) / dt;
				this.acceleration += (borner(brute, -15, 15) - this.acceleration) * (1 - Math.exp(-dt / 1.2));
			}
			this.precedente = V.ias;
			const h = borner(this.acceleration * 6 * this.k, -this.yc + 30, this.yc - 6), a = Math.abs(h);
			const vu = a > 4 && V.ias > 30;
			this.tendance.montrer(vu);
			if (vu) { this.tendance.etirer(h > 0 ? this.yc - h : this.yc, a); }
		}
		lent(V, S, g) {
			/* sous 20 noeuds, l'anemometre n'est pas fiable */
			const marge = S.vs * Math.sqrt(borner(g, 0.3, 4));
			let c = "blanc";
			if (V.ias > VITESSES.vmo || (!S.sol && V.ias < marge)) { c = "rouge"; } else if (!S.sol && V.ias < marge * 1.1) { c = "ambre"; }
			this.lecture.mettre(V.ias < 20 ? "- -" : String(Math.round(V.ias)), c);
		}
	}

	/* ------------------------------ altitude ------------------------------ */
	class RubanAltitude {
		constructor(parent, x, y, l, h) {
			const k = this.k = REGLAGES.pixelsCentaine / 100;
			const b = boite(parent, "ruban", x, y, l, h);
			this.yc = Math.round(h / 2);
			/* sol : le bord superieur atteint le milieu quand les roues touchent */
			this.sol = new Mobile(boite(b, "relief", 0, 0, l, h));
			const bande = boite(b, "", 0, 0, l, 1);
			this.bande = new Mobile(bande);
			this.n = Math.ceil(h / REGLAGES.pixelsCentaine) + 3;
			this.lignes = [];
			for (let i = 0; i < this.n; i++) {
				const e = boite(bande, "", 0, 0, l, 30);
				boite(e, "f-blanc", 0, 14, 12, 2);
				this.lignes.push({ e: e, t: new Texte(e, "t24 d", 14, 0, l - 22, 30), a: null });
			}
			this.reference = 0;
			this.centaine = null;
			const c = boite(b, "lecture", 14, this.yc - 29, l - 14, 58);
			boite(b, "bec-gauche", 4, this.yc - 9, 10, 18);
			this.lecture = new Texte(c, "t30 gras d", 0, 0, l - 24, 54);
			etiquette(b, "t18 leg c entete", 0, 0, l, 26, "ALT ft");
		}
		rapide(V) {
			const a = V.altitude, centaine = Math.floor(a / 100);
			let refaire = false;
			if (Math.abs(a - this.reference) > 1000) { this.reference = Math.round(a / 1000) * 1000; refaire = true; }
			if (refaire || centaine !== this.centaine) {
				this.centaine = centaine;
				const bas = centaine - (this.n >> 1) + 1;
				for (let i = 0; i < this.n; i++) {
					const valeur = (bas + i) * 100, ligne = this.lignes[reste(bas + i, this.n)];
					if (refaire || ligne.a !== valeur) {
						ligne.a = valeur;
						ligne.e.style.top = Math.round(-(valeur - this.reference) * this.k * 10) / 10 - 15 + "px";
						ligne.t.mettre(milliers(valeur));
					}
				}
			}
			this.bande.placer(0, this.yc + (a - this.reference) * this.k);
			this.sol.placer(0, borner(this.yc + V.hauteur * this.k, 0, 2000));
			this.lecture.mettre(milliers(Math.round(a / 10) * 10));
		}
	}

	/* ------------------------------ variometre ------------------------------ */
	class Variometre {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "ruban", x, y, l, h), s = dessin(b, l, h);
			this.yc = Math.round(h / 2);
			this.demi = this.yc - 44;
			const marques = [500, 1000, 2000, 4000];
			for (let i = 0; i < marques.length; i++) {
				for (let c = -1; c <= 1; c += 2) {
					const yy = this.yc - c * this.hauteur(marques[i]), long = marques[i] !== 500;
					trait(s, 4, yy, long ? 20 : 14, yy, "s-blanc", 2);
					if (long) { etiquette(b, "t20 leg g", 26, yy - 13, 30, 26, String(marques[i] / 1000)); }
				}
			}
			trait(s, 4, this.yc, 24, this.yc, "s-blanc", 3);
			this.barre = new Mobile(boite(b, "f-cyan pose", 5, 0, 8, 1));
			const e = boite(b, "bulle", 0, -15, l, 30);
			this.bulle = new Mobile(e);
			this.texte = new Texte(e, "t20 gras c", 0, 0, l - 2, 28);
			etiquette(b, "t18 leg c entete", 0, 0, l, 26, "ft/min");
		}
		hauteur(v) { return this.demi * interpoler([[0, 0], [500, 0.27], [1000, 0.48], [2000, 0.73], [4000, 1]], v); }
		maj(V) {
			const v = V.vs, y = (v < 0 ? -1 : 1) * this.hauteur(Math.abs(v)), a = Math.abs(y);
			this.barre.etirer(y > 0 ? this.yc - y : this.yc, a);
			this.bulle.placer(0, this.yc - y);
			this.texte.mettre(String(Math.round(v / 50) * 50 || 0));
		}
	}

	/* ------------------------------ rose de cap ------------------------------ */
	class Rose {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h), cx = Math.round(l / 2), R = Math.min(Math.floor((h - 56) / 2), Math.floor(l / 2) - 8), cy = h - R - 6;
			const disque = boite(b, "", cx - R, cy - R, 2 * R, 2 * R), s = dessin(disque, 2 * R, 2 * R);
			forme(s, "circle", "cadran", { cx: R, cy: R, r: R - 1 });
			const lettres = { 0: "N", 90: "E", 180: "S", 270: "W" };
			for (let a = 0; a < 360; a += 5) {
				const q = a % 10 === 0 ? 14 : 8, p0 = polaire(R, R, R - 3, a), p1 = polaire(R, R, R - 3 - q, a);
				trait(s, p0[0], p0[1], p1[0], p1[1], "s-blanc", a % 30 === 0 ? 3 : 2);
				if (a % 30 === 0) {
					const t = polaire(R, R, R - 33, a), e = etiquette(disque, (a % 90 === 0 ? "t24 gras c" : "t22 c"), t[0] - 22, t[1] - 15, 44, 30, lettres[a] || String(a / 10));
					e.style.transform = "rotate(" + a + "deg)";
				}
			}
			this.disque = new Mobile(disque);
			/* route : losange sur le bord */
			const pivot = boite(b, "", cx, cy, 0, 0), sr = dessin(pivot, 24, 24);
			sr.style.left = "-12px";
			sr.style.top = -R - 4 + "px";
			forme(sr, "path", "losange", { d: "M12 1L21 12L12 23L3 12Z" });
			this.route = new Mobile(pivot);
			const f = dessin(b, l, h);
			forme(f, "path", "repere", { d: "M" + cx + " " + (cy - R + 2) + "l-10 -14h20Z" });
			/* silhouette vue de dessus */
			forme(f, "path", "silhouette", { d: "M" + cx + " " + (cy - 34) + "c4 6 5 12 5 22l34 6v7l-34 1l-2 20l12 5v5l-15 -1l-15 1v-5l12 -5l-2 -20l-34 -1v-7l34 -6c0 -10 1 -16 5 -22Z" });
			const c = boite(b, "lecture", cx - 58, 4, 116, 40);
			etiquette(c, "t18 leg g", 8, 0, 40, 36, "CAP");
			this.lecture = new Texte(c, "t30 gras d", 40, 0, 66, 36);
		}
		rapide(V) { this.disque.tourner(-V.cap); }
		lent(V) {
			this.lecture.mettre(capTexte(V.cap));
			const vu = V.vsol > 8;
			this.route.montrer(vu);
			if (vu) { this.route.tourner(ecart(V.route - V.cap)); }
		}
	}

	/* ------------------------------ vitesses et vent ------------------------------ */
	class BlocNavigation {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h);
			const ligne = (yy, nom, unite) => {
				etiquette(b, "t18 leg g", 12, yy, 100, 36, nom);
				const t = new Texte(b, "t30 gras d", l - 128, yy, 84, 36);
				etiquette(b, "t18 leg g", l - 38, yy + 2, 30, 36, unite);
				return t;
			};
			this.sol = ligne(6, "VIT. SOL", "kt");
			this.vraie = ligne(42, "VRAIE", "kt");
			this.route = ligne(78, "ROUTE", "°");
			boite(b, "filet", 10, 120, l - 20, 1);
			etiquette(b, "t18 leg g", 12, 126, 60, 30, "VENT");
			this.vent = new Texte(b, "t24 gras g", 12, 154, 130, 32);
			const rond = boite(b, "", l - 68, 128, 56, 56), s = dessin(rond, 56, 56);
			forme(s, "path", "vent", { d: "M28 4V46M28 54L17 38H39Z" });
			this.fleche = new Mobile(rond);
			boite(b, "filet", 10, 192, l - 20, 1);
			etiquette(b, "t18 leg g", 12, 196, l - 24, 26, "REPÈRES (kt)");
			const cl = (l - 16) / 3, cases = [["VR", "r"], ["VY", "y"], ["APPR.", "a"]];
			this.reperes = {};
			for (let i = 0; i < 3; i++) {
				etiquette(b, "t18 cyan c", 8 + i * cl, 226, cl, 26, cases[i][0]);
				this.reperes[cases[i][1]] = new Texte(b, "t28 gras c", 8 + i * cl, 252, cl, 36);
			}
			this.reperes.y.mettre(String(VITESSES.vy));
		}
		maj(V, S) {
			this.sol.mettre(String(Math.round(V.vsol)));
			this.vraie.mettre(V.tas < 20 ? "- -" : String(Math.round(V.tas)));
			this.route.mettre(V.vsol > 8 ? capTexte(V.route) : "- - -");
			const d = reste(V.ventDe - V.declinaison, 360), f = V.vent;
			this.fleche.montrer(f >= 1);
			if (f >= 1) {
				/* dessinee vers le bas : vent de face ; elle montre ou va le vent, vu de l'avion */
				this.fleche.tourner(ecart(d - V.cap));
				this.vent.mettre(capTexte(Math.round(d / 5) * 5) + "° / " + Math.round(f));
			} else { this.vent.mettre("CALME"); }
			this.reperes.r.mettre(String(S.vr));
			this.reperes.a.mettre(String(S.approche));
		}
	}

	/* ------------------------------ calage altimetrique ------------------------------ */
	class BlocCalage {
		constructor(parent, x, y, l, h) {
			const b = boite(parent, "bloc", x, y, l, h);
			etiquette(b, "t18 leg g", 12, 6, l - 24, 26, "CALAGE ALTIMÈTRE");
			this.mb = new Texte(b, "t36 gras cyan d", 12, 32, 116, 46);
			this.unite = new Texte(b, "t20 leg g", 136, 36, 90, 42);
			this.hg = new Texte(b, "t28 cyan d", 12, 76, 116, 36);
			etiquette(b, "t20 leg g", 136, 77, 60, 36, "inHg");
			const lb = Math.floor((l - 36) / 3);
			this.boutons = [];
			this.bouton(b, 12, 118, lb, "-", () => this.regler("KOHLSMAN_DEC"));
			this.bouton(b, 18 + lb, 118, lb, "STD", () => this.standard());
			this.bouton(b, 24 + 2 * lb, 118, lb, "+", () => this.regler("KOHLSMAN_INC"));
			boite(b, "filet", 10, 184, l - 20, 1);
			etiquette(b, "t18 leg g", 12, 192, 110, 36, "MASSE");
			this.masse = new Texte(b, "t26 gras d", 70, 192, l - 116, 36);
			etiquette(b, "t18 leg g", l - 38, 194, 30, 36, "lb");
			this.kg = new Texte(b, "t26 gras d", 70, 226, l - 116, 36);
			etiquette(b, "t18 leg g", l - 38, 228, 30, 36, "kg");
			etiquette(b, "t18 leg g", 12, 262, 120, 36, "AIR EXT.");
			this.air = new Texte(b, "t26 gras d", 100, 262, l - 146, 36);
			etiquette(b, "t18 leg g", l - 38, 264, 30, 36, "°C");
			this.std = false;
			this.drapeau = false;
		}
		bouton(b, x, y, l, texte, action) {
			const e = etiquette(b, "t24 gras c bouton", x, y, l, 56, texte);
			e.style.lineHeight = "52px";
			e.addEventListener("click", action);
			this.boutons.push(e);
		}
		/* un cran de calage ; un altimetre tenu sur le standard en sort d'abord, sinon rien ne bougerait */
		regler(evenement) {
			this.lacher();
			envoyer(evenement);
		}
		/* STD, puis retour a la pression du moment */
		standard() {
			if (this.std) {
				this.lacher();
				envoyer("BAROMETRIC");
			} else {
				envoyer("BAROMETRIC_STD_PRESSURE");
			}
		}
		lacher() {
			if (this.drapeau) { ecrire("KOHLSMAN SETTING STD:1", "bool", 0); }
		}
		/* standard : drapeau du simulateur, ou calage a 1013,25 hPa (la documentation ne dit pas si l'evenement leve le drapeau) */
		maj(V) {
			this.drapeau = V.calageStd > 0.5;
			this.std = this.drapeau || Math.abs(V.calageMb - 1013.25) < 0.06;
			this.mb.mettre(this.std ? "STD" : String(Math.round(V.calageMb)));
			this.unite.mettre(this.std ? "1013 hPa" : "hPa");
			this.hg.mettre(this.std ? "29.92" : fixe(V.calageHg, 2));
			this.masse.mettre(milliers(Math.round(V.masse / 10) * 10));
			this.kg.mettre(milliers(Math.round(V.masse * 0.45359237 / 10) * 10));
			this.air.mettre(String(Math.round(V.air) || 0));
		}
	}
