# fed-record-tone-1 (in progress)

Dry run (pushed before the real run; no b, no t, no dose-outcome number), `uv run python -I research/lib/fedrecord1.py dry`:

```
era | Records | with a unit | tokens per unit min / median / max | end: paragraph, vote, leadin, cap, eof | lead-in fallback | no colon | splits per Record (median)
1967-01..1975-02 (90-day rule) | 107 | 107 | 47 / 187 / 382 | 96, 10, 0, 0, 1 | 0 | 1 | 10
1975-03..1976-03 (45-day rule) | 13 | 12 | 106 / 124 / 309 | 12, 0, 0, 0, 0 | 0 | 1 | 14
1976-04..1981 (after next meeting) | 61 | 61 | 77 / 140 / 600 | 60, 0, 0, 1, 0 | 0 | 0 | 6
1982-1992 (after next meeting) | 88 | 87 | 79 / 159 / 319 | 87, 0, 0, 0, 0 | 3 | 0 | 10
Records without a unit: 2 ['fomcropa19750318.pdf', 'fomcropa19830209.pdf']
meeting Records 269; with a text unit 267; units with H + D = 0: 6 (2 before 1970)
releases 255; with several Records 12 (26 Records); rule-derived Records 3, of which the latest of their release 0
releases whose day 0 is a later session than the printed date: 6
events 252 1967-07-31 .. 1993-02-05; sessions between events min 8 median 24; overlapping window pairs 36
dose SD 0.570, acf1 across events -0.262; tone level acf1 +0.506
family S (k = +21 .. +99) events per calendar: min 170 max 240
family R events per draw: min 252 max 252; shortfall 0
rule (b): out of scope (event rows, one-month outcome, no row after 2009); #272 line: not applicable (cut 2009)
```

Extraction check note: the first check run counted the lead-in line (which ends at the colon, so holds no word of the unit) in the indentation baseline, which cut 56 units at their first sentence (units under 60 tokens). That was a code bug against the card text ("least-indented kept line of the unit"), fixed before any tone; the rule itself was not amended. After the fix 11 of 267 units end at the vote line and 1 at the 600-token cap (4.5%, under the card's 10% amendment trigger): no amendment. Rejoin check: for all 269 Records the joined words and the token stream equal `policycal1.rejoin`'s.
