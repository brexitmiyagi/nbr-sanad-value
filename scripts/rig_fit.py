# The oil link: Nabors' own Lower 48 rig count against WTI averaged over the quarter before.
import json, os
from common import rig_fit, read_csv, HERE

a, b, r2, se = rig_fit()
strip = read_csv('wti_strip_2027_20261216.csv')
s_avg = sum(float(r['avg_wti_futures_usd']) for r in strip) / len(strip)
a2, b2, r2b, se2 = rig_fit(drop_war=True)
out = {
    'slope_rigs_per_usd': round(b, 3), 'intercept': round(a, 1), 'r_squared': round(r2, 2), 'std_error_rigs': round(se, 1),
    'strip_2027_avg': round(s_avg, 2),
    'rigs_at_strip': round(a + b * s_avg, 1),
    'rigs_at_strip_without_war_quarters': round(a2 + b2 * s_avg, 1),
    'q4_2026_guide_above_line': round(75 - (a + b * 87.11), 1),   # Q4 guide of 75 rigs vs the fit at Q3 2026 WTI (87.11)
}
for k, v in out.items():
    print(f'{k}: {v}')
json.dump(out, open(os.path.join(HERE, '..', 'results', 'rig_fit.json'), 'w'), indent=1)
