# Card dk-bspec-1: which feature of B's spectrum makes the DK t oversized on W73's design

Lane `dk-bspec-1` (2026-12-03, UTC; DEEPER methods lane, simulation, descriptive). Follow-up of
common-dose-size-1 (#317): "why the DK t is oversized for B-spectrum doses but not AR(1)".
Methodology study: no strategy, no gate, **no verdict or count change, nothing adopted**.
**Card written and pushed before any number of this lane is computed.** Known before the card:
common-dose-size-1's rates (t >= 2 one-sided 9.8% S, 11.8% IAAFT, 5.2% AR(1) 0.960, 4.3% AR(1)
0.915; |t| >= 2 18.8 / 21.3 / 9.6 / 9.5%), B's acf1 +0.960 and acf12 +0.342.

## Question

On W73's rows (21 French markets' USD log excess over m+1..m+12, own 12/36-month controls,
market dummies, DK t by month with 18 lags, 9,691 rows, 482 dose months 1984-05..2024-10), a
null dose with B's own spectrum gives |t| >= 2 about twice as often as an AR(1) with B's lag-1
acf. Which feature of B's dose carries that gap: (a) its short-lag shape beyond AR(1) (AR(2)
matched to B's first two acf lags), (b) its smooth spectrum out to two years (AR(24) matched to
B's first 24 acf lags), (c) its exact sample periodogram (a few spikes at low frequencies),
(d) low-frequency power alone (periods >= 60 months), (e) long memory (fractional d), (f) a
near-unit root (AR(1) 0.99), or (g) the bounded, rank-remapped marginal (S vs Gaussian)? And is
the excess a dose x outcome interaction (gone with an iid outcome) or a property of the dose
alone?

Not redone: common-dose-size-1 (full rule, shifted/IAAFT/S components, nested S, 1,000 draws);
dk-smallt-1 (fixed-b, wild bootstrap; iid floor on JST designs); panel-dk-size-1 (relative
doses). Only the DK t of the dose at the real alignment (k = 0) is studied here.

## Data and code

No new download (W73's cached ALFRED vintages and French returns). Code
`research/lib/dkbspec1.py` (imports `commondosesize1`'s `design`, `bt`, `ar1` and `wide45`;
nothing copied), offline tests `tests/test_dkbspec1.py`. Reproduction check before any draw:
the batched fit on the real B gives W73's b +21.06, t +3.42 (W73's published number).

## Cells (each null dose replaces B on the 486-month filled grid, fitted on B's 482 months)

Real outcome (W73's, unchanged):

- **S**: `wide45.s_doses` (rank-remapped shared-phase surrogate of B; reference, as #317).
- **G**: Gaussian phase-randomised surrogate: B's FFT amplitudes on the filled grid (mean
  removed), independent uniform phases, no rank remap. B's exact periodogram, Gaussian marginal.
- **A1**: AR(1), phi = B's acf1 (0.960; reference, as #317).
- **A2**: AR(2), Yule-Walker on B's acf lags 1-2.
- **A24**: AR(24), Yule-Walker on B's acf lags 1-24 (smooth spectrum matched to two years).
- **GL**: G restricted to Fourier bins j = 1..8 of 486 (periods >= 60.75 months), other bins 0.
- **GH**: G with bins j = 1..8 set to 0 (B's spectrum without its low-frequency part).
- **FD**: ARFIMA(0, d, 0), d = GPH log-periodogram estimate of B on the filled grid
  (bins 1..floor(486^0.5) = 22), capped at 0.49; simulated by the truncated MA(inf) on a
  2,000-month burn-in.
- **U**: AR(1), phi 0.99 (a near-unit root, more persistent than B at every lag).

iid outcome (control): cells **S, G, A1, A24** with the outcome replaced by iid N(0, 1) per row
(a new outcome per draw), same rows, controls, dummies and DK 18.

**Draws and seeds:** 10,000 draws per cell (cheap: one batched fit per draw). Seeds fixed in the
code before the first run: dose seed 7900 + cell index, iid-outcome seed 7950 + cell index.
**MC SE** of a rate at 10,000 draws: 0.21 points at 4.6%, 0.30 at 10%, 0.40 at 20%.

## Reported (fixed now)

Per cell: P(|t| >= 2), P(t >= 2 and b > 0) (favoured side), P(t <= -2), with MC SE; the 95%
quantile of |t|; r0 = corr(dose, B) SD; for S also leak-free (|r0| <= 0.10) rates. Per dose
model: acf at lags 1, 2, 12, 24, 36, 60 (theoretical or mean over draws) beside B's. Descriptive
diagnostic: effective number of frequencies nu = (sum_j f_D(j) I_U(j))^2 / sum_j (f_D(j)
I_U(j))^2 over Fourier bins j of the 486 grid, f_D the cell's expected dose spectrum (sample
periodogram of B for S/G/GL/GH, the model spectrum otherwise), I_U the periodogram of the real
outcome's monthly sum of residualised y (months without rows 0).

## Reading rule (fixed now; descriptive, no rule adopted)

- Nominal (normal t): two-sided 4.55%, one-sided 2.28%. A cell is **oversized** if its
  |t| >= 2 rate is above 6.5% (nominal + 9 MC SE at 10,000; a practical line, not a test).
- Precondition: G must reproduce the oversize (|t| >= 2 >= 15%). If G is not oversized but S is,
  the marginal / rank remap carries it and the gap reading below uses S as the reference.
- **Gap closure** on |t| >= 2, real outcome: g(cell) = (r_cell - r_A1) / (r_ref - r_A1), ref = G.
  g >= 0.67: the feature "carries most of the gap"; 0.33-0.67 "part"; < 0.33 "little". SE of g
  by bootstrap over draws; if g +- 2 SE straddles a cut-off the record says so.
  Features: A2 -> short-lag shape; A24 -> smooth spectrum to lag 24; G vs A24 -> the exact
  periodogram beyond a smooth fit; GL / GH -> low-frequency power (GL g >= 0.67 and GH g < 0.33:
  "low-frequency power carries it"); FD -> long memory; U -> near-unit root.
- S vs G differ by more than 2 SE (difference of two rates) -> the marginal matters.
- iid control: all four iid-outcome cells <= 6.5% and within 2 SE of each other -> "the excess
  is a dose x outcome interaction, not a property of the dose alone"; otherwise named.

## Guess (before any number)

G about as oversized as S (|t| >= 2 15-22%); A2 near A1 (little); A24 partway (part); GL most
of the gap and GH little (low-frequency power carries it); FD part; U between A1 and G; iid
outcome cells all 4.5-6% (interaction). nu for G and S well below A1's.
