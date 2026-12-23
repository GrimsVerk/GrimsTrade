# Fund near-copies: what is left, and how to do it on a fresh machine

One job is left: score the 43 US pairs that the first check could not. It needs one more SEC file.
The method and results are in `fund-twins.md`. The Swedish part is closed (`fund-twins-sweden.md`),
Spain is parked.

## When

The SEC posts each quarter's N-PORT file around the last day of that quarter: the listing that
first showed 2026 Q3 was updated on 30 September 2026. So **2026q4 is due around 31 December 2026
or in early January 2027**. Look for "2026 Q4" on www.sec.gov, page "Form N-PORT Data Sets". An
earlier run is of no use. In each waiting pair one fund closes its quarter in August, so its figures
for June 2026 are only in filings made in October.

## Steps

From the root of this repository, on branch `claude/twins`. Choose two empty folders outside it.

```sh
export PYTHONPATH=src DATA=../fund-data SEALED=../fund-sealed
mkdir -p "$DATA" "$SEALED"
uv sync
```

The SEC asks programs to name a contact. Write the owner's line for that, one line of text, to
`$DATA/contact.txt`. It goes to the SEC only and never into this repository.

```sh
uv run python -m fundtwins.pipeline nport --since 2025q2 --data "$DATA" --sealed "$SEALED"
uv run python -m fundtwins.pipeline rr --since 2024 --data "$DATA" --sealed "$SEALED"
uv run python -m fundtwins.pipeline trusts --data "$DATA" --sealed "$SEALED"
uv run python -m fundtwins.later --waiting research/results/fund-twins-waiting.json --data "$DATA" --sealed "$SEALED"
```

The first three took five minutes and 450 MB when tried from empty folders on 2026-12-23, and gave
the same open files as before. They can be stopped and started again. Months after June 2025 go
straight to the sealed folder and are not shown. Check that
`$DATA/nport/2026q4.done` exists before the last command.

**Run the last command once, and keep what it prints.** Only the holder of the sealed folder should
run it. It scores the 43 pairs, their other share classes and the 26 waiting pairs of the rival. No
pair scored before is in its list. Pairs that still lack a month are listed as missing.

If some are still missing, save the output as `second.json` and later add `--before second.json`.
Only names missing in every earlier result are scored then.

**How to read it.** `all checks together`, `counted pairs` is the answer for all 116. The claim
fails when more than one scored pair in ten fails. Six have failed so far, so with all 116 scored,
five more may fail and a sixth fails the claim.

**One difference from the first check.** Fees come from the newest prospectus at the time. A fresh
download holds prospectuses filed since then, so a fee may have changed. That is a true change and
not a fault.

The last command was tried on stand-in months, the year before moved forward, and scored all 43. The
real 2026q4 file does not exist yet, so it has not been tried on that.

## What is kept here

`research/results/fund-twins-waiting.json`: the result of the first check as printed, the frozen rows of the
pairs still to be scored, and the funds that list their months backwards. The code checks its
fingerprint, `8662df51d839eaa3` (first 16 characters of SHA-256), and refuses it if one character differs.

Not kept: the full frozen lists. They came from commit 9e4584c3. The code was repaired after that,
so today's code gives slightly other lists (see `fund-twins.md`).

## To rebuild the verdicts and the page as well

This takes several hours, about 3 GB of disk and up to 3 GB of memory. Leave `--since` out, so that
every file since 2010 is fetched, and add these steps after the first three above:

```sh
uv run python -m fundtwins.pipeline ncen --data "$DATA" --sealed "$SEALED"
uv run python -m fundtwins.pipeline fetch --data "$DATA" --sealed "$SEALED"
uv run python -m fundtwins.pipeline holdings --data "$DATA" --sealed "$SEALED"
uv run python -m fundtwins.site --data "$DATA" --out "$DATA/site"
```

Today's tickers are only labels. Without them the page shows the older ones. To have them, save
www.sec.gov/files/company_tickers_mf.json as `$DATA/raw/tickers_mf.json` before the last step. The
page itself is `src/fundtwins/page/index.html`; it reads `funds.csv` and `meta.json` beside it.

The Swedish files: `uv run python -m fundtwins.sweden_fetch --data "$DATA/europe" --sealed DIR`.

## The 43 pairs

Fees that would be saved, in millions of dollars a year: 706 in all.

| | | |
|---|---|---|
| QQQ to QQQM 176.3 | IWF to VONG 134.1 | IWM to VTWO 75.9 |
| IWD to VONV 74.3 | EWJ to BBJP 46.7 | AGG to BKAG 37.3 |
| RYOCX to QQQM 21.5 | FXNAX to BKAG 15.7 | FNCMX to ONEQ 14.8 |
| JHBCDX to TCHP 13.1 | EWC to BBCA 9.4 | URNQX to QQQM 9.2 |
| DFREX to SCHH 7.6 | IJK to IVOG 6.2 | IJJ to IVOV 6.1 |
| SPISX to SPYM 6.0 | NINDX to SPYM 5.6 | IJS to VIOV 4.8 |
| IJT to VIOG 4.8 | NMSCX to SPSM 4.3 | NMPAX to SPMD 4.1 |
| PNIIX to BKAG 3.4 | VRNIX to SPYM 3.4 | SVSPX to SPYM 2.1 |
| SLYV to VIOV 1.8 | VRTTX to VTI 1.8 | SLYG to VIOG 1.7 |
| GUSA to SPYM 1.7 | DFAR to SCHH 1.6 | PBUS to SPYM 1.4 |
| IWL to MGC 1.4 | MDYV to IVOV 1.2 | MDYG to IVOG 1.1 |
| GSUS to MLRG 1.0 | SAREX to SCHH 0.8 | FITLX to USSG 0.8 |
| ZROZ to GOVZ 0.8 | SWRSX to SCHP 0.5 | GMRIX to VTWO 0.4 |
| BBAG to BKAG 0.4 | NSIDX to VTWO 0.4 | TOK to KOKU 0.3 |
| BBRE to USRT 0.3 |  |  |

To list them from the file:

```sh
python3 -c "import json; print(*json.load(open('research/results/fund-twins-waiting.json'))['first_result']['counted pairs']['missing'], sep='\\n')"
```
