// 1. le fichier construit se lit en ES2017 strict ; 2. differences de code avec la version francaise, textes mis a part.
const fs = require("fs"), acorn = require("internal/deps/acorn/acorn/dist/acorn");
const neuf = fs.readFileSync("../ecran2/TBM960_Tablette.js", "utf8"), ancien = fs.readFileSync("avant/TBM960_Tablette.js", "utf8");
for (const v of [2015, 2016, 2017]) { try { acorn.parse(neuf, { ecmaVersion: v, sourceType: "script" }); console.log("ES" + v + " : lu sans faute"); } catch (e) { console.log("ES" + v + " : " + e.message); } }
const recents = neuf.match(/\.(flat|flatMap|matchAll|replaceAll|at|trimStart|trimEnd|allSettled|finally)\(|Object\.fromEntries|globalThis|BigInt|\(\?<[=!]|structuredClone/g); console.log("fonctions trop recentes :", recents || "aucune");
const jetons = t => { const r = []; for (const k of acorn.tokenizer(t, { ecmaVersion: 2017 })) { r.push(k.type.label === "string" ? "T" : k.type.label === "regexp" ? "/" + k.value.pattern + "/" : k.value !== undefined ? String(k.value) : k.type.label); } return r; };
// regroupe par declaration de premier niveau de la fonction unique, pour des comparaisons courtes
const blocs = t => { const a = acorn.parse(t, { ecmaVersion: 2017 }), f = (function cherche(n) { if (n.type === "ExpressionStatement") { const c = n.expression; const g = c.type === "UnaryExpression" ? c.argument : c; return g.callee ? g.callee.body.body : null; } return null; })(a.body.find(n => n.type === "ExpressionStatement" && !n.directive)), m = new Map(); f.forEach((n, i) => { const nom = n.type === "FunctionDeclaration" || n.type === "ClassDeclaration" ? n.id.name : n.type === "VariableDeclaration" ? n.declarations.map(d => d.id.name || t.slice(d.id.start, d.id.end)).join(",") : "instruction " + i; m.set(nom, t.slice(n.start, n.end)); }); return m; };
const A = blocs(ancien), N = blocs(neuf); console.log("declarations :", A.size, "->", N.size, "; nouvelles :", [...N.keys()].filter(k => !A.has(k)), "; parties :", [...A.keys()].filter(k => !N.has(k)));
let egales = 0, textes = 0; const code = [];
for (const [k, v] of N) { if (!A.has(k)) { continue; } if (A.get(k) === v) { egales++; } else if (jetons(A.get(k)).join(" ") === jetons(v).join(" ")) { textes++; } else { code.push(k); } }
console.log("identiques :", egales, "; textes seulement :", textes, "; code modifie :", code.length, code.join(" | "));
