-- ============================================================================
-- Sample SQL Queries for Algeria-Cities
-- Compatible with MySQL / MariaDB, PostgreSQL, and SQLite 3
-- ============================================================================

-- 1. Count dairas and communes per wilaya (top 10 largest)
SELECT
    w.id AS wilaya_id,
    w.nom_fr AS wilaya_fr,
    w.nom_ar AS wilaya_ar,
    COUNT(DISTINCT d.id) AS total_dairas,
    COUNT(c.id) AS total_communes
FROM wilayas w
LEFT JOIN dairas d ON d.id_wilaya = w.id
LEFT JOIN communes c ON c.id_daira = d.id
GROUP BY w.id, w.nom_fr, w.nom_ar
ORDER BY total_communes DESC, w.id ASC
LIMIT 10;

-- 2. Full hierarchy (Commune -> Daira -> Wilaya) for Wilaya 68 (Boussaada)
SELECT
    w.id AS wilaya_id,
    w.nom_fr AS wilaya_fr,
    d.nom_fr AS daira_fr,
    c.id AS commune_id,
    c.nom_fr AS commune_fr,
    c.nom_ar AS commune_ar,
    c.latitude,
    c.longitude
FROM communes c
JOIN dairas d ON c.id_daira = d.id
JOIN wilayas w ON d.id_wilaya = w.id
WHERE w.id = 68
ORDER BY d.nom_fr, c.nom_fr;

-- 3. List all dairas and communes in Touggourt (Wilaya 55)
SELECT
    d.nom_fr AS daira_fr,
    c.nom_fr AS commune_fr,
    c.nom_ar AS commune_ar
FROM communes c
JOIN dairas d ON c.id_daira = d.id
WHERE d.id_wilaya = 55
ORDER BY d.nom_fr, c.nom_fr;

-- 4. Search communes by French or Arabic name
SELECT
    c.id,
    c.nom_fr,
    c.nom_ar,
    d.nom_fr AS daira_fr,
    w.nom_fr AS wilaya_fr
FROM communes c
JOIN dairas d ON c.id_daira = d.id
JOIN wilayas w ON d.id_wilaya = w.id
WHERE LOWER(c.nom_fr) LIKE '%el hamel%'
   OR c.nom_ar LIKE '%الهامل%';

-- 5. Find communes within a geographic bounding box (example: around Algiers)
SELECT
    c.nom_fr,
    c.nom_ar,
    c.latitude,
    c.longitude
FROM communes c
WHERE c.latitude BETWEEN 36.60 AND 36.85
  AND c.longitude BETWEEN 2.80 AND 3.35
ORDER BY c.nom_fr;
