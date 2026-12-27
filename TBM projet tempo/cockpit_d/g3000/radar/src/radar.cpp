// radar.cpp : moteur du radar meteo du TBM 960 (WASM, kit officiel MSFS 2024).
// Une instance par volet (parametre de panel.cfg : 1 volet de l'ecran gauche, 2 et 3 volets de l'ecran central, 4 volet de l'ecran droit).
// Le jeu calcule la pluie dans un cone (MapView) ; ici : inclinaison, stabilisation, secteur, coupe verticale au cap choisi, gain, palette.
// L'image remplit tout le rectangle de l'instrument. A plat : largeur 2 sin(45) R, hauteur R, avion au milieu du bas. En coupe : R sur R, avion au milieu du bord gauche.
// Nos ecrans la posent, a ces proportions, dans le cadre du radar de la base, sous ses arcs et ses textes.
// Reglages lus dans L:TBM960_WXR_<nom>_<volet>, ecrits par 66_radar_moteur.js. Rien n'est cree tant qu'aucun radar n'emet.
#include <MSFS/MSFS.h>
#include <MSFS/MSFS_Render.h>
#include <MSFS/MSFS_MapView.h>
#include <MSFS/MSFS_Vars.h>
#include <MSFS/MSFS_GaugeContext.h>
#include <MSFS/Render/nanovg.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

namespace {
constexpr float PI = 3.14159265358979f, RAD = PI / 180.f;
constexpr unsigned TAILLE = 1024;                 // carte demandee au jeu, en points
constexpr int NB = 4;
enum { MARCHE, PORTEE, TILT, CAP, SECTEUR, STAB, GAIN, SIGNE, NV };
const char* const NOMS[NV] = { "MARCHE", "PORTEE", "TILT", "CAP", "SECTEUR", "STAB", "GAIN", "SIGNE" };

struct Volet {
	FsContext ctx = 0; int n = 0; NVGcontext* vg = nullptr; FsTextureId carte = -1; bool cree = false, vue = false, propre = false;
	FsLVarId v[NV]; FsLVarId vie, etat, dessin; double r[NV] = {}, pose[NV]; int battement = 0, images = 0; double dernierGain = 1e9; int essais = 0; float repos = 0.f;
};
Volet volets[NB]; FsUnitId nombre;

Volet* trouve(FsContext ctx) { for (auto& p : volets) { if (p.vg && p.ctx == ctx) { return &p; } } return nullptr; }
double borne(double x, double a, double b) { return x != x ? a : x < a ? a : x > b ? b : x; }

// intensite de pluie (mm/h) d'un echo en dBZ : loi de Marshall et Palmer, Z = 200 R^1,6
float pluie(double dbz) { return (float)pow(pow(10., dbz / 10.) / 200., 1. / 1.6); }

// palette a seize couleurs de l'echelle HEAVY/LIGHT dessinee par la base ; le gain decale les seuils
struct Seuil { unsigned char r, g, b; float dbz; };
const Seuil PALETTE[] = { { 0, 0, 0, 23 }, { 0, 255, 0, 25 }, { 12, 222, 0, 27 }, { 24, 189, 0, 29 }, { 36, 155, 0, 31 }, { 48, 122, 0, 33 }, { 255, 255, 0, 35 }, { 246, 219, 0, 37 }, { 238, 182, 0, 39 }, { 229, 146, 0, 41 },
	{ 255, 0, 0, 43 }, { 220, 0, 0, 45 }, { 185, 0, 0, 47 }, { 150, 0, 0, 49 }, { 221, 80, 255, 51 }, { 178, 40, 195, 54 }, { 135, 0, 135, 80 } };
constexpr unsigned NP = sizeof(PALETTE) / sizeof(PALETTE[0]);

FsColor couleur(float r, float g, float b, float a) { FsColor c; c.r = r; c.g = g; c.b = b; c.a = a; return c; }

void palette(Volet& p, double gain) {
	FsRainRateColor c[NP];
	for (unsigned i = 0; i < NP; i++) { const Seuil& s = PALETTE[i]; c[i].color = couleur(s.r / 255.f, s.g / 255.f, s.b / 255.f, 1.f); float x = pluie(s.dbz - gain); const float m = 100.f - .01f * (NP - 1 - i); if (x > m) { x = m; } c[i].rainRate = i && x <= c[i - 1].rainRate ? c[i - 1].rainRate + .01f : x; }      // le jeu s'arrete a 100 mm/h
	fsMapViewSetWeatherRadarRainColors(p.ctx, p.carte, c, NP);
}

bool cree(Volet& p) {
	if (p.cree) { return p.carte >= 0; }
	if (p.essais >= 5 || p.repos > 0.f) { return false; }              // le jeu n'a que neuf cartes : cinq essais espaces de cinq secondes, le radar de la base reste en attendant
	p.essais++; p.repos = 5.f; p.carte = fsMapViewCreate(p.ctx, TAILLE, TAILLE, FS_RENDER_IMAGE_PREMULTIPLIED);
	if (p.carte < 0) { return false; }
	const FsContext c = p.ctx; const FsTextureId k = p.carte; p.cree = true;
	fsMapViewSet3D(c, k, false); fsMapViewSetViewMode(c, k, FS_MAP_VIEW_MODE_AERIAL); fsMapViewSet2DViewFollowMode(c, k, true);
	fsMapViewSetBackgroundColor(c, k, couleur(0, 0, 0, 1)); fsMapViewSetMapIsolinesVisibility(c, k, false);
	fsMapViewSetWeatherRadarVisibility(c, k, true); fsMapViewSetWeatherRadarV2(c, k, true); fsMapViewSetWeatherRadarClearColor(c, k, couleur(0, 0, 0, 1));
	fsMapViewSetWeatherRadarPitchLimitsInRadians(c, k, -30.f * RAD, 30.f * RAD); fsMapViewSetWeatherRadarBankLimitsInRadians(c, k, -30.f * RAD, 30.f * RAD);      // butees de l'antenne [E]
	for (double& x : p.pose) { x = 1e18; }
	p.dernierGain = 1e9; return true;
}

// n'envoie au jeu que ce qui a change
bool change(Volet& p, int i, double tolerance) { if (fabs(p.r[i] - p.pose[i]) <= tolerance) { return false; } p.pose[i] = p.r[i]; return true; }

void regle(Volet& p) {
	const FsContext c = p.ctx; const FsTextureId k = p.carte; const bool coupe = p.r[MARCHE] > 1.5;
	if (change(p, MARCHE, .1)) { fsMapViewSetWeatherRadarMode(c, k, coupe ? FS_MAP_VIEW_WEATHER_RADAR_MODE_VERTICAL : FS_MAP_VIEW_WEATHER_RADAR_MODE_HORIZONTAL); fsMapViewSetWeatherRadarConeAngleInRadians(c, k, (coupe ? 60.f : 90.f) * RAD); p.pose[TILT] = 1e18; }
	if (change(p, PORTEE, 1.)) { fsMapViewSet2DViewRadiusInMeters(c, k, (float)borne(p.r[PORTEE], 1000., 1000000.)); }
	bool t = change(p, TILT, .001); t = change(p, CAP, .01) || t; t = change(p, SIGNE, .1) || t;
	if (t) { const double s = p.r[SIGNE] < 0 ? -1. : 1.; fsMapViewSetWeatherRadarTiltInRadians(c, k, coupe ? 0. : s * borne(p.r[TILT], -15., 15.) * RAD, 0., coupe ? borne(p.r[CAP], -45., 45.) * RAD : 0.); }
	if (change(p, STAB, .1)) { const bool s = p.r[STAB] > .5; fsMapViewSetWeatherRadarStabilization(c, k, s, s); }
	const double g = borne(p.r[GAIN], -64., 64.); if (fabs(g - p.dernierGain) > .05) { p.dernierGain = g; palette(p, g); }
}
}      // namespace

extern "C" {
MSFS_CALLBACK void module_init(void) { }
MSFS_CALLBACK void module_deinit(void) { }

MSFS_CALLBACK bool RADAR_gauge_init(FsContext ctx, sGaugeInstallData* d) {
	int n = d && d->strParameters ? atoi(d->strParameters) : 0; if (n < 1 || n > NB) { return false; }
	Volet& p = volets[n - 1]; if (p.vg) { return false; }
	NVGparams q = {}; q.userPtr = ctx; q.edgeAntiAlias = true; NVGcontext* vg = nvgCreateInternal(&q); if (!vg) { return false; }
	p = Volet(); p.ctx = ctx; p.n = n; p.vg = vg; nombre = fsVarsGetUnitId("number"); char s[48];
	for (int i = 0; i < NV; i++) { snprintf(s, sizeof s, "TBM960_WXR_%s_%d", NOMS[i], n); p.v[i] = fsVarsRegisterLVar(s); p.pose[i] = 1e18; }
	snprintf(s, sizeof s, "TBM960_WXR_VIE_%d", n); p.vie = fsVarsRegisterLVar(s); snprintf(s, sizeof s, "TBM960_WXR_ETAT_%d", n); p.etat = fsVarsRegisterLVar(s); snprintf(s, sizeof s, "TBM960_WXR_DESSIN_%d", n); p.dessin = fsVarsRegisterLVar(s);
	return true;
}

MSFS_CALLBACK bool RADAR_gauge_update(FsContext ctx, float dt) {
	Volet* q = trouve(ctx); if (!q) { return true; } Volet& p = *q;
	for (int i = 0; i < NV; i++) { double x = 0.; fsVarsLVarGet(p.v[i], nombre, &x); p.r[i] = x == x ? x : 0.; }
	p.battement = (p.battement + 1) % 1000000; if (dt > 0.f && p.repos > 0.f) { p.repos -= dt; }      // compte les images, meme en pause
	fsVarsLVarSet(p.vie, nombre, (double)p.battement);
	const bool veut = p.r[MARCHE] > .5; if (!veut) { p.essais = 0; }      // eteindre puis rallumer redonne ses essais
	if (veut && cree(p)) { regle(p); if (!p.vue) { p.vue = true; fsMapViewSetVisibility(ctx, p.carte, true); } }
	else if (!veut && p.vue) { p.vue = false; fsMapViewSetVisibility(ctx, p.carte, false); }      // une carte cachee n'est plus calculee
	fsVarsLVarSet(p.etat, nombre, !veut ? 0. : p.vue ? 2. : -1.);
	return true;
}

MSFS_CALLBACK bool RADAR_gauge_draw(FsContext ctx, sGaugeDrawData* d) {
	Volet* q = trouve(ctx); if (!q || !d) { return true; } Volet& p = *q; const float L = (float)d->winWidth, H = (float)d->winHeight;
	if (!p.vue && p.propre) { return true; }          // rien a montrer et deja efface
	nvgBeginFrame(p.vg, L, H, d->winWidth ? (float)d->fbWidth / L : 1.f);
	nvgGlobalCompositeOperation(p.vg, NVG_COPY); nvgBeginPath(p.vg); nvgRect(p.vg, 0, 0, L, H); nvgFillColor(p.vg, nvgRGBAf(0, 0, 0, 0)); nvgFill(p.vg); nvgGlobalCompositeOperation(p.vg, NVG_SOURCE_OVER);
	if (p.vue) {
		const bool coupe = p.r[MARCHE] > 1.5; const float D = 1.41421356f;      // unite : la portee R
		const float face = coupe ? 0.f : -.5f * PI, large = coupe ? 60.f : (float)borne(p.r[SECTEUR] > 1. ? p.r[SECTEUR] : 90., 10., 90.), c = coupe ? 0.f : (float)borne(p.r[CAP], -(90. - large) / 2., (90. - large) / 2.);
		const float a = face + (c - .5f * large) * RAD, b = face + (c + .5f * large) * RAD;
		nvgSave(p.vg); if (coupe) { nvgTranslate(p.vg, 0.f, .5f * H); nvgScale(p.vg, L, H); } else { nvgTranslate(p.vg, .5f * L, H); nvgScale(p.vg, L / D, H); }
		nvgBeginPath(p.vg); nvgMoveTo(p.vg, 0, 0); nvgArc(p.vg, 0, 0, 1, a, b, NVG_CW); nvgClosePath(p.vg);
		nvgFillPaint(p.vg, nvgImagePattern(p.vg, -1, -1, 2, 2, 0, p.carte, 1)); nvgFill(p.vg); nvgRestore(p.vg);
	}
	p.propre = !p.vue; nvgEndFrame(p.vg);
	if (p.vue) { p.images = (p.images + 1) % 1000000; fsVarsLVarSet(p.dessin, nombre, (double)p.images); }      // preuve qu'une image a ete dessinee
	return true;
}

MSFS_CALLBACK bool RADAR_gauge_kill(FsContext ctx) {
	Volet* p = trouve(ctx); if (!p) { return true; }
	if (p->cree) { fsMapViewDelete(ctx, p->carte); } fsVarsLVarSet(p->etat, nombre, 0.); nvgDeleteInternal(p->vg); *p = Volet(); return true;
}
}
