# 2027 estimates by quarter and segment (Exhibit 3), the forward-multiple target and the target table (Exhibit 6),
# plus the sensitivities quoted in "Where I could be wrong".
import json, os
from common import rig_fit, read_csv, bridge, SHARES, PRICE, PARENT_NET_DEBT_END26, HERE

a, b, r2, se = rig_fit()
GAP = round(75 - (a + b * 87.11), 1)     # Q4 guide sits 4.3 rigs above the line
a, b = round(a, 1), round(b, 3)          # the rounded fit, as quoted in the article
GAIN = GAP / 2                           # keep half of that gap
strip = {i + 1: float(r['avg_wti_futures_usd']) for i, r in enumerate(read_csv('wti_strip_2027_20261216.csv'))}
WTI_Q4_26 = 91.0                         # my estimate of the Q4 2026 average, sets 1Q27 rigs
lag = {1: WTI_Q4_26, 2: strip[1], 3: strip[2], 4: strip[3]}
margin = {1: 14600, 2: 14400, 3: 14200, 4: 14000}   # midpoint of the Q4 guide easing to $14,000
days = {1: 90, 2: 91, 3: 92, 4: 92}
SANAD_27 = 317.2                         # from sanad_value.py


def quarter(rigs, mg, d):
    us = rigs * mg * d / 1e6 + 12 - 5.5   # Lower 48, plus Alaska/Gulf of America ~$12m, less ~$5.5m segment overhead
    nds = 46 * (0.5 + 0.5 * rigs / 75)    # about half of Drilling Solutions follows Nabors' own Lower 48 rigs
    parent = us + 57.0 + nds + 6.0 - 48.0 # + International ex-SANAD, Rig Technologies, corporate
    return us, nds, parent


rows = []
for q in (1, 2, 3, 4):
    rigs = a + b * lag[q] + GAIN
    us, nds, parent = quarter(rigs, margin[q], days[q])
    rows.append(dict(q=f'{q}Q27', rigs=round(rigs, 1), margin=margin[q], us_drilling=round(us), drilling_solutions=round(nds),
                     sanad=round(SANAD_27 / 4), total=round(parent + SANAD_27 / 4, 1), parent=round(parent, 1)))
fy_total = sum(r['total'] for r in rows); fy_parent = sum(r['parent'] for r in rows)
q4_26 = (75 * 14600 * 92 / 1e6 + 12 - 5.5) + (92.5 * 19500 * 92 / 1e6 - 20.7) + 46 + 8 - 48
out = dict(quarters=rows, fy27_total=round(fy_total), fy27_parent=round(fy_parent), fy26_check=round(672.0 + q4_26),
           vs_consensus_1100_pct=round((fy_total / 1100 - 1) * 100, 1), vs_my_prior_1010_pct=round((fy_total / 1010 - 1) * 100, 1))

peers = {r['ticker']: float(r['sa_ev_ebitda_fwd']) for r in read_csv('peer_multiples_20261216.csv') if r['ticker'] != 'NBR'}
mult = round(min(peers.values()) * 0.9, 2)   # 4.01, shown as 4.0x
pv = lambda m, e=fy_parent: (m * e - PARENT_NET_DEBT_END26) / SHARES
s15 = bridge(0.15)[-1][1]; s12 = bridge(0.12)[-1][1]
out.update(policy_multiple=round(mult, 3), parent_per_share=round(pv(mult), 1), implied_sanad=round(PRICE - pv(mult), 1),
           target_15=round(pv(mult) + s15, 1), target_12=round(pv(mult) + s12, 1))
mid = pv(mult) + (s15 + s12) / 2
out['upside_midpoint_pct'] = round((mid / PRICE - 1) * 100, 1)


def fy_parent_at(s):
    lw = {1: WTI_Q4_26, 2: s, 3: s, 4: s}
    return sum(quarter(a + b * lw[q] + GAIN, margin[q], days[q])[2] for q in (1, 2, 3, 4))


out['target_table_15pct'] = {f'{m:.1f}x': {f'${s}': round(pv(m, fy_parent_at(s)) + s15) for s in (60, 70, 80)} for m in (round(mult - 0.4, 2), mult, round(mult + 0.4, 2))}
per_usd = (fy_parent_at(80) - fy_parent_at(70)) / 10
out['parent_ebitda_per_1usd_oil'] = round(per_usd, 1)
out['per_share_per_1usd_oil'] = round(per_usd * mult / SHARES, 2)
out['per_share_per_50m_ebitda'] = round(50 * mult / SHARES, 1)
out['midpoint_with_50m_more'] = round(mid + 50 * mult / SHARES, 1)
out['per_share_per_0p4x'] = round(0.4 * fy_parent / SHARES, 1)
out['per_share_per_std_error'] = round(se * margin[4] * 365 / 1e6 * mult / SHARES, 1)
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(HERE, '..', 'results', 'estimates_2027.json'), 'w'), indent=1)
