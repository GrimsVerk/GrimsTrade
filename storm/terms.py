"""Terms of the one locked test, fixed on 23 December 2026 before any of its days was looked at.

100 whole days, 1 December 2026 to 10 March 2027. Nothing is scored before all 100 days exist.
Main number: the gain over the strongest rival, averaged with equal weight over Bitcoin and Ethereum, one hour and 24 hours. In each of the four the strongest
rival is the one with the lowest average score over the 100 days, chosen afterwards, which works against our model. The 90% range redraws blocks of 3 days, the
same days for all four. It passes if the whole range lies above zero. Everything else that is printed is a side result.
The project's goal of a 5% gain is reported as missed whatever happens here: practice shows about 0.2%."""

FIRST, LAST, CUT = "2026-12-01", "2027-03-10", "2026-12-01"
MAIN = ("BTC", "ETH")
SIDE = ("SOL", "XRP", "XAU", "SPY", "NVDA", "TSLA", "AAPL", "GOOGL", "CL")
RIVALS = ("sample", "fixed", "ewma", "har", "har2")  # every one is required for every asset; a missing one stops the test
EVERY = {"1h": 60, "24h": 120}  # minutes between start times (jittered)
