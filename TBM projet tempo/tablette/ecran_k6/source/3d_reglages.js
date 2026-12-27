	/* ---------- 9. Reglages ---------- */

	/* identifiant masque, sauf les deux derniers chiffres */
	const masquer = t => t.replace(/\d(?=\d\d)/g, "*");
	const CHIFFRES_ID = 9;

	class PageReglages {
		constructor(r, T) {
			this.T = T;
			this.tiers = false;
			this.onglets = new Choix(r, 0, 0, 640, 64, "reglages-onglet", ["General", "3rd Party Programs"], i => this.montrer(i === 1));
			const g = boite(r, "", 0, 76, 1220, 788), t = boite(r, "", 0, 76, 1220, 788);
			this.vues = [new Vu(g), new Vu(t, false)];

			const c = carte(g, 0, 0, 1220, 208, "Brightness");
			this.lum = new Texte(c, "t40 gras c", 500, 10, 220, 52);
			new Bouton(c, 20, 78, 130, 108, "reglages-lum-moins", "-", () => this.regler(this.valeur() - 10));
			new Bouton(c, 1066, 78, 130, 108, "reglages-lum-plus", "+", () => this.regler(this.valeur() + 10));
			this.crans = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((i, k) => { const e = boite(c, "cran", 168 + k * 88, 78, 80, 108); e.setAttribute("nom", "reglages-lum-" + i * 10); toucher(e, () => this.regler(i * 10)); return new Etat(e); });

			const u = carte(g, 0, 220, 1220, 250, "Units");
			this.u = [["Weights and forces", 1, "Pounds (lb)", "Kilograms (kg)"], ["Fuel", 2, "Gallons (gal)", "Liters (L)"], ["Distances", 4, "Feet (ft)", "Meters (m)"]].map((q, i) => {
				const x = 20 + i * 400;
				etiquette(u, "t26 leg c", x, 48, 376, 36, q[0]);
				return { bit: q[1], b: [0, 1].map(k => new Bouton(u, x, 88 + k * 76, 376, 68, "reglages-unite-" + q[1] + "-" + k, q[2 + k], () => T.unites(q[1], k))) };
			});

			const a = carte(g, 0, 482, 602, 158, "Tablet");
			new Bouton(a, 20, 56, 274, 80, "reglages-ranger", "Stow", () => T.ranger());
			new Bouton(a, 306, 56, 274, 80, "reglages-eteindre", "Turn screen off", () => T.allumer(false));
			const s = carte(g, 618, 482, 602, 158, "Link to airplane");
			this.liaison = new Texte(s, "t32 gras c", 20, 52, 560, 44);
			this.detail = new Texte(s, "t24 leg c", 20, 98, 560, 36);
			const b = carte(g, 0, 652, 1220, 136);
			etiquette(b, "t28 gras c", 20, 12, 1178, 40, "Raystudio tablet for TBM 960");
			etiquette(b, "t24 leg c", 20, 54, 1178, 32, "When off, tap the screen to turn it back on. When stowed, it sits in its slot in the instrument panel.");
			etiquette(b, "t24 leg c", 20, 88, 1178, 32, "For simulation use only.");

			/* autres programmes : SimBrief */
			const d = carte(t, 0, 0, 602, 788);
			etiquette(d, "t32 gras g", 20, 12, 540, 48, "SimBrief ID");
			etiquette(d, "t26 leg g libre", 20, 64, 556, 76, "Your Pilot ID: digits only. It is shown on simbrief.com, in Account Settings.");
			const e = boite(d, "afficheur", 20, 152, 558, 92);
			this.id = new Texte(e, "t48 gras c", 10, 10, 534, 70);
			const bt = (x, l, nom, texte, f) => new Bouton(d, x, 256, l, 72, "reglages-id-" + nom, texte, f, "", "t26");
			this.voir = bt(20, 178, "voir", "Show", () => { if (!(T.V.simbrief > 0) && !this.texte) { T.dire("No SimBrief ID to show.", "refus"); return; } this.clair = !this.clair; this.peindre(); });
			this.verifier = bt(210, 178, "verifier", "Check", () => this.controler());
			this.supprimer = bt(400, 178, "supprimer", "Delete", () => { if (!(T.V.simbrief > 0)) { T.dire("No SimBrief ID to delete.", "refus"); return; } T.confirmer("Delete your SimBrief ID?", "Flight plan import will stop working\nuntil you enter it again.", () => { this.oublier(); T.ecrireTab("SIMBRIEF_ID", "simbrief", 0); this.peindre(); }); });
			this.verdict = [0, 1, 2, 3].map(i => new Texte(d, i ? "t26 g" : "t30 gras g", 20, 356 + (i ? 10 : 0) + i * 42, 556, 42));
			etiquette(d, "t24 leg g libre", 20, 640, 556, 130, "Kept in the simulator for your next flights. Sent to simbrief.com only, and only when you press Check or Import from SimBrief.");

			const k = carte(t, 618, 0, 602, 788, "Enter your SimBrief ID"), f = boite(k, "afficheur", 20, 56, 558, 92);
			this.tape = new Texte(f, "t48 gras c", 10, 10, 534, 70);
			this.texte = "";
			this.clair = false;
			const touche = (i, j, nom, texte, action) => new Bouton(k, 20 + i * 190, 164 + j * 108, 178, 98, "reglages-id-" + nom, texte, action, "", "t40");
			["123", "456", "789"].forEach((l, j) => l.split("").forEach((x, i) => touche(i, j, x, x, () => this.taper(x))));
			touche(0, 3, "effacer", "Clear", () => { this.texte = ""; this.peindre(); });
			touche(1, 3, "0", "0", () => this.taper("0"));
			touche(2, 3, "retour", "Del", () => { this.texte = this.texte.slice(0, -1); this.peindre(); });
			this.enregistrer = new Bouton(k, 20, 604, 558, 96, "reglages-id-enregistrer", "Save", () => this.garder(), "danger", "t32");
			this.regle = new Texte(k, "t24 leg c", 20, 716, 556, 40);
		}
		montrer(tiers) { this.tiers = tiers; this.vues[0].mettre(!tiers); this.vues[1].mettre(tiers); this.onglets.mettre(tiers ? 1 : 0); this.peindre(); this.maj(this.T.V, 0); }
		demarrer() { this.texte = ""; this.clair = false; this.montrer(false); }

		/* ---- identifiant SimBrief ---- */
		taper(x) { if (this.texte.length < CHIFFRES_ID && !(x === "0" && !this.texte)) { this.texte += x; } this.peindre(); }
		oublier() { const F = this.T.vol; F.verdict = null; F.erreur = ""; F.version++; this.texte = ""; this.clair = false; }
		garder() {
			const T = this.T;
			if (!SimBrief.adresse(this.texte)) { T.dire("Type your Pilot ID first.", "refus"); return; }
			const x = Number(this.texte);
			this.oublier();
			T.ecrireTab("SIMBRIEF_ID", "simbrief", x);
			T.dire("SimBrief ID saved.", "bon");
			this.peindre();
		}
		/* une demande, et ce qu'elle a donne ; le plan deja importe n'est pas remplace */
		controler() {
			const T = this.T, F = T.vol;
			if (F.occupe) { if (F.annuler) { F.annuler(); } return; }
			if (!(T.V.simbrief > 0)) { T.dire("Save your Pilot ID first.", "refus"); return; }
			F.verdict = [["Asking SimBrief...", "cyan"]];
			F.telecharger(T.V.simbrief, false, r => {
				const p = r.plan, avis = p ? autreAvion(p.type) : "";
				F.verdict = p ? [["SimBrief ID works", "vert"], ["Latest plan: " + couper(p.vol || "no callsign", 14) + ", " + p.depart.icao + " to " + p.arrivee.icao, "blanc"], [avis || p.type, avis ? "ambre" : "blanc"], [agePlan(p.date, Date.now() / 1000)[0].replace(/^./, c => c.toUpperCase()) + ", not imported yet", "leg"]]
					: troncons(r.erreur, 36).map(t => [t, "ambre"]).concat(troncons(/Pilot ID/.test(r.erreur) ? "Check the digits, then save them again." : aideImport(r.erreur), 42).map(t => [t, "blanc"]));
			});
		}
		peindre() {
			const T = this.T, F = T.vol, x = T.V.simbrief, s = x > 0 ? String(Math.round(x)) : "";
			this.id.mettre(s ? (this.clair ? s : masquer(s)) : "not set", s ? "blanc" : "gris");
			this.voir.mettre(this.clair ? "Hide" : "Show", s || this.texte ? "" : "gris");
			this.supprimer.etat.mettre(s ? "" : "gris");
			this.verifier.mettre(F.occupe ? "Cancel" : "Check", F.occupe ? "appel" : s ? "" : "gris");
			this.tape.mettre(this.texte ? (this.clair ? this.texte : masquer(this.texte)) : "-", this.texte ? "blanc" : "gris");
			this.regle.mettre(this.texte.length >= CHIFFRES_ID ? CHIFFRES_ID + " digits at most" : "Digits only");
			this.enregistrer.etat.mettre(this.texte ? "" : "gris");
			this.verdict.forEach((l, i) => { const q = F.verdict && F.verdict[i]; l.mettre(q ? q[0] : "", q ? q[1] : ""); });
		}

		valeur() { const x = this.T.V.lum; return x >= 10 ? 10 * Math.round(Math.min(x, 100) / 10) : REGLAGES.luminosite; }
		regler(x) { x = borner(x, 10, 100); this.T.ecrireTab("TAB_LUM", "lum", x); this.T.eclairer(); this.maj(this.T.V, 0); }
		maj(V, n) {
			if (n % 2) { return; }
			if (this.tiers) { this.peindre(); return; }
			const x = this.valeur(), relie = this.T.relie;
			this.lum.mettre(x + "%", "blanc");
			this.crans.forEach((e, k) => e.mettre(10 * (k + 1) <= x ? "plein" : "vide"));
			this.u.forEach(q => { const k = (U.code & q.bit) > 0 ? 1 : 0; q.b[0].etat.mettre(k ? "" : "choisi"); q.b[1].etat.mettre(k ? "choisi" : ""); });
			this.liaison.mettre(relie ? "SYSTEMS CONNECTED" : "NO DATA", relie ? "vert" : "ambre");
			this.detail.mettre(relie ? "Receiving FADEC, wear and vibration data" : "Airplane systems are not responding");
		}
	}
	PageReglages.cles = ["simbrief"];
