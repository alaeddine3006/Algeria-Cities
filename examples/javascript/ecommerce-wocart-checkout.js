/**
 * E-Commerce & Delivery Carrier Adapter (Wocart / WooCommerce / Yalidine / ZR Express / Maystro)
 * Maps Algeria's 69 official wilayas (Law n° 26-06) to legacy 58-wilaya carrier APIs seamlessly.
 */
const fs = require("fs");
const path = require("path");

const bridgePath = path.join(__dirname, "../../data/carriers/wilaya_mapping_69_to_58_48.json");
const { wilayas } = JSON.parse(fs.readFileSync(bridgePath, "utf8"));
const byId = new Map(wilayas.map(w => [w.id, w]));

/**
 * Resolve shipping payload for a carrier that still uses 58-wilaya IDs.
 * @param {number} wilayaId69 - Official 1..69 wilaya ID selected by customer
 * @param {boolean} carrierSupports69 - Set true once carrier API activates 59..69
 */
function resolveCarrierWilayaCode(wilayaId69, carrierSupports69 = false) {
  const entry = byId.get(Number(wilayaId69));
  if (!entry) throw new Error(`Unknown wilaya ID: ${wilayaId69}`);
  return {
    official_id_69: entry.id,
    carrier_wilaya_id: carrierSupports69 ? entry.id : entry.wilaya_code_58,
    nom_fr: entry.nom_fr,
    nom_ar: entry.nom_ar,
    indicatif_tel: entry.indicatif_tel,
    code_postal_prefixe: entry.code_postal_prefixe,
    fallback_applied: !carrierSupports69 && entry.is_new_2026,
  };
}

// Demo: Customer orders from Bou Saâda (68) on a 58-wilaya carrier
console.log("Bou Saâda (58-wilaya carrier):", resolveCarrierWilayaCode(68, false));
console.log("Bou Saâda (69-wilaya carrier):", resolveCarrierWilayaCode(68, true));
console.log("Barika (58-wilaya carrier):", resolveCarrierWilayaCode(60, false));
