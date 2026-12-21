<?php
/**
 * PHP / Laravel / WooCommerce usage example for Algeria-Cities v2.1.0
 */

$json = file_get_contents(__DIR__ . '/../../data/json/algeria_wilayas_dairas_communes.json');
$data = json_decode($json, true, 512, JSON_THROW_ON_ERROR);

$wilayas = array_column($data['wilayas'], null, 'id');
$dairas  = array_column($data['dairas'], null, 'id');

// Get all communes in a given wilaya (e.g. 05 Batna)
function getCommunesByWilaya(int $wilayaId, array $dairas, array $communes): array {
    $dairaIds = [];
    foreach ($dairas as $d) {
        if ($d['id_wilaya'] === $wilayaId) {
            $dairaIds[$d['id']] = true;
        }
    }
    return array_values(array_filter($communes, fn($c) => isset($dairaIds[$c['id_daira']])));
}

$batnaCommunes = getCommunesByWilaya(5, $dairas, $data['communes']);
echo sprintf(
    "Wilaya 05: %s (%s) | Tel: %s | Communes: %d\n",
    $wilayas[5]['nom_fr'],
    $wilayas[5]['nom_ar'],
    $wilayas[5]['indicatif_tel'],
    count($batnaCommunes)
);
