/**
 * Node.js usage example for alaeddine3006/Algeria-Cities
 * Run from repository root: node examples/javascript/usage.js
 */

const fs = require("fs");
const path = require("path");

const dataPath = path.join(
  __dirname,
  "..",
  "..",
  "data",
  "json",
  "algeria_wilayas_dairas_communes.json"
);
const { wilayas, dairas, communes } = JSON.parse(fs.readFileSync(dataPath, "utf8"));

const wilayaById = new Map(wilayas.map(w => [w.id, w]));
const dairaById = new Map(dairas.map(d => [d.id, d]));

function getCommunesByWilaya(wilayaId) {
  const dairaIds = new Set(
    dairas.filter(d => d.id_wilaya === wilayaId).map(d => d.id)
  );
  return communes.filter(c => dairaIds.has(c.id_daira));
}

function searchCommune(query) {
  const q = query.trim().toLowerCase();
  return communes
    .filter(c => c.nom_fr.toLowerCase().includes(q) || c.nom_ar.includes(q))
    .map(c => {
      const d = dairaById.get(c.id_daira);
      const w = wilayaById.get(d.id_wilaya);
      return {
        commune: `${c.nom_fr} (${c.nom_ar})`,
        daira: `${d.nom_fr} (${d.nom_ar})`,
        wilaya: `${String(w.id).padStart(2, "0")} - ${w.nom_fr} (${w.nom_ar})`,
        coords: [c.lat, c.long],
      };
    });
}

console.log(`Loaded: ${wilayas.length} wilayas, ${dairas.length} dairas, ${communes.length} communes.`);
console.log("Communes in Boussaâda (68):", getCommunesByWilaya(68).length);
console.log("Search 'El Hamel':", searchCommune("El Hamel"));
console.log("Search 'تقرت':", searchCommune("تقرت"));
