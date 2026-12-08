# panel-lomo-2: no by the card's rule: W54's trio (HK, ES, IE) carries W53 and W55 but not W56; own carriers W53 Ireland, W55 Hong Kong, W56 Norway + Japan

Lane `panel-lomo-2` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**; next-steps Lane
queue 14(c), the follow-up named by w54-lomo-1, PR #280). No strategy, no backtest, no gate, no
new verdict, no count change, no adoption decision. Card:
[`cards/panel-lomo-2.md`](cards/panel-lomo-2.md) (pushed before any number, 3d5b37e). Code:
`research/lib/panellomo2.py` (pushed before the first run, 267e91a; w54-lomo-1's statistics
re-implemented from main, not stacked on #280), tests `tests/test_panellomo2.py` (5, offline;
the FWL split sums to the OLS slope). Results: [`results/panel-lomo-2.md`](results/panel-lomo-2.md)
(the card's one run, 20:22 UTC). No download (0 bytes): cached P8 vintage and IHPD files and French
returns through `gatenull5.load_real`, `houseval1`, `panelepisodes1.load_w55`, `hhcredit1`
(imported, not edited). All three gates reproduce their records exactly (W53 t -2.71, median
-0.91, SD 1.20, rank 1, 3,114 rows; W56 -2.24, -1.21, 0.77, 11, 2,615; W55 -1.37, -0.74, 0.55,
5, 2,500).

**Question.** w54-lomo-1 (#280) gave W54 `corp-credit`'s band the card's verdict "spread" (its
rank rule could not fire); on the t rule alone, Hong Kong, Spain and Ireland carry it, in the
2000s-2010s. Do the same markets carry the leaning bands of W53
`hh-credit` (k 27-33), W56 `house-value` (k 32-41) and W55 `house-price` (k 24-41)? If yes, a
"drop financial centres" shown cell for panel gates would be proposed.

## Answer in five lines

1. **No, by the card's rule** (W54's trio must carry both W53 and W56). Per gate, the card's
   literal reading: **trio HK + ES + IE carries W53 yes, W56 no, W55 yes; FC (HK + IE) carries
   W53 yes, W56 no, W55 partly.** W53: drop HK + ES + IE moves the band median -2.39 to -0.69,
   past the half-way line -1.65; only 1.5% of the 1,330 three-market drops move it as far. W55:
   -0.83 to -0.03 (4.9%). W56: Hong Kong is not in its 18-market IHPD panel; drop ES + IE: -2.48
   to -2.15, needs -1.85; 22.9% of two-market drops move it further.
2. **Own carriers (card's rule): W53 one market, Ireland; W55 one market, Hong Kong; W56 a few
   markets (2), Norway + Japan.** W53: drop IE alone crosses (-1.37; FWL share 54%, all of it in d
   2010-2024; Hong Kong 5%); the trio moves it further (-0.69), but HK + ES without IE does not
   cross (-2.18; post hoc cell after review). W55: drop HK -0.10 (share 96%). W56: no single drop
   crosses (NO +0.63 of +0.64 needed); NO + JP -1.36; shares JP 35%, IE 33%, NO 23%. W54
   (w54-lomo-1, on the t rule alone): HK 29%, ES 18%, IE 17%, JP 16%. Hong Kong or Ireland leads
   three of the four bands; W56 is the exception (no HK, and IE's 33% share does not survive its
   own drop: -2.22).
3. **Where in time (not one common window).** W53's band sits in d 2010-2024 (dropping those rows
   removes it: band median -0.01; FWL 88%). W55's carrier Hong Kong sits in d 2000-2024 (95 of its
   96 FWL points), but W55's band also goes without the 1980s (drop d 1978-1989: -0.40 against the
   line -0.41; FWL 1978-1989 +49%), the 2000s or the 2010s. W56's band meets the rule without the
   2000s or the 2010s (-1.62 / -1.64), but its carriers Norway + Japan put about half their FWL
   points in d 1990-1999 (28 of 58: JP +15%, NO +13%). Dropping the 1990s deepens W53, W55 and W56
   (as for W54); in the FWL split the 1990s push against W53 (-7%) and W55 (-90%) but add to W56
   (+19%).
4. **These bands are less robust than W54's.** 15-17% of random three-market drops move each band
   at least half-way to its primary reference (family median for W53 and W56, 0 for W55): 1/2/3
   drops W53 4.8% / 11.4% / 17.3%, W56 0.0% / 7.8% / 15.2%, W55 4.8% / 12.4% / 16.6% (W54, post hoc
   in #280: 1.0% of pairs, 3.5% of triples). The share of three-market drops that halve the band
   toward 0 is 6.1% / 1.0% / 16.6% (W53 / W56 / W55). All below the card's 25% "fragile" line.
5. **No "drop financial centres" cell is proposed** (card: only on "yes"). A fixed list would
   fit W53 and W55 (and W54 on the t rule) by hindsight and miss W56. What holds for all four:
   each lean rests on one or two markets, different per gate, so a shown diagnostic that would
   catch them is gate-agnostic (suggestion below), not a named-market drop.

Nothing here changes a verdict: W53 stays killed by R53; W54, W55, W56 stay failed; counts
unchanged. gate-null-5 (lean ordinary, size kept), panel-episodes-1 (Japan 1990-98 carries part
of the medians' lean) and panel-cycle-1 (no slow outcome cycle behind the leans) stand.

## Summary table

| Gate | band | B0 | half-way ref | W54 trio drop: band median (share of same-size drops at least as far) | trio carries | FC drop (HK + IE) | FC carries | own carriers (card's rule) | 1/2/3-drops crossing |
|---|---|---:|---:|---|---|---|---|---|---|
| W53 | k 27-33 | -2.39 | -0.91 (M0) | HK + ES + IE: -0.69 (1.5%) | yes | -1.24 (3.8%) | yes | one market (IE) | 4.8% / 11.4% / 17.3% |
| W56 | k 32-41 | -2.48 | -1.21 (M0) | ES + IE: -2.15 (22.9%) | no | IE: -2.22 (22.2%) | no | a few (2: NO, JP) | 0.0% / 7.8% / 15.2% |
| W55 | k 24-41 | -0.83 | 0 | HK + ES + IE: -0.03 (4.9%) | yes | -0.16 (6.2%) | partly | one market (HK) | 4.8% / 12.4% / 16.6% |

Half-way lines: W53 -1.65, W56 -1.85, W55 -0.41. W55's reference is 0 (its band, -0.83, is not
apart from its family median, -0.74; card).

## Selected cells

| Cell | W53 band median | W56 band median | W55 band median |
|---|---:|---:|---:|
| Base | -2.39 | -2.48 | -0.83 |
| Drop the top single mover | IE -1.37 | NO -1.86 | HK -0.10 |
| Drop HK | -2.48 | (not in panel) | -0.10 |
| Drop IE | -1.37 | -2.22 | -1.00 |
| Drop ES | -2.12 | -2.45 | -0.67 |
| Drop JP | -2.12 | -2.12 | -0.43 |
| Drop NO | -1.77 | -1.86 | -0.97 |
| Drop FI (deepens most) | -2.83 | -3.73 | -0.85 |
| Drop d 1990-1999 | -2.53 | -2.87 | -2.23 |
| Drop d 2000-2009 | -2.47 | -1.62 | -0.41 |
| Drop d 2010-2024 | -0.01 | -1.64 | -0.05 |
| Drop d 1978-1989 | -2.43 | -2.48 | -0.40 |
| Post hoc (after review): drop HK + ES | -2.18 | (no HK) | +0.20 |
| Post hoc (after review): drop ES + IE | -0.80 | -2.15 (card cell) | -0.94 |

The two post hoc rows were computed after the lead's review with `panellomo2.run_cell` (one
command, same rows and dose); they are not in the results file and were not carded. On W53 the
trio's effect needs Ireland: HK + ES without IE does not cross (-2.18 against -1.65), ES + IE does
(-0.80).

Top FWL market x decade shares of the band's summed slope: W53 IE 2010s +54%, NO 2000s +22%, ES
2010s +14%, HK 2010s +13%, JP 2010s +12%; W56 IE 2000s +25%, JP 1990s +15%, NO 2000s +14%, JP
2010s +14%, NO 1990s +13%; W55 HK 2010s +50%, HK 2000s +45%, CA 1980s +25%, JP 2010s +22%.
Finland pushes against the lean in W53 (-12%), W56 (-18%) and W54 (its drop deepens the band
most), mostly through its 1990s rows (W55: -3%).

Beside the question (descriptive, post hoc): dropping a band carrier leaves the **true** t as
strong or stronger (W53 drop IE -2.92; W56 drop IE -2.69, drop ES -2.72, drop NO + JP -3.02; W55
drop HK -1.71, drop HK + JP -2.36), so the markets that set the placebo band are not the ones
behind the true slope. These are market drops chosen after the run: they are not a re-gate, and
no verdict rests on them (W53 is killed by its replication, W55 and W56 failed as recorded).

## Reading

- The common thread is not "financial centres" but a few markets per gate: Ireland's household
  credit in the 2010s (W53), Hong Kong's house prices in the 2000s-2010s (W55), Japan, Ireland and
  Norway's house value to income, about half in the 1990s (W56), Hong Kong, Spain and Ireland's
  corporate credit (W54). **Conjecture, not tested:** these are markets with large, one-off swings
  in a ratio to GDP or to income. **Outside fact, not checked in this lane's data:** Ireland's
  official GDP jumped by about a quarter in 2015 (multinational accounting), which would move any
  Irish ratio to GDP; whether Ireland's weight in W53 and W54 comes from that is not tested here.
  W56's dose is a ratio to income, not to GDP.
- A slow dose 7-10 years earlier lines up, by chance, with a few countries' weak relative returns
  (mostly in the 2000s-2010s, for W56 also the 1990s); with 21 (or 18) markets one or two such alignments are enough to set the shifted
  family's centre. This fits gate-null-5 (an off-centre shifted null is ordinary for slow panel
  doses) and adds where it comes from: it is gate-specific, so no fixed market drop removes it.
- Method suggestion (not adopted; the lead decides): beside a panel gate's shifted family, show
  (a) the band's leave-one-market-out moves and (b) the share of random 3-market drops that
  move the band at least half-way to its primary reference (the family median, or 0 where the
  band is not apart from its family). Both are cheap (this
  lane's three gates: about 3.5 minutes) and gate-agnostic. A named "drop HK, IE, ES" cell is not
  proposed.

## Guess against result

The card guessed: W54's trio carries W53 (30%; **yes by the rule**; Ireland alone also crosses,
and HK + ES without Ireland does not, post hoc), W56 (25%; **no**), both (15%; **no**). One single
market carries a band: W53 35% (**yes, IE**), W56 35% (**no, two: NO + JP**). Bands sit in d
2000-2024 for all gates (50%; **partly**: W53's band sits in the 2010s; W55's carrier Hong Kong
in the 2000s-2010s, but W55's band also goes without the 1980s; W56's band goes without the
2000s or the 2010s, but its carriers Norway + Japan put about half their weight in the 1990s).

## Limits

- One outcome panel (French USD returns, excess over the panel mean); dropping a market drops
  its outcome rows only (the dose stays demeaned and the other markets' outcomes still include it
  in their benchmark), as in w54-lomo-1.
- The bands were chosen after each gate's run; the lane describes them, it does not test them.
- The DK t can be oversized on this panel (panel-cycle-1): band medians are read as relative
  moves, not as significance. The k-market benchmark is an exact enumeration, not a null.
- The named sets came from W54, so on W54 itself they are selected (not repeated here); for
  W53, W55 and W56 they were fixed on the card before any number. Each gate's "own carriers" are
  its own top movers, so the cumulative cells move most by construction; the enumeration shows
  how much more than a random set.
- The FWL split partials controls and dummies on each shift's full sample; shares are exact for
  the band's summed slope, not for the t's.

## Size and data

No download (0 bytes). Runtime about 3.5 minutes for all three gates (W53, W56, W55; 4,205
cells of 41 fits) on cached files; one process.

## Rows in `tries.md`

Three `note` rows (one per gate, the card's run), none counted as a try of a strategy or a gate.

## Next

1. **Do not redo**: leave-one-market/decade-out and the 1/2/3-market drop enumeration on W53,
   W55, W56 (this lane) and W54 (w54-lomo-1).
2. **DEEPER**: the Irish 2015 GDP jump as a dose artefact: rebuild W53's and W54's doses with
   Ireland's ratio to GNI* (or Ireland's credit-to-GDP frozen at its 2014 level of GDP) and see
   whether the Irish share of the bands goes; cached BIS data plus one keyless CSO series.
3. **WIDER**: a gate-agnostic "k-market drop" check of the *true* slope on all past panel gates
   (W51-W59): share of random 1/2/3-market drops that halve the true t, as a robustness column
   (descriptive; it would have flagged W53's pass as resting on few markets or not).
