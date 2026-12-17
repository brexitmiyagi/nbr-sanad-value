# What Nabors' half of SANAD is worth to a Nabors shareholder: the crossover, the Saudi peer value,
# the step-by-step bridge (Exhibit 4), the newbuild IRR table (Exhibit 5) and the tax and lease sensitivities.
import json, os
from common import (sanad, half_value, bridge, KEEP, ROUTES, W, CASH0, SHARES, RIG_CAPEX, TAX, MAINT, LIFE, HERE)

out = {}
# crossover (Exhibit 1), base case: renewals at 75%, 2027 capex $330m, 2028 $80m
base = sanad(m=0.75)
out['sanad_fcf'] = {r['y']: round(r['fcf'], 1) for r in base if r['y'] <= 2030}
# stress test: first year of positive free cash flow across 2027 capex and newbuild EBITDA
grid = {}
for c27 in (300, 330, 400):
    for e in (8, 10, 12):
        grid[f'capex27={c27}, ebitda={e}'] = next(r['y'] for r in sanad(m=0.75, capex27=c27, e_c=e) if r['fcf'] > 0)
out['crossover_year_grid'] = grid
e27 = [r for r in sanad() if r['y'] == 2027][0]['ebitda']
out['sanad_ebitda_2027'] = round(e27, 1)

# Saudi peer value: 7x 2027 EBITDA plus cash, Nabors' half
peer_half = (7 * e27 + CASH0) * 0.5 / SHARES
lo, hi = 0.03, 0.30
for _ in range(100):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if half_value(sanad(m=1.0), 2027, mid) > peer_half else (lo, mid)
out['peer_half_at_7x'] = round(peer_half, 1)
out['rate_that_matches_7x_pct'] = round(mid * 100, 1)
out['forced_sale_at_fair_value_less_20pct'] = round(peer_half * 0.8, 1)

# the bridge (Exhibit 4)
out['bridge'] = {}
for r in (0.15, 0.12):
    out['bridge'][f'{r:.0%}'] = [(k, round(v, 1)) for k, v in bridge(r)]
out['keep_per_dollar_weighted'] = round(KEEP, 3)

# tax: clean dividend vs interest taxed in the Netherlands, at 15%, all other steps the same
vA = half_value(sanad(m=0.75), 2030, 0.15); vB = half_value(sanad(m=0.75, build50=True), 2034, 0.15)
g = (W['stop at 25'] * vA + W['build to 50'] * vB) / (W['stop at 25'] + W['build to 50']) * (1 - W['no payout'])
k_clean = ROUTES['clean dividend'][0]; k_int = ROUTES['interest taxed in the Netherlands'][0]
out['tax_clean_vs_interest_route_per_share'] = round(g * (k_clean - k_int), 1)

# leased legacy rigs: $ a share for every $1m a year of lease income per rig, 28 rigs, at 4.0x
out['lease_per_1m_per_rig_per_share_at_4x'] = round(28 * 1.0 * 4.0 / SHARES, 1)


def irr(cfs):
    lo, hi = -0.9, 1.0
    for _ in range(300):
        mid = (lo + hi) / 2
        v = sum(c / (1 + mid) ** t for t, c in enumerate(cfs))
        lo, hi = (mid, hi) if v > 0 else (lo, mid)
    return mid


def profile(e, m, full_life):
    return [((e if a <= 6 else m * e) * (1 - TAX) - MAINT) if (a <= 10 or full_life) else 0.0 for a in range(1, LIFE + 1)]


# Exhibit 5
out['newbuild_irr_pct'] = {f'${e}m, renew {int(m*100)}%, {"25 yrs" if fl else "dropped after yr 10"}': round(irr([-RIG_CAPEX] + profile(e, m, fl)) * 100, 1)
                           for e in (10, 12, 13) for m in (1.0, 0.75, 0.6) for fl in (True, False)}

print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(HERE, '..', 'results', 'sanad_value.json'), 'w'), indent=1)
