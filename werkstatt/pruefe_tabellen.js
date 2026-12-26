// Prüft vor jedem Hochladen: Hat jede Einheit und jedes Gebäude alle nötigen Einträge, und bleiben ganze Runden frei von ungültigen Orten?
// node werkstatt/pruefe_tabellen.js [Saat] [Sekunden]
const h = require("fs").readFileSync(__dirname + "/../index.html", "utf8"), regeln = h.slice(h.indexOf("// ===== 1. EINSTELLUNGEN"), h.indexOf("// ===== 8. EINGABE"));
const saat = +process.argv[2] || 1, dauer = (+process.argv[3] || 45) * 1000; let z = saat * 7919 + 3; Math.random = () => (z = z * 16807 % 2147483647) / 2147483647;
eval(`(()=>{const verteileZier=()=>{};${regeln}
let schlecht=0;const sage=t=>{schlecht++;console.log('FEHLER',t)};
for(const n of [...Object.keys(EINHEIT),...Object.keys(PREIS),'reh','hirsch','wolf','raeuber'])if(!(GROESSE[n]>0))sage('GROESSE fehlt: '+n);
for(const n in EINHEIT)if(!(KRAFT[n]>=0))sage('KRAFT fehlt: '+n);
for(const l of ['de','pl'])for(const n in EINHEIT){if(!TEXTE[l].einheit[n])sage(l+' Name fehlt: '+n);if(!TEXTE[l].starkGegen[n]&&n!=='bewohner')sage(l+' starkGegen fehlt: '+n)}
const gut=o=>Number.isFinite(o.x)&&Number.isFinite(o.y),T1=Date.now(),V=['wald','berg','steppe'];let w=0;
for(;Date.now()-T1<${dauer}&&!schlecht;w++){neuesSpiel(['mittel','schwer','sehrschwer','leicht'][w%4],1+w%2,w%2?'mittel':'klein',['wiese','see','wald','winter'][w%4],V[(w+${saat})%3]);spiel.laeuft=true;let u=0;
while(!spiel.ende&&spiel.zeit<2400&&!schlecht&&Date.now()-T1<${dauer}){schritt(.1);ereignisse.length=0;spiel.nachrichten.length=0;spiel.besiegt=null;u+=.1;if(u>=1&&!spiel.ende){u=0;denke(0,STUFEN.schwer);
for(const l of ['leute','tiere','gebaeude','pfeile','trupps'])for(const o of spiel[l])if(!gut(o)||(o.leben!==undefined&&!Number.isFinite(o.leben)))sage(l+' ungültig @'+spiel.zeit.toFixed(0)+' '+JSON.stringify(o).slice(0,300))}}
console.log('Runde',w,spiel.zeit.toFixed(0)+'s',schlecht?'':'sauber')}
console.log(schlecht?'NICHT IN ORDNUNG':'ALLES GUT')})()`);
