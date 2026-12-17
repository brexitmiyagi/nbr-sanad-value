# Checks SANAD's cash, quarter by quarter, against what its earnings say the cash should have done.
# Balance sheet: the SANAD note in each 10-Q/10-K. NCI income and the accrual on Aramco's redeemable interest:
# the EPS note (three-month columns; Q4 = full year less nine months).
import statistics as st
from common import read_csv

bs = {}
for r in read_csv('sanad_balance_sheet_thousands.csv'):
    bs[r['quarter_end']] = {k: float(v) / 1000 for k, v in r.items() if k != 'quarter_end'}
nci = {'2023-03-31':11.836,'2023-06-30':11.620,'2023-09-30':17.672,'2023-12-31':61.688-(11.836+11.620+17.672),
     '2024-03-31':25.331,'2024-06-30':19.226,'2024-09-30':22.738,'2024-12-31':88.097-(25.331+19.226+22.738),
     '2025-03-31':24.191,'2025-06-30':28.705,'2025-09-30':28.268,'2025-12-31':87.809-(24.191+28.705+28.268),
     '2026-03-31':19.428,'2026-06-30':20.807,'2026-09-30':27.149}
acc = {'2023-03-31':7.354,'2023-06-30':7.436,'2023-09-30':7.517,'2023-12-31':29.824-(7.354+7.436+7.517),
     '2024-03-31':7.283,'2024-06-30':7.283,'2024-09-30':7.363,'2024-12-31':29.723-(7.283+7.283+7.363),
     '2025-03-31':7.184,'2025-06-30':7.264,'2025-09-30':7.344,'2025-12-31':29.136-(7.184+7.264+7.344),
     '2026-03-31':6.683,'2026-06-30':6.757,'2026-09-30':6.832}
qs = list(bs); gaps = []
for a, b in zip(qs, qs[1:]):
    A, B = bs[a], bs[b]
    d = lambda k: B[k] - A[k]
    dnwc = d('receivables') + d('other_current_assets') + d('other_lt_assets') - d('accounts_payable') - d('accrued_liabilities') - d('other_liabilities')
    ni = 2 * nci[b]          # SANAD net income = twice Aramco's share
    gap = d('cash') - (ni - d('ppe') - dnwc)
    gaps.append(gap)
    print(b, 'cash change', round(d('cash'), 1), 'predicted', round(ni - d('ppe') - dnwc, 1), 'gap', round(gap, 1))
print('average gap, $m a quarter:', round(st.mean(gaps), 1), '| average absolute gap:', round(st.mean(abs(g) for g in gaps), 1), '| quarters:', len(gaps))
print('accrual on Aramco redeemable interest, FY2025 $m:', round(sum(acc[q] for q in acc if q.startswith('2025')), 1))
print('accrual on Aramco redeemable interest, last four quarters $m:', round(acc['2025-12-31'] + acc['2026-03-31'] + acc['2026-06-30'] + acc['2026-09-30'], 1))
print('receivables 2Q26 -> 3Q26, $m:', round(bs['2026-06-30']['receivables'], 1), '->', round(bs['2026-09-30']['receivables'], 1))
