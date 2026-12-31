<?php
declare(strict_types=1);

/**
 * Algeria-Cities Carrier Bridge (PHP 8.1+, zero external dependencies)
 * Ready for WooCommerce, Laravel, and Algerian delivery APIs
 * (Yalidine, ZR Express, Maystro Delivery, Noest).
 */
final class AlgeriaCarrierBridge
{
    /** @var array<int, array<string, mixed>> */
    private array $wilayaById = [];
    /** @var array<string, int> */
    private array $wilayaLookup = [];
    /** @var array<int, array<string, mixed>> */
    private array $dairaById = [];
    /** @var array<int, array<string, mixed>> */
    private array $communes = [];
    /** @var array<int, string> */
    private array $principalPostalByCommune = [];

    /**
     * @param array<int, array<string, mixed>> $wilayas
     * @param array<int, array<string, mixed>> $dairas
     * @param array<int, array<string, mixed>> $communes
     * @param array<int, array<string, mixed>> $postOffices
     * @param array<string, int> $aliases
     */
    public function __construct(
        array $wilayas,
        array $dairas = [],
        array $communes = [],
        array $postOffices = [],
        array $aliases = []
    ) {
        foreach ($wilayas as $w) {
            $id = (int) ($w['id'] ?? $w['code'] ?? 0);
            if ($id <= 0) {
                continue;
            }
            $this->wilayaById[$id] = $w;
            $this->wilayaLookup[(string) $id] = $id;
            $this->wilayaLookup[str_pad((string) $id, 2, '0', STR_PAD_LEFT)] = $id;
            $candidates = [$w['nom_fr'] ?? $w['name_fr'] ?? '', $w['nom_ar'] ?? $w['name_ar'] ?? ''];
            if (!empty($w['aliases']) && is_array($w['aliases'])) {
                $candidates = array_merge($candidates, $w['aliases']);
            }
            foreach ($candidates as $cand) {
                $key = self::normalizeName((string) $cand);
                if ($key !== '') {
                    $this->wilayaLookup[$key] = $id;
                }
            }
        }

        $defaultAliases = [
            'el menia' => 58,
            'el meniaa' => 58,
            'el golea' => 58,
            'in salah' => 53,
            'ain salah' => 53,
            'in guezzam' => 54,
            'ain guezzam' => 54,
            'el mghair' => 57,
            'el meghaier' => 57,
            'ain oussera' => 65,
            'ain ouessara' => 65,
            'bou saada' => 68,
            'boussaada' => 68,
            'bousaada' => 68,
            'tamanrasset' => 11,
            'tamenghasset' => 11,
            'algiers' => 16,
            'alger' => 16,
            'bba' => 34,
            'sba' => 22,
            'oeb' => 4,
        ];
        foreach (array_merge($defaultAliases, $aliases) as $alias => $id) {
            if (isset($this->wilayaById[$id])) {
                $this->wilayaLookup[self::normalizeName($alias)] = (int) $id;
            }
        }

        foreach ($dairas as $d) {
            $id = (int) ($d['id'] ?? 0);
            if ($id > 0) {
                $this->dairaById[$id] = $d;
            }
        }

        $this->communes = $communes;
        foreach ($communes as $c) {
            $id = (int) ($c['id'] ?? 0);
            if ($id > 0 && !empty($c['code_postal'])) {
                $this->principalPostalByCommune[$id] = (string) $c['code_postal'];
            }
        }

        foreach ($postOffices as $office) {
            $cid = (int) ($office['id_commune'] ?? $office['commune_id'] ?? 0);
            if ($cid > 0 && ($office['is_principal'] ?? false) === true && !empty($office['code_postal'])) {
                $this->principalPostalByCommune[$cid] = (string) $office['code_postal'];
            }
        }
    }

    public static function fromJsonDir(string $jsonDir): self
    {
        $dir = rtrim($jsonDir, '/\\');
        $read = static function (string $file) use ($dir): array {
            $path = $dir . DIRECTORY_SEPARATOR . $file;
            if (!is_file($path)) {
                return [];
            }
            $decoded = json_decode((string) file_get_contents($path), true);
            return is_array($decoded) ? $decoded : [];
        };

        return new self(
            $read('wilayas.json'),
            $read('dairas.json'),
            $read('communes.json'),
            $read('bureaux_poste.json')
        );
    }

    public static function normalizeName(string $input): string
    {
        $s = trim($input);
        if ($s === '') {
            return '';
        }
        $s = preg_replace('/\x{0640}+/u', '', $s) ?? $s;
        $s = preg_replace('/[\x{064B}-\x{065F}\x{0670}]/u', '', $s) ?? $s;
        $s = str_replace(['أ', 'إ', 'آ', 'ٱ'], 'ا', $s);
        $s = str_replace(['ة', 'ى', 'ؤ', 'ئ'], ['ه', 'ي', 'و', 'ي'], $s);
        if (function_exists('iconv') && preg_match('/[\x{00C0}-\x{017F}]/u', $s)) {
            $t = @iconv('UTF-8', 'ASCII//TRANSLIT//IGNORE', $s);
            if (is_string($t) && $t !== '') {
                $s = $t;
            }
        }
        $s = preg_replace('/[\'’`"()\[\]{}.,;\/\\_-]+/u', ' ', $s) ?? $s;
        $s = preg_replace('/\s+/u', ' ', $s) ?? $s;
        $s = trim($s);
        return function_exists('mb_strtolower') ? mb_strtolower($s, 'UTF-8') : strtolower($s);
    }

    /**
     * @return array<string, mixed>|null
     */
    public function resolveWilaya(int|string $query, int $targetScheme = 69): ?array
    {
        $raw = trim((string) $query);
        if ($raw === '') {
            return null;
        }
        $id = null;
        if (ctype_digit($raw) && isset($this->wilayaById[(int) $raw])) {
            $id = (int) $raw;
        } else {
            $key = self::normalizeName($raw);
            $id = $this->wilayaLookup[$key] ?? null;
        }
        if ($id === null) {
            return null;
        }

        $w = $this->wilayaById[$id];
        $mappedId = $id;
        if ($targetScheme === 58) {
            $mappedId = (int) ($w['wilaya_code_58'] ?? $id);
        } elseif ($targetScheme === 48) {
            $mappedId = (int) ($w['wilaya_code_48'] ?? $id);
        }
        $mapped = $this->wilayaById[$mappedId] ?? $w;

        return [
            'official_id_69' => $id,
            'target_scheme' => $targetScheme,
            'carrier_wilaya_id' => $mappedId,
            'fallback_applied' => $mappedId !== $id,
            'nom_fr' => $w['nom_fr'] ?? $w['name_fr'] ?? null,
            'nom_ar' => $w['nom_ar'] ?? $w['name_ar'] ?? null,
            'carrier_nom_fr' => $mapped['nom_fr'] ?? $mapped['name_fr'] ?? null,
            'carrier_nom_ar' => $mapped['nom_ar'] ?? $mapped['name_ar'] ?? null,
            'code_postal_prefixe' => $w['code_postal_prefixe'] ?? null,
            'indicatif_tel' => $w['indicatif_tel'] ?? null,
        ];
    }

    public function getPrincipalPostalCode(int $communeId): ?string
    {
        return $this->principalPostalByCommune[$communeId] ?? null;
    }

    /**
     * @return array<string, mixed>
     */
    public function mapCheckoutAddress(int|string $wilaya, string $commune, string $carrier = 'generic', int $scheme = 58): array
    {
        $w = $this->resolveWilaya($wilaya, $scheme);
        if ($w === null) {
            return ['matched' => false, 'carrier' => $carrier, 'reason' => 'wilaya_not_found'];
        }
        $needle = self::normalizeName($commune);
        foreach ($this->communes as $c) {
            $did = (int) ($c['id_daira'] ?? $c['daira_id'] ?? 0);
            $d = $this->dairaById[$did] ?? null;
            $wid = $d !== null ? (int) ($d['id_wilaya'] ?? $d['wilaya_id'] ?? 0) : 0;
            if ($wid !== $w['official_id_69']) {
                continue;
            }
            $candidates = [$c['nom_fr'] ?? $c['name_fr'] ?? '', $c['nom_ar'] ?? $c['name_ar'] ?? ''];
            if (!empty($c['aliases']) && is_array($c['aliases'])) {
                $candidates = array_merge($candidates, $c['aliases']);
            }
            foreach ($candidates as $cand) {
                if (self::normalizeName((string) $cand) === $needle) {
                    $cid = (int) ($c['id'] ?? 0);
                    return [
                        'matched' => true,
                        'carrier' => $carrier,
                        'wilaya' => $w,
                        'commune' => [
                            'id' => $cid,
                            'code_commune' => $c['code_commune'] ?? null,
                            'nom_fr' => $c['nom_fr'] ?? $c['name_fr'] ?? null,
                            'nom_ar' => $c['nom_ar'] ?? $c['name_ar'] ?? null,
                            'code_postal_principal' => $this->getPrincipalPostalCode($cid),
                        ],
                    ];
                }
            }
        }
        return ['matched' => false, 'carrier' => $carrier, 'reason' => 'commune_not_found_in_wilaya', 'wilaya' => $w];
    }
}
