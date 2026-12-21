-- Algeria-Cities v2.1.0 — Sample 3NF SQL Queries

-- 1. Full administrative path + primary postal code + wilaya phone code
SELECT
    w.id AS wilaya_id,
    w.nom_fr AS wilaya,
    w.indicatif_tel,
    d.nom_fr AS daira,
    d.type AS daira_type,
    c.nom_fr AS commune,
    c.code_commune AS ons_code,
    c.code_postal,
    c.latitude,
    c.longitude
FROM communes c
JOIN dairas d ON d.id = c.id_daira
JOIN wilayas w ON w.id = d.id_wilaya
WHERE w.id = 68
ORDER BY d.nom_fr, c.nom_fr;

-- 2. Reverse lookup from any 5-digit Algérie Poste postal code
SELECT
    bp.code_postal,
    bp.nom_fr AS bureau_poste,
    bp.classe,
    bp.adresse_fr,
    c.nom_fr AS commune,
    d.nom_fr AS daira,
    w.nom_fr AS wilaya,
    w.wilaya_code_58
FROM bureaux_poste bp
JOIN communes c ON c.id = bp.id_commune
JOIN dairas d ON d.id = c.id_daira
JOIN wilayas w ON w.id = d.id_wilaya
WHERE bp.code_postal = '28001';

-- 3. Count dairas, communes, and post offices per wilaya
SELECT
    w.id,
    w.nom_fr,
    w.indicatif_tel,
    COUNT(DISTINCT d.id) AS nb_dairas,
    COUNT(DISTINCT c.id) AS nb_communes,
    COUNT(DISTINCT bp.id) AS nb_bureaux_poste
FROM wilayas w
LEFT JOIN dairas d ON d.id_wilaya = w.id
LEFT JOIN communes c ON c.id_daira = d.id
LEFT JOIN bureaux_poste bp ON bp.id_commune = c.id
GROUP BY w.id, w.nom_fr, w.indicatif_tel
ORDER BY w.id;
