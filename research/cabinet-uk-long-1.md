# cabinet-uk-long-1 (step 1; STOP): on the untouched leg 1721-1920 plus 1960-1975 the re-test guard fails, 46.8% at pooled IR 0.30 (slow-noise cell, direct-Sharpe reading) against 70% needed; 78.7-88.3% on independent noise; no outcome read, no gate

Lane `cabinet-uk-long-1` (DEEPER, lead 4), 2026-12-15 (UTC). Branch `cabinet-uk-long-1` from
`main` ae08b6db, PR #607. Card [`cards/cabinet-uk-long-1.md`](cards/cabinet-uk-long-1.md), pushed
d223ae27 (16:11:42 UTC) before the event list was fetched and before any number; amendment A
932247f9 (16:14:15 UTC) after the list pages were read and before any count or power figure.
**Step 1 only: no share return, no short rate and no statistic involving the outcome was read or
computed; the Bank of England workbook was not opened.** No gate ran; no gate id was reserved.
Counts unchanged (150 mechanisms, 30 tested, 132 gates, ten kill-only passes; bar 0.10 / 150 =
0.000667, z 3.209). Code `research/lib/cabinetuklong1.py` (run under `p8audit.py`; reuses
`shortrateuklong1.guard_power` and `powercalib1.design_power`); tests
`tests/test_cabinetuklong1.py` (7, offline, synthetic); numbers
[`results/cabinet-uk-long-1-step1.md`](results/cabinet-uk-long-1-step1.md) / `.json`. 3 worker
processes, about 45 seconds of wall time. Source: `longdata-hunt-1` (#596) rank 2.

## In plain words

- **The idea (W41's):** when a UK government changes between elections, political uncertainty
  rises and holders of shares earn a premium in the following months. Predicted: UK share excess
  returns over the short rate are higher over the six months after such a change (b > 0). A
  re-test of `cabinet-collapse` on years no own gate has used: 1721-1920 and 1960-1975.
- **The event rule** (card, from the constitutional practice for a ministry beaten at the polls:
  before 1868 it met the new parliament and fell at its opening, from 1868 it resigned before the
  parliament met): a change of Prime Minister counts **unless** the new head was appointed between
  a general election's first polling day and 90 days after the new parliament first met (a death
  in office always counts). Before 1832 ministries were made and unmade between elections, so
  almost every change counts; the rule needs no separate pre-1832 clause.
- **Events: 42** in the leg's dose span (41 in 1721-1920, one in 1960-1975: Douglas-Home 1963);
  15 changes there are "at a general election" (1742, 1830, 1835, 1841, Dec 1852, 1859, Dec 1868,
  1874, 1880, Feb and Jul 1886, 1892, 1964, 1970, 1974). No month holds two events. Holding six
  months after a one-month skip, the position is non-zero in 240 of 2,592 months (9.3%).
- **The stale index (1721-1825) was included**, with a one-month skip, Newey-West 12 lags and a
  fourth noise cell (lag-1 autocorrelation 0.50 on those 1,251 rows), as the card fixed.
- **Power at a pooled IR of 0.30:** 78.7-88.3% on independent noise (Gaussian, t(4); both
  readings), 77.1% / 60.9% in the stale cell, **66.5% / 46.8% in the slow20 cell** (mean-t /
  direct-Sharpe). Guard = the lowest = **46.8% < 70%: STOP at step 1.** The slow cell also
  widens this sparse design's null (own critical value 3.74 against 3.47 on Gaussian noise).
  Its mean-t reading is seed-sensitive (66.5% with the card's seeds, 74.3% with another seed in
  the review of #607, through `guard_power`'s 500-draw ratio probe), so no claim rests on it; the
  guard figure holds under both seeds (46.8% and 46.1%).
- An event dose did **not** avoid the slow-noise collapse: holding each event for six months makes
  the position persistent (acf1 0.83), close to #586's dose (0.83) and below #604's (0.94); the
  guard figure lands a little higher (46.8% against 40.4% and 38.5%), not near 70%.
- Without the stale years (from 1825-04; 111.8 years) the Gaussian cell alone gives 28.5% /
  44.4%, as `longdata-hunt-1` expected (analytic 0.48 / 0.41).

## Event list: sources, robots, terms (read 2026-12-15)

- **robots.txt** of `en.wikipedia.org` (a real robots file, 28,275 bytes, sha256
  `48b98d80...cbd678f`): no AI or Claude agent named; `User-agent: *` disallows `/w/`, `/api/`,
  `/trap/`, `/wiki/Special:` and similar, and "Friendly, low-speed bots are welcome viewing article
  pages, but not dynamically-generated pages please." `foundation.wikimedia.org` the same.
- **Wikimedia Terms of Use** (`foundation.wikimedia.org/wiki/Policy:Terms_of_Use`, sha256
  `1b4b2344...d8902`): text under CC BY-SA 4.0 (and GFDL); forbidden are automated uses "that are
  abusive or disruptive of the services" and "an undue burden". Our use: 16 article pages read
  on en.wikipedia.org (15 give a date the code uses), the Terms page and two robots files, one
  request each,
  at least five seconds apart, a plain research User-Agent naming the project's public repository.
- **Pages read** (English Wikipedia, CC BY-SA 4.0, cached with a sha256 manifest under
  `<cache_root>/cabinet-uk-long-1/wikipedia/2026-12-15/`, never committed; only dates, historical
  facts, are used): "List of prime ministers of the United Kingdom" (revision 1391524146); "First
  Lord of the Treasury" (1386448621); "List of parliaments of Great Britain" (1314025862); "List of
  parliaments of the United Kingdom" (1367006250); "List of United Kingdom general elections"
  (1379240486). Amendment A (the list pages give no first-meeting dates and no polling days before
  1802): ten parliament articles, which redirect to the election's MPs list or the election
  article ("9th / 12th / 13th Parliament of Great Britain", "3rd / 8th / 9th / 12th / 16th / 17th /
  19th Parliament of the United Kingdom"); the 19th redirected to the 1865 election article,
  which has no meeting date (that page, "1865 United Kingdom general election", revision
  1389427001, cached under the 19th Parliament's title and listed in `SOURCES`, gives no date the
  code uses), so the "List of MPs elected in the 1865 United Kingdom general election" page
  (1363693838) was read for it (the parliament's own infobox; a one-page extension
  of amendment A's fallback, which named the election article, recorded here). For 1806 and 1835
  the date is the one the parliament was "summoned to meet" (the pages' wording).
- `check_sources()` re-reads the cached pages before every run: each revision id, each of the 62
  appointment dates, each UK first polling day and each first-meeting date used must appear on the
  page it came from (all found).

## The changes near a general election (rule 1 and amendment A)

Only changes in an election year or the year after can be at an election. Decided as follows:

| Appointment | New head | Election | First polling day | First met | Class |
|---|---|---|---|---|---|
| 1742-02-16 | Wilmington | 1741 | (GB, not needed) | 1741-12-01 | at election (77 days after) |
| 1754-03-16 | Newcastle | 1754 | (GB) | - | event (Pelham died in office) |
| 1762-05-26 | Bute | 1761 | (GB) | 1761-05-19 | event (a year after) |
| 1768-10-14 | Grafton | 1768 | (GB) | 1768-05-10 | event (157 days after) |
| 1806-02-11 | Grenville | 1806 | 1806-10-29 | - | event (before polling; Pitt died) |
| 1807-03-31 | Portland | 1806 / 1807 | 1806-10-29 / 1807-05-04 | 1806-12-13 | event (108 days after; before 1807 polling) |
| 1812-06-08 | Liverpool | 1812 | 1812-10-05 | - | event (before polling; Perceval killed) |
| 1827-04-12 | Canning | 1826 | 1826-06-07 | 1826-11-14 | event (149 days after) |
| 1827-08-31 | Goderich | 1826 | 1826-06-07 | 1826-11-14 | event (Canning died) |
| 1830-11-22 | Grey | 1830 | 1830-07-29 | 1830-10-26 | at election (27 days after) |
| 1835-04-18 | Melbourne | 1835 | 1835-01-06 | 1835-02-19 | at election (58 days after) |
| 1841-08-30 | Peel | 1841 | 1841-06-29 | - | at election (62 days after polling began) |
| 1852-02-23 | Derby | 1852 | 1852-07-07 | - | event (before polling) |
| 1852-12-19 | Aberdeen | 1852 | 1852-07-07 | 1852-11-04 | at election (45 days after) |
| 1858-02-20 | Derby | 1857 | 1857-03-27 | 1857-04-30 | event (296 days after) |
| 1859-06-12 | Palmerston | 1859 | 1859-04-28 | - | at election |
| 1865-10-29 | Russell | 1865 | 1865-07-11 | 1866-02-01 | event (Palmerston died) |
| 1866-06-28 | Derby | 1865 | 1865-07-11 | 1866-02-01 | event (147 days after) |
| 1868-12-03, 1874-02-20, 1880-04-23, 1886-02-01, 1886-07-25, 1892-08-15 | Gladstone, Disraeli, Gladstone, Gladstone, Salisbury, Gladstone | same year (1886-02: 1885) | list | - | at election (within 90 days of polling) |
| 1895-06-25 | Salisbury | 1895 | 1895-07-13 | - | event (before polling) |
| 1951-10-26, 1964-10-16, 1970-06-19, 1974-03-04 | Churchill, Wilson, Heath, Wilson | same | list | - | at election (dose months for calendars or outside rows) |
| 1955-04-06 | Eden | 1955 | 1955-05-26 | - | event (before polling; calendars only) |

**Which first-meeting date** (review of #607): for 1826 and 1830 the pages say the parliament
"assembled 25 July 1826 (prorogued until 14 November)" and "assembled 14 September 1830 (but
prorogued to 26 October)"; the code uses the date after the prorogation (14 November 1826, 26
October 1830, the first session's start in the infobox). No class changes with the earlier date:
Canning 1827 is out either way (149 or 261 days), Grey 1830 in either way (27 or 69 days). 1761
uses the 19 May 1761 first session, 1806 and 1835 the "summoned to meet" date. The one case that
depends on the convention is Wilmington 1742 (77 days after 1 December 1741, the only date on its
page): one event of 42 either way; STOP is unaffected.

Nearest the 90-day edge: 1807 Portland (108 days, event) and 1742 Wilmington (77 days, at
election); a 60-day window would have made 1742 an event and left 1835 (58) at election. Fixed
on the card before the list was read; nothing was re-classified. Every other change in 1721-1920
lies more than a year after its parliament's election and before the next one (events).

**The 42 event months in the leg's dose span** (month of appointment): 1721-04, 1743-08,
1754-03, 1756-11, 1757-06, 1762-05, 1763-04, 1765-07, 1766-07, 1768-10, 1770-01, 1782-03,
1782-07, 1783-04, 1783-12, 1801-03, 1804-05, 1806-02, 1807-03, 1809-10, 1812-06, 1827-04,
1827-08, 1828-01, 1834-07, 1834-11, 1834-12, 1846-06, 1852-02, 1855-02, 1858-02, 1865-10,
1866-06, 1868-02, 1885-06, 1894-03, 1895-06, 1902-07, 1905-12, 1908-04, 1916-12, 1963-10.
(Dose months outside the leg, for the placebo calendars only: 1717-04, 1718-03, 1955-04,
1957-01.)

## The dose (properties only)

Position P(t) = number of event months among t-7 .. t-2 (held months m+2 .. m+7), on outcome
months 1721-01 .. 1920-12 and 1960-01 .. 1975-12: **2,592 rows, 216.0 years**; P > 0 in 240 rows
(9.3%); mean 0.097, SD 0.313, max 3; acf1 0.834, acf3 0.531, acf6 0.073, acf12 0.060.

| Era (outcome months) | Rows | Event months | Rows with P > 0 |
|---|---:|---:|---:|
| 1721-1811 (Neal's three shares) | 1,082 | 20 | 118 |
| 1811-1825 (Gayer-Rostow-Schwartz, smoothed) | 169 | 1 | 6 |
| 1825-1920 (Acheson et al. on) | 1,149 | 20 | 110 |
| 1960-1975 | 192 | 1 | 6 |

About half the events (20 of 42) and of the non-zero rows (118 of 240) sit in the three-share
years; 1960-1975 adds one event.

## Power (synthetic outcomes; `powercalib1.design_power` on the true position grid)

Pooled per-year IR (R1); reading (i) mean t / sqrt(years), reading (ii) direct annualised Sharpe
of the implied position; power at the design's own null critical value (100,000 null draws for
the guard cells, 20,000 for the shown cells); 2,000 draws per power cell. Power in %.

| Design | Cell | Years | Own crit | IR 0.15 (i) / (ii) | **IR 0.30 (i)** | **IR 0.30 (ii)** | IR 0.50 (i) / (ii) | analytic 0.30 |
|---|---|---:|---:|---|---:|---:|---|---:|
| **untouched leg (guard)** | Gaussian | 216.0 | 3.465 | 12.6 / 16.7 | 78.7 | 88.3 | 100.0 / 100.0 | 82.7 |
| untouched leg (guard) | t(4) | 216.0 | 3.446 | 13.4 / 17.4 | 79.7 | 87.5 | 99.9 / 100.0 | 83.2 |
| untouched leg (guard) | **slow20** | 216.0 | 3.744 | 8.8 / 5.9 | 66.5 | **46.8** | 99.6 / 97.5 | 74.7 |
| untouched leg (guard) | stale (1721-1825 rows) | 216.0 | 3.491 | 11.7 / 6.8 | 77.1 | 60.9 | 100.0 / 99.2 | 82.1 |
| from 1825-04 (shown) | Gaussian | 111.8 | 3.754 | 3.6 / 5.7 | 28.5 | 44.4 | 87.4 / 96.1 | 28.0 |
| strict leg (shown) | Gaussian | 212.1 | 3.500 | 11.3 / 15.7 | 76.4 | 86.6 | 100.0 / 100.0 | 80.7 |

- On independent noise the direct-Sharpe reading is the higher one: for the same plant the
  position's direct Sharpe is a little below the mean-t yardstick (ratios 0.944 and 1.041 of the
  per-market IR), so a direct Sharpe of 0.30 needs a larger plant (mean t 4.84 against 4.39).
  With slow or stale noise the order flips (ratios 0.925 / 0.794 in slow20, 0.959 / 0.831 stale):
  the implied position's monthly returns are autocorrelated over the six holding months, the
  sqrt(12)-annualised Sharpe overstates what the t can see, and a direct Sharpe of 0.30 carries
  mean t 3.71 (slow20) and 3.82 (stale).
- The slow20 cell also widens the null of this sparse design (3.744 against 3.465). Its mean-t
  reading moves with the seed of the 500-draw ratio probe (66.5% here, 74.3% in the review of
  #607 with seed 9071, 1,000 draws, 20,000 null draws); the direct-Sharpe reading, which sets the
  guard, does not (46.8% / 46.1%).
- Strict leg (the years W41's and W41n's own controls touched, 1918-1920 and 1975-02 .. 1975-12,
  dropped): 2-3 points lower; it never decides.

## Step-1 stop rule (card)

- Guard figure (lowest at pooled IR 0.30 over the four cells and both readings, untouched leg,
  own critical value): **46.8%** (slow20, direct-Sharpe reading).
- Needs at least 70% and at least twice the earlier best (W41 10.5%, W41n 2.7%: 21.0%).
- **Verdict: STOP at step 1.** No outcome read, no gate, no gate id needed; counts unchanged. On
  the independent-noise cells alone the figure would be 78.7%; on the card's stale cell 60.9%;
  using either now would be a post hoc change of the guard cell, as #586 and #604 said for theirs.

## Limits

- The coverage mask assumes the share index and short rate exist in every month 1721-1975 (from
  `insure-1709-1` and `short-rate-uk-long-1`, not from the file); a few missing months (the 1914
  closure) would change nothing here.
- The stale cell models autocorrelation only, not the three-share index's larger and era-varying
  volatility; synthetic outcomes are unit-scale. Era-varying noise would put more weight on the
  quieter eras and, with half the events in the three-share years, likely lower power further.
- The slow20 cell is a stress cell; how slow real monthly UK share noise is was not measured (that
  would read the outcome). The stale cell, nearer the measured autocorrelation, also fails (60.9%).
- Death flags rest on the list pages' left-office dates and the heads' lifespans; only 1754 and
  1865 sit inside a rule-1 year and both are deaths in office on any account.
- Literature on the event rule is `[memory]` (card); the rule was fixed before the list was read.

## Follow-ups

- DEEPER (engine, from the review of #607): `shortrateuklong1.guard_power` sets each reading's
  plant from a 500-draw probe; a larger probe would make the mean-t reading less seed-sensitive.
  The direct-Sharpe reading (also from a 500-draw probe) moved under a point between seeds here.

- DEEPER (lead's call, shared with #586 and #604): the ruling on reading (ii)'s sqrt(12)
  annualisation when the implied position's returns are autocorrelated. Under the present rule,
  monthly designs that hold a position for months fail the slow cell at about 200 years whether
  the dose is a slow index (#586 40.4%, #604 38.5%) or a sparse event (here 46.8%).
- No step 2 is proposed. A one-month holding (W41's reaction-free first month only) would cut
  persistence but is a different horizon from W41's, so it would be a new card, not this one.
