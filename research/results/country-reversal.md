# W64 `country-reversal` (wide-37): results

Run 2026-12-02 20:08 UTC, `research/lib/wide37.py`, card `research/cards/wide-37.md`. JST R6 (CC BY-NC-SA 4.0), returns 1880-1977 only. Statistics only.

Rows 1056 market-years, 74 outcome years (1884-1977), 16 markets. Dose SD 0.267 log points (4-year relative return).

## Gate

| Condition | Value | Holds |
|---|---|---|
| 1. b < 0 and t <= -2 | b -0.014, t -0.54 | no |
| 2. t at or below the 5th percentile of 1000 permutations | percentile 59.3% | no |
| 3. book Sharpe > 0 and z >= 1.645 | Sharpe -0.10, z -0.95 | no |

**Verdict: FAIL.**

## Permutation null (seed 3764)

Rows per draw: median 531 (min 381, max 690); the war years scatter, so permuted panels lose rows.

- b: null mean -0.022, 5% -0.074; real b at percentile 58.7%
- t: null mean -0.84, SD 1.16, 5% -2.84; share of null t <= -2: 15.2%
- book mean: null mean -0.0042, 95% +0.0244; real -0.0098 at percentile 35.9%

## Book (terciles, local excess returns)

74 book years; mean -0.0098 log points a year, SD 0.0975, Sharpe -0.10, block-bootstrap SE 0.0103, z -0.95; worst year -0.409 (1973); positive in 39% of years; turnover 0.32 of names a year.

## Shown cells

| Cell | rows | b | t | perm. pct of t | book mean | Sharpe | z |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Gate (1884-1977)** | 1056 | -0.014 | -0.54 | 59.3% | -0.0098 | -0.10 | -0.95 |
| Outcome years 1884-1913 | 392 | -0.043 | -0.78 | 70.3% | -0.0127 | -0.17 | -1.01 |
| Outcome years 1923-1938 | 236 | -0.050 | -1.44 | 64.2% | +0.0009 | +0.01 | +0.04 |
| Outcome years 1950-1977 | 428 | -0.025 | -0.55 | 78.2% | -0.0130 | -0.11 | -0.68 |
| Without 1884-1899 | 876 | -0.009 | -0.33 | - | -0.0152 | -0.15 | -1.21 |
| No market dummies | 1056 | +0.004 | +0.15 | 45.7% | -0.0098 | -0.10 | -0.95 |
| 3-year dose (s-3..s-1) | 1095 | -0.030 | -1.01 | - | -0.0047 | -0.04 | -0.45 |
| 5-year dose (s-5..s-1) | 1008 | -0.037 | -1.51 | - | +0.0018 | +0.02 | +0.16 |
| Skip last year (s-5..s-2) | 1008 | -0.065 | -2.80 | - | +0.0191 | +0.19 | +1.67 |
| Years 3-5 back (s-5..s-3, #277's L4) | 1008 | -0.022 | -0.75 | - | +0.0025 | +0.03 | +0.21 |
| USD returns | 1068 | -0.017 | -0.70 | - | -0.0061 | -0.05 | -0.48 |
| Quintile book (bottom vs top fifth) | 1056 | -0.014 | -0.54 | - | +0.0061 | +0.04 | +0.42 |

Fama-MacBeth (yearly slopes, NW 2): mean slope +0.016, t +0.67.

Book by year (B, log points):

1884:-0.082 1885:+0.037 1886:+0.019 1887:-0.025 1888:-0.029 1889:+0.042 1890:+0.074 1891:-0.008 1892:+0.094 1893:-0.029 1894:-0.044 1895:-0.035 1896:-0.123 1897:+0.110 1898:+0.146 1899:+0.010 1900:-0.121 1901:-0.069 1902:+0.022 1903:-0.010 1904:-0.072 1905:-0.088 1906:-0.113 1907:+0.102 1908:+0.107 1909:-0.082 1910:-0.033 1911:-0.078 1912:-0.089 1913:-0.015 1923:-0.111 1924:+0.007 1925:-0.009 1926:+0.013 1927:-0.238 1928:-0.031 1929:+0.048 1930:+0.076 1931:+0.234 1932:-0.024 1933:-0.076 1934:-0.079 1935:+0.092 1936:+0.003 1937:+0.061 1938:+0.049 1950:-0.072 1951:+0.082 1952:+0.077 1953:-0.023 1954:-0.002 1955:+0.051 1956:-0.022 1957:-0.030 1958:-0.022 1959:-0.123 1960:-0.121 1961:+0.001 1962:+0.095 1963:+0.061 1964:-0.012 1965:-0.028 1966:-0.038 1967:+0.113 1968:-0.044 1969:+0.044 1970:-0.005 1971:-0.009 1972:-0.141 1973:-0.409 1974:-0.064 1975:+0.311 1976:-0.025 1977:-0.010

## Post hoc (not carded; run 20:10 UTC after the gate's result)

`wide37.py posthoc`: the skip-last-year cell (dose s-5 .. s-2) against its own permutation null
(same seed, 1,000 draws):

skip-last-year: b -0.065 (null mean -0.017, pct 5.8%), t -2.80 (null mean -0.64, 5% -2.54, pct 2.7%); book mean +0.0191 (null mean -0.0049, pct of the real mean 92.5%)
  1884-1913: t -2.25, book mean +0.0116, Sharpe +0.15
  1923-1938: t -1.38, book mean +0.0122, Sharpe +0.09
  1950-1977: t -3.13, book mean +0.0310, Sharpe +0.31

Chosen after seeing five dose forms; not a test.
