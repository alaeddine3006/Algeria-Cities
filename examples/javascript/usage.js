const fs = require("fs");
const path = require("path");

const dataPath = path.join(__dirname, "../../data/json/algeria_wilayas_dairas_communes.json");
const { wilayas, dairas, communes, bureaux_poste } = JSON.parse(fs.readFileSync(dataPath, "utf8"));

const wilayaMap = new Map(wilayas.map(w => [w.id, w]));
const dairaMap = new Map(dairas.map(d => [d.id, d]));

// Example 1: Get Wilaya 68 (Bou Saâda) details + phone code + communes
const w68 = wilayaMap.get(68);
const w68Dairas = new Set(dairas.filter(d => d.id_wilaya === 68).map(d => d.id));
const w68Communes = communes.filter(c => w68Dairas.has(c.id_daira));
console.log(`Wilaya 68: ${w68.nom_fr} (${w68.nom_ar}) | Tel: ${w68.indicatif_tel} | Postal: ${w68.code_postal_prefixe}xxx | Communes: ${w68Communes.length}`);

// Example 2: Lookup by 5-digit postal code
const bp = bureaux_poste.find(b => b.code_postal === "16000");
if (bp) {
  const commune = communes.find(c => c.id === bp.id_commune);
  const daira = dairaMap.get(commune.id_daira);
  const wilaya = wilayaMap.get(daira.id_wilaya);
  console.log(`Postal 16000 -> ${bp.nom_fr} | ${commune.nom_fr}, ${daira.nom_fr}, ${wilaya.nom_fr}`);
}

// Example 3: Verify Alger Decree 26-112 (Mohammadia in El Harrach, Ain Taya & El Marsa in Rouiba)
const mohammadia = communes.find(c => c.id === 492);
console.log(`Mohammadia -> Circonscription: ${dairaMap.get(mohammadia.id_daira).nom_fr}`);
