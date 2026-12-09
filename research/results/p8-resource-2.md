# p8-resource-2 reproduction check, run 2026-12-09 12:30 UTC

Statistics only. t to 12 decimals; 'recorded' is the gate-null row (2 decimals).

## Gates recomputed from the inputs their runs read

| Gate | input read | t (this run) | rows | recorded t, rows | matches record |
|---|---|---:|---:|---|---|
| W50 `patent-surge` | P8 copies (reproduction flag) | +0.392313497017 | 534 | +0.39, 534 | yes |
| W53 `hh-credit` | P8 vintages (reproduction flag) | -2.712228933248 | 3114 | -2.71, 3114 | yes |
| W54 `corp-credit` | P8 vintages (reproduction flag) | -1.200999349127 | 3077 | -1.20, 3077 | yes |
| W55 `house-price` | P8 vintages (reproduction flag) | -1.367272543435 | 2500 | -1.37, 2500 | yes |
| W56 `house-value` | Dallas Fed IHPD release files (open) | -2.237795940432 | 2615 | -2.24, 2615 | yes |

## Open BIS copy (W53-W55)

Gate design with the open copy's values on the gate's own as-known calendar (P8's
vintage end quarters; the open file is one current vintage, so this is not the gate):

| Gate | gate t (P8 vintages), rows | open values on the calendar t, rows | gap t |
|---|---|---|---:|
| W53 | -2.712228933248, 3114 | -2.716585639910, 3114 | 0.00436 |
| W54 | -1.200999349127, 3077 | -1.566576143766, 3077 | 0.366 |
| W55 | -1.367272543435, 2500 | -1.215661870693, 2500 | 0.152 |

Latest-vintage cell (shown in each gate's results, not gating): one copy, L = d - 2.

| Gate | recorded cell t, rows | P8 2025-11-30 t, rows | open BIS t, rows | gap t |
|---|---|---|---|---:|
| W53 | -2.70, 3128 | -2.697160752693, 3128 | -2.630142511396, 3128 | 0.067 |
| W54 | -1.67, 3092 | -1.666069377225, 3092 | -1.656050751258, 3092 | 0.01 |
| W55 | -1.81, 3537 | -1.810989022455, 3537 | -1.829770613583, 3537 | 0.0188 |

Values, P8 2025-11-30 vintage against the open copy, over each market's P8 span:

| Gate | series | quarters in both | P8 only | open only | differ (> 1e-9) | markets differing | max abs gap (where) | max rel gap (where) |
|---|---|---:|---:|---:|---:|---:|---|---|
| W53 | household credit, % GDP | 3806 | 0 | 0 | 1355 | 21 | 6.4 (IE 2019Q4) | 0.161 (IE 2024Q4) |
| W54 | corporate credit, % GDP | 3739 | 0 | 0 | 1605 | 21 | 10.7 (IE 2024Q1) | 0.0845 (IE 2024Q1) |
| W55 | real residential property prices, 2010 = 100 | 4631 | 0 | 0 | 3749 | 19 | 10.9 (DK 2022Q4) | 0.0963 (DK 2022Q4) |

P8 vintages read per gate (market-vintage pairs): W53 840, W54 840, W55 1008. W56 IHPD releases read: 59.

