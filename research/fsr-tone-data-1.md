# fsr-tone-data-1: step-1 data check for `fsr-tone-xc` (work in progress)

Lane `fsr-tone-data-1`, 2026-12-09. Kind: WIDER, step 1, new data source. No text measure is
computed and no outcome is read in this lane.

## Plan (fixed and pushed before any host was fetched)

The idea (`research/ideas-hunt-6.md`, rank 1): the tone of a central bank's financial stability
report (FSR) predicts the local stock market over the following weeks. The lead counted it under
W105's mechanism (policy-news drift), so a gate is a re-test of a dead mechanism and needs the
re-test guard (`docs/DECISIONS.md`, 2026-12-09) before any card.

1. **Universe, fixed from JKP coverage only.** JKP country market returns, daily, value-weighted
   (`data-wide-3/jkp/2026-12-08`, structure read under the audit hook: first and last date and the
   number of days per location; no return read). A market is in if its daily series starts on or
   before 2000-12-31, runs to at least 2025-06-30, and has at least 5,000 days. Result: **70
   markets**. Each market's central bank is one host; the euro-area markets also get the euro-area
   central bank's host as a second source (its FSR covers the whole area).
2. **Per host, before any other request**: robots.txt (saved with sha256 under the cache root;
   checked to be the real file, not a redirect or block page), then the host's terms / legal
   notice. Tier by the CoS rules: Tier 1 = robots names Claude or AI agents with a Disallow on
   the paths we need (or all); Tier 2 = generic `User-agent: *` Disallow /, or the host refuses
   scripts (403 / bot check). Tier 1: the owner by hand only. Tier 2: a CoS browser item, no
   agent access. Hosts whose terms forbid automated access: a CoS browser item too.
3. **Archive index pages only**, on hosts that are allowed by robots AND terms: the number of
   FSRs and their publication dates by year. No PDF bulk download; at most two pilot PDFs from one
   allowed host, to check that text extracts (page count and extractable-character count only; no
   word counted).
4. **Dictionary**: the source and licence of the fixed published FSR dictionary (Correa, Garud,
   Londono and Mislang). Dictionary word counts only, no language model (owner's text rule).
5. **Re-test guard**: every earlier gate under W105's mechanism in `research/gate-null.md`, with
   analytic power at IR 0.30 (P = Phi(IR x sqrt(N_eff) / 1.08 - z), z of the current mechanism
   bar) and gate-power's simulated power where an open row gives one; then the planned panel's
   N_eff (reports x markets, capped by years x M_eff; the cross-market correlation c is ASSUMED
   and stated as such) and whether its power is >= 0.70 AND >= twice the best earlier gate.

Hosts whose status is not ruled are named only in a private lane file (the chief-of-staff
private folder); this record uses counts and plain words.
