# Second way to value the parent: move the 4.4x multiple I used before the oil drop with the change in
# peers' enterprise values from 2 to 14 December, and apply it to 2026 EBITDA outside SANAD.
from common import read_csv, SHARES
P_EBITDA_26, NET_DEBT = 624.15, 1670.6
chg = []
for r in read_csv('peer_prices_dec2_dec14.csv'):
    m, nd = float(r['ev_ebitda_ttm']), float(r['net_debt_to_ebitda'])
    equity_share = (m - nd) / m
    chg.append(equity_share * (float(r['close_14dec2026']) / float(r['close_2dec2026']) - 1))
    print(r['ticker'], 'EV change', round(chg[-1] * 100, 1), '%')
avg = sum(chg) / len(chg)
mult = 4.4 * (1 + avg)
print('average', round(avg * 100, 1), '% -> multiple', round(mult, 2), '-> parent', round((mult * P_EBITDA_26 - NET_DEBT) / SHARES, 1), '$/share')
