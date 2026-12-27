	/* ============================== 9 quinquies. Saisie et dessins communs a plusieurs pages ============================== */

	/* boutons cote a cote, un seul choisi */
	class Choix {
		constructor(parent, x, y, l, h, nom, textes, action, taille) {
			const n = textes.length, k = Math.floor((l - 8 * (n - 1)) / n);
			this.b = textes.map((t, i) => new Bouton(parent, x + i * (k + 8), y, k, h, nom + "-" + (i + 1), t, () => action(i), "", taille || "t26"));
		}
		/* gris(i), facultatif : vrai si ce choix n'a pas encore de donnees */
		mettre(n, gris) { this.b.forEach((b, i) => b.etat.mettre(i === n ? "choisi" : gris && gris(i) ? "gris" : "")); }
	}

	/* une valeur a regler : moins, le nom et la valeur (un appui ouvre le clavier), plus. Sans pas : la case seule */
	class Saisie {
		constructor(parent, x, y, l, h, nom, titre, pas, ouvrir) {
			const m = pas ? 72 : 0, k = l - 2 * m;
			if (pas) { new Bouton(parent, x, y, 64, h, nom + "-moins", "-", () => pas(-1)); new Bouton(parent, x + l - 64, y, 64, h, nom + "-plus", "+", () => pas(1)); }
			const e = boite(parent, "btn champ", x + m, y, k, h);
			e.setAttribute("nom", nom);
			this.etat = new Etat(e);
			this.titre = new Texte(e, "t24 leg c", 0, Math.round(h / 2) - 32, k - 4, 28, titre);
			this.v = new Texte(e, "t28 gras c", 0, Math.round(h / 2) - 7, k - 4, 32);
			toucher(e, ouvrir);
		}
	}

	/* clavier dessine, par-dessus la page : une tablette n'en a pas d'autre. Une seule saisie a la fois ; rien ne change avant OK.
	 * ouvrir({ titre, unite, texte (valeur du moment), aide, code (lettres et chiffres), signe, point, longueur, autre: [texte, action], valider(texte) }) ; valider rend "" ou la raison du refus */
	class Clavier {
		constructor(racine) {
			this.voile = boite(racine, "voile clavier", 196, 72, 1268, 912);
			this.vu = new Vu(this.voile, false);
			this.formes = {};
			this.ouvert = false;
		}
		dessiner(code) {
			const l = code ? 1188 : 640, h = code ? 660 : 780, c = boite(this.voile, "question", Math.round((1268 - l) / 2), Math.round((912 - h) / 2), l, h), v = new Vu(c, false), xv = code ? 334 : 40, lv = code ? 520 : 560;
			const f = { vu: v, titre: new Texte(c, "t32 gras c", 20, 16, l - 44, 44) }, cadre = boite(c, "afficheur", xv, 70, lv, 84);
			f.valeur = new Texte(cadre, "t48 gras c", 60, 8, lv - 124, 64);
			f.unite = new Texte(cadre, "t28 leg d", lv - 104, 22, 80, 40);
			f.aide = new Texte(c, "t24 c", 20, 162, l - 44, 34);
			const touche = (x, y, lt, ht, nom, texte, action, classe) => new Bouton(c, x, y, lt, ht, "clavier-" + nom, texte, action, classe, "t32"), chiffre = t => () => this.taper(t);
			if (code) {
				["1234567890", "QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"].forEach((r, j) => r.split("").forEach((t, i) => touche(29 + i * 113, 206 + j * 88, 105, 80, t, t, chiffre(t))));
				touche(29 + 9 * 113, 206 + 2 * 88, 105, 80, "retour", "Del", () => this.retour());
				touche(29 + 7 * 113, 206 + 3 * 88, 331, 80, "tout", "Clear", () => this.vider());
				touche(29, 566, 557, 72, "annuler", "Cancel", () => this.fermer());
				touche(602, 566, 557, 72, "ok", "OK", () => this.valider(), "danger");
			} else {
				["123", "456", "789"].forEach((r, j) => r.split("").forEach((t, i) => touche(40 + i * 190, 204 + j * 92, 180, 84, t, t, chiffre(t))));
				touche(230, 204 + 3 * 92, 180, 84, "0", "0", chiffre("0"));
				f.signe = touche(40, 204 + 3 * 92, 180, 84, "signe", "+/-", () => this.inverser());
				f.point = touche(40, 204 + 3 * 92, 180, 84, "point", ".", () => this.taper("."));
				touche(420, 204 + 3 * 92, 180, 84, "retour", "Del", () => this.retour());
				f.autre = new Bouton(c, 40, 204 + 4 * 92, 560, 68, "clavier-autre", "", () => { const a = this.o.autre; this.fermer(CHANGE); a[1](); }, "", "t26");
				touche(40, 688, 275, 72, "annuler", "Cancel", () => this.fermer());
				touche(325, 688, 275, 72, "ok", "OK", () => this.valider(), "danger");
				f.toutVu = new Vu(touche(40, 204 + 3 * 92, 180, 84, "tout", "Clear", () => this.vider()).e, false);
				f.signeVu = new Vu(f.signe.e, false); f.pointVu = new Vu(f.point.e, false); f.autreVu = new Vu(f.autre.e, false);
			}
			return f;
		}
		ouvrir(o) {
			const g = o.code ? "code" : "nombre";
			if (!this.formes[g]) { this.formes[g] = this.dessiner(!!o.code); }
			for (const k in this.formes) { this.formes[k].vu.mettre(k === g); }
			const f = this.f = this.formes[g];
			this.o = o;
			this.texte = o.texte || "";
			this.neuf = true;                      /* la premiere touche remplace la valeur affichee */
			f.titre.mettre(o.titre);
			f.unite.mettre(o.unite || "");
			f.aide.mettre(o.aide || "", "leg");
			if (!o.code) { f.signeVu.mettre(!!o.signe); f.pointVu.mettre(!!o.point && !o.signe); f.toutVu.mettre(!o.signe && !o.point); f.autreVu.mettre(!!o.autre); if (o.autre) { f.autre.mettre(o.autre[0]); } }
			this.ouvert = true;
			ecranChange();
			this.montrer();
			this.vu.mettre(true);
		}
		fermer(duree) { if (this.ouvert) { ecranChange(duree || CHANGE_LONG); } this.ouvert = false; this.vu.mettre(false); for (const k in this.formes) { this.formes[k].vu.mettre(false); } }
		montrer() { this.f.valeur.mettre(this.texte || "-", this.neuf || !this.texte ? "gris" : "blanc"); }
		taper(t) {
			if (this.neuf) { this.texte = ""; this.neuf = false; this.f.aide.mettre(this.o.aide || "", "leg"); }
			if (t === "." && (!this.texte || this.texte.indexOf(".") >= 0)) { return; }
			if (this.texte.replace(/[-.]/g, "").length < (this.o.longueur || 6)) { this.texte = (!this.o.code && this.texte === "0" && t !== "." ? "" : this.texte) + t; }
			this.montrer();
		}
		inverser() { this.neuf = false; this.texte = this.texte.charAt(0) === "-" ? this.texte.slice(1) : this.texte && Number(this.texte) !== 0 ? "-" + this.texte : this.texte; this.montrer(); }
		retour() { this.texte = this.neuf ? "" : this.texte.slice(0, -1); if (this.texte === "-") { this.texte = ""; } this.neuf = false; this.montrer(); }
		vider() { this.texte = ""; this.neuf = false; this.montrer(); }
		valider() {
			const r = this.texte ? this.o.valider(this.texte) : "Nothing entered";
			if (r) { this.f.aide.mettre(r, "ambre"); this.neuf = true; this.montrer(); } else { this.fermer(); }
		}
	}

	/* saisie d'un nombre decrit par SAISIES ou CHAMPS ; fini recoit la valeur dans l'unite interne, toujours dans les limites */
	function saisirNombre(T, d, valeur, fini, plus) {
		const k = d.k(), a = Math.ceil(d.min * k - 1e-6), b = Math.round(d.max * k), u = d.unite(), nom = milliers(a) + " to " + milliers(b) + (u && u !== "\u00b0" ? " " : "") + u;
		T.clavier.ouvrir(Object.assign({
			titre: d.nom, unite: u, texte: connu(valeur) ? String(Math.round(valeur * k)) : "", aide: nom, signe: d.signe, longueur: String(b).length,
			valider: t => { const x = Number(t); if (!isFinite(x) || x < a || x > b) { return "Outside " + nom; } fini(borner(x / k, d.min, d.max)); return ""; }
		}, plus || {}));
	}

	/* domaine de centrage du manuel, dessine dans une carte ; grand = avec les graduations */
	class Enveloppe {
		constructor(g, GX, GY, GL, GH, l, h, grand) {
			const M0 = 4400, M1 = 7800, C0 = 12, C1 = 38;
			this.px = v => GX + GL * (borner(v, C0, C1) - C0) / (C1 - C0);
			this.py = m => GY + GH * (M1 - borner(m, M0, M1)) / (M1 - M0);
			const px = this.px, py = this.py, d = this.d = dessin(g, 0, 0, l, h);
			for (let v = 14; v <= 36; v += 4) { trait(d, px(v), GY, px(v), GY + GH, "s-grille", 2); if (grand) { etiquette(g, "t24 leg c", px(v) - 40, GY + GH + 6, 80, 30, String(v)); } }
			(kg() ? [2000, 2500, 3000, 3500] : [4500, 5500, 6500, 7500]).forEach(v => { const m = kg() ? v / KILO : v; if (m > M1) { return; } trait(d, GX, py(m), GX + GL, py(m), "s-grille", 2); if (grand) { etiquette(g, "t24 leg d", 0, py(m) - 16, GX - 10, 32, milliers(v)); } });
			const pts = t => t.map(q => px(q[1]).toFixed(1) + " " + py(q[0]).toFixed(1));
			forme(d, "path", "enveloppe", { d: "M" + pts([[M0, 14]].concat(CENTRAGE_AVANT)).concat(pts(CENTRAGE_ARRIERE.slice().reverse().concat([[M0, 35.5]]))).join("L") + "Z" });
			/* les trois masses limites */
			[[MASSES.decollage, "MTOW"], [MASSES.atterrissage, "MLW"], [MASSES.sansCarburant, "MZFW"]].forEach(q => { trait(d, GX, py(q[0]), GX + GL, py(q[0]), "s-limite", 2); if (grand) { etiquette(g, "t24 leg g", GX + 8, py(q[0]) + 2, 90, 30, q[1]); } });
			this.t = new Attribut(forme(d, "path", "trajet", { d: "M0 0" }), "d");
		}
		/* point a poser plus tard avec placer() */
		point(classe, r) { const e = forme(this.d, "circle", classe, { cx: 0, cy: 0, r: r }); return { a: new Attribut(e, "transform"), etat: new Etat(e) }; }
		placer(p, cg, m) { p.a.mettre("translate(" + this.px(cg).toFixed(1) + " " + this.py(m).toFixed(1) + ")"); }
		trajet(l) { this.t.mettre("M" + l.map(q => this.px(q[0]).toFixed(1) + " " + this.py(q[1]).toFixed(1)).join("L")); }
	}
