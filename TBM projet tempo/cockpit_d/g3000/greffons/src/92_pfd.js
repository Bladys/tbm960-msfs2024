/* 92_pfd.js : greffon des deux ecrans pilote. La page du jeu fait les instruments ; il ajoute l'affichage de secours, ses touches et nos pages dans le volet */
class Tbm960Pfd extends pfd.AbstractG3000PfdPlugin {
	onInstalled() { G.style(G.ADRESSE); G.styleDepart(); this.depart = new G.Depart(this.binder.bus, "pfd"); this.sansCap = new G.SansCap(this.binder.bus); G.styleComposite(); this.lec = null; this.etat = { m: { cas: [], casDepuis: 0 }, vues: new Set() }; this.comp = null; this.actif = false; this.touches = null; this.n = 1; this.paVu = false; }
	/* rangee de touches de la photo : Map Range -, +, PFD Map Settings, Traffic Map, PFD Settings, OBS, Active NAV, Sensors, WX Radar Controls, vide, CAS Up, CAS Dn */
	registerSoftkeyMenus(menus, n) {
		G.sur("touches", () => {
			const r = menus.getMenu("root"); if (!r) { return; } const trafic = r.getItem(3); if (trafic) { trafic.label.set("Traffic\nMap"); }
			r.addItem(8, "WX Radar\nControls", G.sur("radar", () => { G.ouvreRadar(common, this.binder.bus, n); }));
			/* ecran partage : la base range cette touche dans PFD Map Settings, sans action ; on lui donne la meme */
			const p = menus.getMenu("pfd-map-settings-split"); if (p) { p.addItem(3, "WX Radar\nControls", G.sur("radar", () => { G.ouvreRadar(common, this.binder.bus, n); })); }
			this.touches = [r.addItem(10, "", () => { this.defile(-1); }, undefined, true), r.addItem(11, "", () => { this.defile(1); }, undefined, true)];
		})();
	}
	defile(s) { const m = this.etat.m; if (this.comp) { m.casDepuis = G.borner(m.casDepuis + s, 0, Math.max(0, m.cas.length - this.comp.b.casMax)); } }
	registerDisplayPaneViews(fabrique) { G.inscritVues(sdk, common, fabrique, this.etat); }
	renderToPfdInstruments(n) {
		G.sur("etat", () => { G.statut(this.binder.bus, common, "pfd" + n); this.commandes = new G.Commandes(this.binder.bus); })();
		G.sur("moteur du radar", () => { this.radar = G.moteurRadar(common, this.binder.bus, n); })();
		this.n = n; const b = this.binder, dcp = common.DisplayPanesUserSettings.getDisplayPaneManager(b.bus, n === 1 ? common.DisplayPaneIndex.LeftPfd : common.DisplayPaneIndex.RightPfd).getSetting("displayPaneVisible"), cinq = new G.Cadence(0.2), sansMfd = new G.Duree(), defile = new G.Defile(); G.ecouteDefile(b.bus, [n], s => { if (this.actif) { this.defile(s); } }); let avant = false, coupe = false;
		/* l'instrument de secours montre son calage dans l'unite choisie sur l'ecran gauche (pouces de mercure tant que rien n'est choisi) [E : le vrai a son propre menu] */
		if (n === 1) { G.sur("unite du calage", () => { common.PfdUserSettings.getAliasedManager(b.bus, 1).getSetting("altimeterBaroMetric").sub(v => { G.ecrireL("MD302_HPA", v ? 1 : 0); }, true); })(); }
		G.boucle(b.bus, "ecran pilote", dt => {
			const e = this.etat, rapide = cinq.maj(dt), secours = rapide ? G.L("DISPLAY_BACKUP_" + n) > 0.5 : this.actif;
			if (secours !== this.actif) {
				this.actif = secours; if (this.comp) { this.comp.voir(secours); } e.m.casDepuis = 0;
				if (secours) { avant = dcp.value; dcp.value = false; } else if (avant) { dcp.value = true; }        /* le secours occupe l'ecran entier ; le volet revient ensuite */
				if (this.touches) { this.touches[0].label.set(secours ? "CAS Up" : ""); this.touches[1].label.set(secours ? "CAS Dn" : ""); }
			}
			if (secours && rapide && dcp.value) { dcp.value = false; }
			/* le jeu engage lui-meme l'autopilote a l'apparition de l'avion, puis nous le coupons : l'alerte « AP » de cinq secondes reste cachee tant que personne ne l'a demande (PA_VOULU, ecrit par les touches du poste) et que l'avion n'a pas vole */
			if (rapide && !this.paVu) { this.paVu = G.L("PA_VOULU") > 0 || !G.lire("SIM ON GROUND", "bool"); document.documentElement.classList.toggle("tbm960-pa-repos", !this.paVu); }
			/* panne de l'ecran central : l'ecran droit, s'il est plein, se partage au bout de quelques secondes (p267) */
			if (n === 2 && rapide) { const sans = sansMfd.maj(G.lire("CIRCUIT ON:" + G.num("circuit", "Circuit_MFD"), "bool") < 0.5, 0.2) > 4; if (sans && !coupe && !secours) { dcp.value = true; } coupe = sans; }
			if (secours || e.vues.size) {
				if (!this.lec) { this.lec = new G.Lecture("PFD"); e.m = this.lec.m; } this.lec.maj(dt); if (rapide) { e.m.cas = G.listeCas(sdk, b.casSystem); if (secours && this.comp) { e.m.casDepuis = defile.maj(e.m.cas, e.m.casDepuis || 0, this.comp.b.casMax); } }
				if (secours && this.comp) { this.comp.maj(e.m, dt); if (rapide && this.touches) { const r = this.comp.reste(e.m); this.touches[0].disabled.set(!(r & 2)); this.touches[1].disabled.set(!(r & 1)); } }
			}
		});
		return G.hote(sdk, "position:absolute;left:0px;top:0px;width:0px;height:0px;z-index:20", h => { this.comp = new G.Composite(h); });
	}
}
sdk.registerPlugin(G.protege(Tbm960Pfd, ["onInstalled", "registerSoftkeyMenus", "registerDisplayPaneViews", "renderToPfdInstruments"]));
