# R123 dry run (counts only; no dose-outcome number)

Command: `DRY=1 uv run python -I research/lib/newspessrep1.py` at f4afe3e4, before the real run. Notes: the frozen 200-of-250 standardisation leaves 42 valid sessions in 1959 (the 1958 coverage dip, 81% valid at the floor, empties the windows); shown cell 8 (W123's floor on this span) has no rows, because at that floor no window reaches 200 valid sessions. Both are consequences of the card's rules; nothing is amended.

```
counts digest (sha256 of W123's 39 count files, first 16) b2a210e1406319a4
1935: sessions 301, articles 1292935, financial 8232, valid z 301, scans dropped 0
1936: sessions 301, articles 1210385, financial 6319, valid z 301, scans dropped 0
1937: sessions 299, articles 1169090, financial 6125, valid z 299, scans dropped 0
1938: sessions 301, articles 1102453, financial 5940, valid z 301, scans dropped 0
1939: sessions 300, articles 1068677, financial 4635, valid z 300, scans dropped 0
1940: sessions 302, articles 1201613, financial 4895, valid z 302, scans dropped 0
1941: sessions 301, articles 1463904, financial 5453, valid z 301, scans dropped 0
1942: sessions 301, articles 1300988, financial 3662, valid z 299, scans dropped 0
1943: sessions 301, articles 1225692, financial 3336, valid z 301, scans dropped 0
1944: sessions 298, articles 1108433, financial 3092, valid z 297, scans dropped 0
1945: sessions 286, articles 1131094, financial 3182, valid z 286, scans dropped 0
1946: sessions 281, articles 936832, financial 2966, valid z 280, scans dropped 0
1947: sessions 283, articles 802878, financial 2477, valid z 282, scans dropped 0
1948: sessions 283, articles 728159, financial 2078, valid z 276, scans dropped 0
1949: sessions 282, articles 785155, financial 1766, valid z 268, scans dropped 0
1950: sessions 281, articles 745085, financial 1567, valid z 260, scans dropped 0
1951: sessions 283, articles 708864, financial 1681, valid z 267, scans dropped 0
1952: sessions 271, articles 664331, financial 1875, valid z 269, scans dropped 0
1953: sessions 251, articles 673731, financial 1738, valid z 247, scans dropped 0
1954: sessions 252, articles 687085, financial 1765, valid z 248, scans dropped 0
1955: sessions 252, articles 671246, financial 1823, valid z 243, scans dropped 0
1956: sessions 251, articles 670882, financial 1566, valid z 241, scans dropped 0
1957: sessions 252, articles 627547, financial 1583, valid z 246, scans dropped 0
1958: sessions 252, articles 593931, financial 1267, valid z 205, scans dropped 0
1959: sessions 253, articles 594368, financial 1541, valid z 42, scans dropped 0
1960: sessions 252, articles 584440, financial 1921, valid z 248, scans dropped 0
1961: sessions 250, articles 570587, financial 1987, valid z 245, scans dropped 0
1962: sessions 252, articles 570606, financial 2319, valid z 251, scans dropped 0
1963: sessions 251, articles 553445, financial 2121, valid z 249, scans dropped 0
sessions in span 7606 | Saturday sessions 685
gate rows 7238, 1936-05-19 .. 1963-12-30; z SD 1.028, acf1 +0.117
placebo rows min 7028 max 7097
weekly rows 1372 | cell 8 rows (W123 floor) 0
```
