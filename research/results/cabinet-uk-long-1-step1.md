# cabinet-uk-long-1 step 1: event dose and dose-only power (no outcome read)

Bar 0.10 / 150 mechanisms, z 3.209. Code `research/lib/cabinetuklong1.py`. Synthetic outcomes only; the Bank of England workbook was not opened. Event dates: English Wikipedia (CC BY-SA 4.0) list and parliament pages, revision ids in the code.

## Changes of Prime Minister and the rule (card rule 1, amendment A)

| Appointment | New head | Outgoing died in office | Class |
|---|---|---|---|
| 1717-04-12 | Stanhope |  | event |
| 1718-03-21 | Sunderland |  | event |
| 1721-04-03 | Walpole |  | event |
| 1742-02-16 | Wilmington |  | election |
| 1743-08-27 | Pelham | yes | event |
| 1754-03-16 | Newcastle | yes | event |
| 1756-11-16 | Devonshire |  | event |
| 1757-06-29 | Newcastle |  | event |
| 1762-05-26 | Bute |  | event |
| 1763-04-16 | Grenville |  | event |
| 1765-07-13 | Rockingham |  | event |
| 1766-07-30 | Chatham |  | event |
| 1768-10-14 | Grafton |  | event |
| 1770-01-28 | North |  | event |
| 1782-03-27 | Rockingham |  | event |
| 1782-07-04 | Shelburne | yes | event |
| 1783-04-02 | Portland |  | event |
| 1783-12-19 | Pitt the Younger |  | event |
| 1801-03-17 | Addington |  | event |
| 1804-05-10 | Pitt the Younger |  | event |
| 1806-02-11 | Grenville | yes | event |
| 1807-03-31 | Portland |  | event |
| 1809-10-04 | Perceval |  | event |
| 1812-06-08 | Liverpool | yes | event |
| 1827-04-12 | Canning |  | event |
| 1827-08-31 | Goderich | yes | event |
| 1828-01-22 | Wellington |  | event |
| 1830-11-22 | Grey |  | election |
| 1834-07-16 | Melbourne |  | event |
| 1834-11-17 | Wellington |  | event |
| 1834-12-10 | Peel |  | event |
| 1835-04-18 | Melbourne |  | election |
| 1841-08-30 | Peel |  | election |
| 1846-06-30 | Russell |  | event |
| 1852-02-23 | Derby |  | event |
| 1852-12-19 | Aberdeen |  | election |
| 1855-02-06 | Palmerston |  | event |
| 1858-02-20 | Derby |  | event |
| 1859-06-12 | Palmerston |  | election |
| 1865-10-29 | Russell | yes | event |
| 1866-06-28 | Derby |  | event |
| 1868-02-27 | Disraeli |  | event |
| 1868-12-03 | Gladstone |  | election |
| 1874-02-20 | Disraeli |  | election |
| 1880-04-23 | Gladstone |  | election |
| 1885-06-23 | Salisbury |  | event |
| 1886-02-01 | Gladstone |  | election |
| 1886-07-25 | Salisbury |  | election |
| 1892-08-15 | Gladstone |  | election |
| 1894-03-05 | Rosebery |  | event |
| 1895-06-25 | Salisbury |  | event |
| 1902-07-12 | Balfour |  | event |
| 1905-12-05 | Campbell-Bannerman |  | event |
| 1908-04-08 | Asquith |  | event |
| 1916-12-06 | Lloyd George |  | event |
| 1951-10-26 | Churchill |  | election |
| 1955-04-06 | Eden |  | event |
| 1957-01-10 | Macmillan |  | event |
| 1963-10-19 | Douglas-Home |  | event |
| 1964-10-16 | Wilson |  | election |
| 1970-06-19 | Heath |  | election |
| 1974-03-04 | Wilson |  | election |

## Dose properties on the untouched leg (outcome months 1721-01 .. 1920-12, 1960-01 .. 1975-12)

- Rows 2592 (216.0 years); events 42 in 42 event months (changes at a general election in the leg's dose span: 15).
- Position P (event months among t-7 .. t-2): rows with P > 0 240 (9.3%), mean 0.097, SD 0.313, max 3; acf1 0.834, acf3 0.531, acf6 0.073, acf12 0.060. Rows in the stale span (before 1825-04): 1251.

| Era (outcome months) | Rows | Event months (dose) | Rows with P > 0 | Mean P |
|---|---:|---:|---:|---:|
| 1721-1811 (three shares) | 1082 | 20 | 118 | 0.111 |
| 1811-1825 (GRS, smoothed) | 169 | 1 | 6 | 0.036 |
| 1825-1920 | 1149 | 20 | 110 | 0.104 |
| 1960-1975 | 192 | 1 | 6 | 0.031 |

## Power at a pooled (per-year) IR, against each design's own null critical value

Reading (i): mean t / sqrt(years); reading (ii): direct annualised Sharpe of the implied position. Power in %: at z / at the own critical value.

| Design | Cell | Years | Rows | Own crit (null draws) | pooled / per-market (i) | (ii) | IR 0.15 (i) | (ii) | **IR 0.30 (i)** | **(ii)** | IR 0.50 (i) | (ii) | analytic IR 0.30 at crit |
|---|---|---:|---:|---|---:|---:|---|---|---|---|---|---|---:|
| guard | Gaussian | 216.0 | 2592 | 3.465 (100,000) | 1.041 | 0.944 | 17.3 / 12.6 | 23.1 / 16.7 | 85.0 / 78.7 | 92.5 / 88.3 | 100.0 / 100.0 | 100.0 / 100.0 | 82.7 |
| guard | t(4) | 216.0 | 2592 | 3.446 (100,000) | 1.040 | 0.954 | 18.2 / 13.4 | 23.2 / 17.4 | 84.8 / 79.7 | 91.3 / 87.5 | 99.9 / 99.9 | 100.0 / 100.0 | 83.2 |
| guard | slow20 | 216.0 | 2592 | 3.744 (100,000) | 0.794 | 0.925 | 17.9 / 8.8 | 12.1 / 5.9 | 81.4 / 66.5 | 65.0 / 46.8 | 99.9 / 99.6 | 99.4 / 97.5 | 74.7 |
| guard | stale | 216.0 | 2592 | 3.491 (100,000) | 0.831 | 0.959 | 17.4 / 11.7 | 11.5 / 6.8 | 84.5 / 77.1 | 69.3 / 60.9 | 100.0 / 100.0 | 99.6 / 99.2 | 82.1 |
| from 1825-04 (shown) | Gaussian | 111.8 | 1341 | 3.754 (20,000) | 1.088 | 0.932 | 7.8 / 3.6 | 11.6 / 5.7 | 45.2 / 28.5 | 62.6 / 44.4 | 94.4 / 87.4 | 98.8 / 96.1 | 28.0 |
| strict leg (shown) | Gaussian | 212.1 | 2545 | 3.500 (20,000) | 1.040 | 0.945 | 17.1 / 11.3 | 22.0 / 15.7 | 84.4 / 76.4 | 92.2 / 86.6 | 100.0 / 100.0 | 100.0 / 100.0 | 80.7 |

## Step-1 stop rule (card)

- Guard figure: lowest power at pooled IR 0.30 over the four cells and both readings, untouched leg, own critical value: **46.8%**.
- Earlier best (power-floor-1, W41 / W41n lower readings): 10.5%; twice: 21.0%.
- Needs >= 70% and >= twice the earlier best: **STOP at step 1**.
