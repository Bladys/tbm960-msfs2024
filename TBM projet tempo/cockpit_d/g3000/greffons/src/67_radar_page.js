/* 67_radar_page.js : page tactile du radar meteo (ecrans tactiles seulement) ; le moteur est dans 66_radar_moteur.js */
/* ---------- page tactile, a la place de celle de la base, ou secteur, stabilisation et inclinaison sont fixes ---------- */
G.PageRadar = class extends G.PageGtc {
	get titre() { return "Weather Radar Settings"; }
	dessin(p, sv) {
		const r = this.r = sv.radar, n = r.n, S = r.S, B = (x, y, l, h, o) => { const b = new G.Bouton(p, Object.assign({ x: x, y: y, l: l, h: h }, o)); this.B.push(b); return b; }, bascule = s => () => { s.value = !s.value; }, X = i => 30 + i * 235, L = 225;
		this.att = 0; this.b = {
			actif: B(X(0), 56, L, 112, { t: "Radar On", z: 1, f: bascule(S.actif) }), mode: B(X(1), 56, L, 112, { t: "Display Mode", v: "Standby", f: () => this.mode() }),
			coupe: B(X(2), 56, L, 112, { t: "Scan", v: "Horizontal", f: () => { S.coupe.value = S.coupe.value === r.V ? r.H : r.V; } }), secteur: B(X(3), 56, L, 112, { t: "Sector Scan", v: "FULL", f: () => { const T = G.WXR.SECTEURS, i = T.indexOf(Math.round(G.wxr("SECTEUR", n))); G.ecrireWxr("SECTEUR", n, T[(i + 1) % T.length]); } }),
			stab: B(X(0), 178, L, 112, { t: "Stabilizer", z: 1, f: () => G.ecrireWxr("STAB", n, G.wxr("STAB", n) > 0.5 ? 0 : 1) }), calibre: B(X(1), 178, L, 112, { t: "Calibrated\nGain", z: 1, f: bascule(S.calibre) }),
			ligne: B(X(2), 178, L, 112, { t: "Bearing Line", z: 1, f: () => { const s = S.coupe.value === r.V ? S.ligneTilt : S.ligneCap; s.value = !s.value; } }), zero: B(X(3), 178, L, 112, { t: "Center\nTilt / BRG", f: () => { this.tPousse = 0; G.ecrireWxr("TILT", n, 0); G.ecrireWxr("CAP", n, 0); } })
		};
		const cadre = (x, titre) => { const c = G.Cadre(p, x, 306, 304, 380, titre); return new G.Mot(c, 0, 176, 42, { l: 300, a: "center", c: G.C.cyan }); };
		this.v = { tilt: cadre(30, "Tilt"), cap: cadre(343, "Bearing"), gain: cadre(656, "Gain") };
		this.b.tiltP = B(82, 356, 200, 110, { t: "UP", p: 34, f: () => this.pousse("TILT", 1) }); this.b.tiltM = B(82, 558, 200, 110, { t: "DN", p: 34, f: () => this.pousse("TILT", -1) });
		this.b.capM = B(357, 538, 132, 130, { t: "L", p: 40, f: () => this.pousse("CAP", -1) }); this.b.capP = B(501, 538, 132, 130, { t: "R", p: 40, f: () => this.pousse("CAP", 1) });
		this.b.gainM = B(670, 538, 132, 130, { t: "\u2212", p: 46, f: () => this.gain(-1) }); this.b.gainP = B(814, 538, 132, 130, { t: "+", p: 46, f: () => this.gain(1) });
		this.note = new G.Mot(p, 30, 702, 25, { l: 930, a: "center", c: "#b8c8ca" });
	}
	/* appuis rapproches : le pas grandit, comme sur un bouton tenu */
	pousse(k, s) { const t = Date.now(), W = G.WXR; this.serie = t - (this.tPousse || 0) < 400 && this.kPousse === k + s ? this.serie + 1 : 0; this.tPousse = t; this.kPousse = k + s; const pas = (k === "TILT" ? W.PAS_TILT : W.PAS_CAP) * (this.serie > 5 ? 4 : 1), m = k === "TILT" ? W.TILT : W.CAP; G.ecrireWxr(k, this.r.n, G.borner(Math.round((G.wxr(k, this.r.n) + s * pas) / pas) * pas, -m, m)); }
	gain(s) { const g = this.r.S.gain; g.value = G.borner(Math.round(g.value) + s, this.r.gMin, this.r.gMax); }
	/* au sol, le manuel demande une confirmation : le radar rayonne devant l'avion */
	mode() {
		const S = this.r.S, M = G.RADAR; if (S.mode.value !== M.VEILLE) { S.mode.value = M.VEILLE; return; }
		if (!G.radarAuSol() || this.r.balaye()) { S.mode.value = M.METEO; return; }
		this.r.demande("CAUTION: Activating radar on ground. Read and follow all safety precautions.\nContinue activating radar?", () => { S.mode.value = M.METEO; }, () => { if (this.att > 0) { this.att = 0; S.mode.value = M.METEO; } else { this.att = 6; } });
	}
	/* joystick : BRG a gauche et a droite, TILT en haut et en bas (figure 7.15.1) */
	evenement(e) { const q = { JoystickLeft: ["CAP", -1], JoystickRight: ["CAP", 1], JoystickUp: ["TILT", 1], JoystickDown: ["TILT", -1] }[e]; if (!q || !this.r.S.actif.value || !this.moteur) { return false; } this.pousse(q[0], q[1]); return true; }
	maj() {
		const r = this.r, S = r.S, b = this.b, n = r.n, on = !!S.actif.value, coupe = S.coupe.value === r.V, vie = G.wxr("VIE", n), des = G.wxr("DESSIN", n); if (des !== this.des) { this.des = des; this.fige = 0; } else { this.fige = (this.fige || 0) + 0.1; } if (vie !== this.vie) { this.vie = vie; this.muet = 0; } else { this.muet = (this.muet === undefined ? 9 : this.muet) + 0.1; } this.att = Math.max(0, this.att - 0.1);
		const mo = this.moteur = this.muet < 2 && G.wxr("ETAT", n) > -0.5 && !(G.wxr("ETAT", n) > 1.5 && this.fige > 2) && G.wxr("BASE", n) < 0.5, tilt = G.wxr("TILT", n), cap = G.wxr("CAP", n), cal = !!S.calibre.value;
		b.actif.allume(on); b.mode.activer(on).valeur(S.mode.value === G.RADAR.METEO ? "Weather" : "Standby"); b.coupe.activer(on).valeur(coupe ? "Vertical" : "Horizontal"); b.secteur.activer(on && mo && !coupe).valeur(G.WXR.texteSecteur(G.wxr("SECTEUR", n)));
		b.stab.activer(on && mo).allume(mo && G.wxr("STAB", n) > 0.5); b.calibre.activer(on).allume(cal); b.ligne.activer(on).texte(coupe ? "Tilt Line" : "Bearing Line").allume(!!(coupe ? S.ligneTilt : S.ligneCap).value); b.zero.activer(on && mo && (tilt !== 0 || cap !== 0));
		[b.tiltP, b.tiltM, b.capM, b.capP].forEach(q => q.activer(on && mo)); [b.gainM, b.gainP].forEach(q => q.activer(on && !cal));
		this.v.tilt.mettre(G.WXR.texteTilt(mo ? tilt : 0)); this.v.cap.mettre(G.WXR.texteCap(mo ? cap : 0)); this.v.gain.mettre(cal ? "CALIBRATED" : (S.gain.value > 0 ? "+" : "") + Math.round(S.gain.value) + " dB");
		const J = this.att > 0; this.note.mettre(J ? "CAUTION: radar on ground. Press Display Mode again to radiate." : !on ? "Press Radar On to start the weather radar" : S.mode.value !== G.RADAR.METEO ? (G.radarAuSol() ? "On ground the radar stays in standby. It radiates by itself after takeoff." : "Press Display Mode to radiate") : mo ? "Joystick: BRG left / right, TILT up / down" : "Basic radar image: tilt, bearing and sector scan not available").couleur(J ? G.C.jaune : "#b8c8ca");
	}
};
/* le radar emet-il deja ? un seul abonne par ecran, quel que soit le nombre d'ouvertures de la page */
G.balayageRadar = bus => { let q = G.balaye1; if (!q || q.bus !== bus) { q = G.balaye1 = { bus: bus, v: false }; bus.getSubscriber().on("wx_radar_is_scan_active").handle(v => { q.v = !!v; }); } return q; };
/* ce que la page demande au jeu ; dialogue : la boite de confirmation de la base si elle est la */
G.serviceRadar = function (common, bus, pane, dialogue) {
	G.modesRadar(common); const R = common.WeatherRadarUserSettings.getDisplayPaneManager(bus, pane), C = G.WXR.coupe(), s = n => R.getSetting(n), o = { n: G.WXR.voletDe(common)[pane] || 2, H: C.Horizontal, V: C.Vertical, gMin: -64, gMax: 12 };
	o.S = { actif: common.WeatherRadarUserSettings.getMasterManager(bus).getSetting("wxrActive"), mode: s("wxrOperatingMode"), coupe: s("wxrScanMode"), calibre: s("wxrCalibratedGain"), gain: s("wxrGain"), ligneCap: s("wxrShowBearingLine"), ligneTilt: s("wxrShowTiltLine") };
	const q = G.balayageRadar(bus); o.balaye = () => q.v;
	o.demande = (t, oui, sinon) => { let p = null; try { p = dialogue && dialogue(t); } catch (e) { p = null; } if (p && p.then) { p.then(v => { if (v) { oui(); } }, () => { }); } else { sinon(); } }; return o;
};
