# Shared inputs and the two models (rig fit and SANAD cash flows) used by the other scripts.
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')

SHARES = 15.186515       # diluted shares, millions (Q3 2026 10-Q)
PRICE = 70.80            # NBR close, 16 Dec 2026
PARENT_NET_DEBT_END26 = 1670.6   # $m, my estimate for end-2026 outside SANAD


def read_csv(name):
    with open(os.path.join(DATA, name), newline='') as f:
        return list(csv.DictReader(f))


def linfit(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs); sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx; a = my - b * mx
    res = [y - (a + b * x) for x, y in zip(xs, ys)]
    r2 = 1 - sum(r * r for r in res) / sum((y - my) ** 2 for y in ys)
    se = (sum(r * r for r in res) / (n - 2)) ** 0.5
    return a, b, r2, se


def rig_fit(drop_war=False):
    rows = read_csv('l48_rigs_vs_wti.csv')
    if drop_war:
        rows = [r for r in rows if r['Quarter'] not in ('2Q26', '3Q26')]
    xs = [float(r['Prior-quarter WTI ($/bbl)']) for r in rows]
    ys = [float(r['Nabors Lower 48 avg rigs']) for r in rows]
    return linfit(xs, ys)


# ---- SANAD model ----
TAX = 0.085        # Saudi tax as a share of EBITDA
MAINT = 0.8        # maintenance capex, $m a rig a year
LIFE = 25          # rig life, years
CASH0 = 180.6      # SANAD cash at 30 Sep 2026, $m
RIG_CAPEX = 60.0   # ~$300m newbuild guide for five rigs a year
LEG_N, LEG_E = 34, 3.3   # legacy rigs and EBITDA a legacy rig, $m
E_C = 10.0         # my contract EBITDA a newbuild, $m (a 5-year payback on $60m implies ~12)
END = 2060
# tax routes: share of each dollar Nabors keeps, and my weights
ROUTES = {'clean dividend': (0.95, 0.60),
          'dividend with Dutch 25.8% conditional WHT': ((1 - 0.05) * (1 - 0.258), 0.25),
          'interest taxed in the Netherlands': ((1 - 0.258) * (1 - 0.258), 0.15)}
KEEP = sum(k * p for k, p in ROUTES.values())


def sanad(m=1.0, build50=False, capex27=330, capex28=80, e_c=E_C):
    """Year-by-year SANAD EBITDA and free cash flow. m = renewal rate as a share of contract rate.
    Going concern: each newbuild is replaced at age 25 and the 15 SANAD-owned legacy rigs are
    replaced 1.5 a year over 2030-2039. Leased legacy rigs stay (their capex is Nabors')."""
    deliv = {2027: 5, 2028: 2}
    if build50:
        for y in range(2029, 2034):
            deliv[y] = 5
    cohorts = [(2022, 2), (2023, 3), (2024, 4), (2025, 5), (2026, 4)] + list(deliv.items())
    cohorts = cohorts + [(dy + LIFE, n) for dy, n in cohorts]
    rows = []
    for y in range(2027, END + 1):
        e_nb = nb = 0.0
        for dy, n in cohorts:
            age = y - dy
            if age < 0 or age >= LIFE:
                continue
            w = 0.5 if age == 0 else 1.0
            rate = e_c if age <= 6 else m * e_c
            e_nb += w * n * rate; nb += w * n
        cap_repl = sum(n * RIG_CAPEX for dy, n in cohorts if dy == y and dy >= 2047)
        if 2030 <= y <= 2039:
            cap_repl += 1.5 * RIG_CAPEX
        e = e_nb + LEG_N * LEG_E
        cap = {2027: capex27, 2028: capex28}.get(y, 0) + (deliv.get(y, 0) * RIG_CAPEX if build50 and y >= 2029 else 0) + cap_repl
        rows.append(dict(y=y, ebitda=e, fcf=e * (1 - TAX) - MAINT * (nb + LEG_N) - cap))
    return rows


def half_value(rows, start, r, keep=1.0):
    """Nabors' half, $ a share: cash is paid out once the balance is positive and payouts are allowed."""
    bal = CASH0; v = 0.0; last = 0.0
    for row in rows:
        bal += row['fcf']
        if row['y'] >= start and bal > 0:
            d = 0.5 * bal * keep; v += d / (1 + r) ** (row['y'] - 2026); last = d; bal = 0
    v += last / r / (1 + r) ** (END - 2026)
    return v / SHARES


W = {'stop at 25': 0.30, 'build to 50': 0.55, 'no payout': 0.15}


def bridge(r):
    steps = []
    steps.append(('Discount rate', half_value(sanad(m=1.0), 2027, r)))
    steps.append(('Renewals at 75% of contract rate', half_value(sanad(m=0.75), 2027, r)))
    vA = half_value(sanad(m=0.75), 2030, r); vB = half_value(sanad(m=0.75, build50=True), 2034, r)
    g = (W['stop at 25'] * vA + W['build to 50'] * vB) / (W['stop at 25'] + W['build to 50'])
    steps.append(('Payouts wait to 2030 or 2034', g))
    steps.append(('Tax on the way out (weighted)', g * KEEP))
    steps.append(('15% chance of no payout', g * KEEP * (1 - W['no payout'])))
    return steps
