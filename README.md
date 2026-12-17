# nbr-sanad-value

Data and code behind my Seeking Alpha piece on Nabors Industries (NBR), December 2026, "Nabors: The US Rigs Are Priced About Right, And The Saudi Half Comes Cheap". HOLD, 24-month target $78 to $87.

The short version. Nabors owns half of SANAD, its Saudi drilling venture with Aramco, and all the debt sits at Nabors. I wanted to know two things. What the US rigs are worth once you mark them to this month's oil, and what Nabors' half of SANAD is actually worth to someone holding Nabors shares, after the discount rate, the contract rollovers, the wait for payouts and the Dutch tax on the way out. The scripts here rebuild both.

## How to run it

Python 3, standard library only. Nothing to install.

```
python scripts/rig_fit.py
python scripts/sanad_value.py
python scripts/estimates_2027.py
python scripts/fcf_bridge.py
python scripts/peer_crosscheck.py
python scripts/sanad_cash_check.py
```

Run them in that order from any folder. Each script finds the data folder by itself. rig_fit, sanad_value and estimates_2027 write a json into results/, and fcf_bridge reads the estimates file. The .txt files in results/ are what each script printed on my run on 17 December 2026.

## What each script backs up

scripts/common.py holds the shared inputs (share count, the $70.80 close on 16 December, parent net debt) and the two models, the rig fit and the SANAD cash flows. It doesn't print anything.

scripts/rig_fit.py gives the oil link. 0.38 rigs per $1 on oil, R-squared 0.6, standard error 3.1 rigs, about 66 rigs at the 2027 strip with or without the two war quarters, and the 4.3 rigs the Q4 guide sits above the line.

scripts/sanad_value.py gives SANAD's free cash flow going from minus $83m in 2027 to plus $196m in 2028, the stress test that keeps the turn in 2028, $79 a share for Nabors' half at 7x, the 8.5% rate that matches it, the $63 forced-sale check, the whole bridge in Exhibit 4 ($43, $37, $31, $26, $22 at 15% and $31 at 12%), the 83 cents kept on the dollar, the $11 gap between the clean dividend and the interest route, the $7 a share per $1m of lease income per rig, and the IRR table in Exhibit 5.

scripts/estimates_2027.py gives Exhibit 3 ($947m of 2027 EBITDA, $629m outside SANAD), the check against the $930m 2026 guide, 14% below consensus and 6% below my old number, the 4.0x multiple, about $56 a share for the parent, the $78 and $87 targets, about 17% upside at the midpoint, about $15 implied for SANAD, the target table in Exhibit 6, and the sensitivities in "Where I could be wrong" ($1.8m of EBITDA and about $0.50 a share per $1 on oil, $13 a share per extra $50m of EBITDA and a midpoint near $96, $17 a share per 0.4x, about $4 a share per standard error of the fit).

scripts/fcf_bridge.py gives about $77m of 2027 free cash flow outside SANAD (range $25m to $140m) and roughly nothing for the group once SANAD's 2027 build is added.

scripts/peer_crosscheck.py gives the parent near $53 when the multiple moves with peers' enterprise values from 2 to 14 December.

scripts/sanad_cash_check.py checks SANAD's cash against its earnings over 15 quarters (off by about $7m a quarter on average), the roughly $29m a year accruing on Aramco's redeemable interest, and the jump in receivables from $112.4m to $191.5m in Q3.

## Data

data/l48_rigs_vs_wti.csv: Nabors' Lower 48 average rig count each quarter (earnings releases) and WTI averaged over the quarter before (FRED DCOILWTICO).

data/wti_strip_2027_20261216.csv: the 2027 NYMEX WTI contracts averaged by quarter, as I recorded them at the 16 December 2026 settle.

data/peer_multiples_20261216.csv: forward EV/EBITDA from Seeking Alpha's valuation pages, 16 December 2026.

data/peer_prices_dec2_dec14.csv: peers' TTM EV/EBITDA, net debt to EBITDA and closes on 2 and 14 December, for the cross-check.

data/sanad_balance_sheet_thousands.csv: SANAD's condensed balance sheet from the joint venture note in every 10-Q and 10-K, Q4 2022 to Q3 2026.

## Sources

Nabors Q3 2026 earnings release: https://www.sec.gov/Archives/edgar/data/1163739/000110465926119167/tm2628332d1_ex99-1.htm

Nabors Q3 2026 earnings call: https://seekingalpha.com/article/4958902-nabors-industries-ltd-nbr-q3-2026-earnings-call-transcript

Nabors 10-Q for Q3 2026: https://www.sec.gov/Archives/edgar/data/1163739/000110465926122505/nbr-20260930x10q.htm

Nabors 10-K for 2025: https://www.sec.gov/Archives/edgar/data/1163739/000110465926014997/nbr-20251231x10k.htm

SANAD shareholders' agreement, 2016 (Exhibit 10.20): https://www.sec.gov/Archives/edgar/data/1163739/000155837017001099/nbr-20161231ex1020bc6e3.htm

Nabors March 2025 investor deck (newbuild terms, leased rigs, payout mechanism): https://www.sec.gov/Archives/edgar/data/1163739/000110465925022754/tm257708d3_ex99-2.htm

2026 annual meeting vote: https://www.sec.gov/Archives/edgar/data/1163739/000110465926070958/tm2616737d1_8k.htm

2026 proxy statement: https://www.sec.gov/Archives/edgar/data/1163739/000114036126016154/ny20061489x1_def14a.htm

Helmerich & Payne Q4 2026 earnings call: https://seekingalpha.com/article/4970223-helmerich-and-payne-inc-hp-q4-2026-earnings-call-transcript

Seeking Alpha valuation pages: https://seekingalpha.com/symbol/PTEN/valuation/metrics, https://seekingalpha.com/symbol/HP/valuation/metrics, https://seekingalpha.com/symbol/PDS/valuation/metrics, https://seekingalpha.com/symbol/NBR/valuation/metrics

Saudi Fransi Capital on Arabian Drilling and ADES, 10 September 2026: https://argaamplus.s3.amazonaws.com/0003131f-1563-48dd-bab1-287be3de6033.pdf

Aramco Q3 2026 interim report: https://www.aramco.com/-/media/publications/corporate-reports/reports-and-presentations/2026/q3/saudi-aramco-q3-2026-interim-report-english.pdf

Aramco 2025 annual report: https://www.aramco.com/-/media/publications/corporate-reports/reports-and-presentations/2025/fy/saudi-aramco-ara-2025-english.pdf

Dutch low-tax jurisdiction list for 2026 and the 25.8% conditional withholding tax: https://www.pwc.nl/en/insights-and-publications/tax-news/enterprises/dutch-list-of-low-tax-jurisdictions-2026-barbados-removed.html

WTI history: https://fred.stlouisfed.org/series/DCOILWTICO

## Things to be careful with

The rig fit is twelve quarters with an R-squared of 0.6. It's a rough guide, and I say so in the piece.

Half the 4.3 rig gap above the line is kept as share gains. That's a judgment, not data.

The 75% renewal rate after year six is my number. Nobody has published one. Exhibit 5 shows 100% and 60% too.

The payout weights (55% the build carries on, 30% it stops at 25, 15% nothing gets paid) and the tax route weights (60/25/15) are my judgment. The tax rates themselves are the published ones.

$10m of EBITDA a newbuild is below what a five-year payback on $60m implies (about $12m). I went lower on purpose.

The 2027 strip moves every day. The target table in Exhibit 6 is there so you can pick your own cell.

The fit and the multiple are carried at the rounding I quote in the piece (37.8 + 0.377 x WTI, and 4.01x), so the scripts land on the same numbers as the article.

SANAD's trailing EBITDA ($284m) and 2026 run rate ($308m) in the piece come from my workbook, not from these scripts. The 2027 figure the valuation uses ($317m) is printed by sanad_value.py.

Lease payments on the 28 legacy rigs Nabors owns aren't disclosed, so the lease line is a sensitivity, not an estimate.

## Corrections

None so far.
