# 2027 free cash flow outside SANAD, and the group total once SANAD's last heavy build year is added.
import json, os, subprocess, sys
from common import sanad, HERE

est = json.load(open(os.path.join(HERE, '..', 'results', 'estimates_2027.json'))) if os.path.exists(os.path.join(HERE, '..', 'results', 'estimates_2027.json')) else None
if est is None:
    subprocess.run([sys.executable, os.path.join(HERE, 'estimates_2027.py')], check=True, capture_output=True)
    est = json.load(open(os.path.join(HERE, '..', 'results', 'estimates_2027.json')))
ebitda = sum(q['parent'] for q in est['quarters'])

capex26_total, sanad_newbuild26, sanad_maint = 715, 300, 44   # 2026 guide $710-720m, SANAD newbuilds $295-305m
cash_int_2025, cash_tax_2025 = 209.167, 73.738                # FY2025 10-K
sanad_tax = 0.085 * 317.2
cases = {'base': (350, 155, round(cash_tax_2025 - sanad_tax), 0),   # capex, interest, tax, working capital release
         'good': (330, 150, 40, 30),
         'bad': (370, 159, 55, -20)}
out = {'parent_capex_2026': capex26_total - sanad_newbuild26 - sanad_maint, 'parent_ebitda_2027': round(ebitda, 1)}
out['parent_fcf_2027'] = {k: round(ebitda - c - i - t + w) for k, (c, i, t, w) in cases.items()}
s27 = [r for r in sanad(m=0.75) if r['y'] == 2027][0]['fcf']
out['sanad_fcf_2027'] = round(s27, 1)
out['group_fcf_2027'] = round(out['parent_fcf_2027']['base'] + s27)
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(HERE, '..', 'results', 'fcf_bridge.json'), 'w'), indent=1)
