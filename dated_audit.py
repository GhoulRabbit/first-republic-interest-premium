"""Check the dated-price experiment by valuing the released draw lists.

We use the separate cash-flow records and 1/12-cent units of funding_audit.
For every possible single issue, value each principal breakpoint at every
possible issue date. Differences between adjacent cash levels give the
return to each slice for each possible starting date. Taking the best date
separately on every slice gives an upper bound even before enforcing the
ordering of the choices. Compare this bound with the public draw lists.
"""
from fractions import Fraction
from collections import defaultdict
from funding_audit import read, c, K, D, Q0, t0, end, pay, path, knots, check
from policy_audit import amounts

if not __debug__:
    raise SystemExit('Enable assertions.')

dates = [d for d in range(t0, end) if c.transact(d)]
yields = {c.day(r['date']):int(r['par_5y_bp']) for r in read('par')}
assert list(yields) == dates + [end] and yields[end] == 445
# Cost per unit of discounted usable cash. Multiply every gain by 247.
cost = {d:125 * (2 * yields[d] - 1) * (end - d) for d in dates}
denominator = 247 * D * K

def usable(face):
    assert face > 0 and face % 5 == 0
    return (face // 5) * 494 * 12

def optimize(book):
    grid = knots([book], Q0)
    answer = {}
    for d in dates:
        values = [247 * sum(pay(book[h], h, q) for h in range(d, end))
                  - q * cost[d] for q in grid]
        assert values[0] == 0
        answer[d] = values
    for d in dates:
        slices = [max([0] + [v[j+1] - v[j] for h, v in answer.items() if h >= d])
                  for j in range(len(grid)-1)]
        yield (d, Fraction(max(answer[d]), denominator),
               Fraction(sum(slices), denominator))

def realized(book, draws):
    assert list(draws) == sorted(draws) and all(d in dates for d in draws)
    assert sum(draws.values()) <= Q0
    gross = sum(pay(book[h], h, sum(q for d,q in draws.items() if d <= h))
                for h in range(min(draws), end))
    return Fraction(247*gross - sum(cost[d]*q for d,q in draws.items()), denominator)

def main():
    lo = path()[0]
    bad, good = amounts('envelope'), amounts('ceiling')
    plans = defaultdict(dict)
    for r in read('draws'):
        d, h = c.day(r['start']), c.day(r['date'])
        assert t0 <= d <= h < end and h not in plans[d]
        plans[d][h] = usable(int(r['face_USD']))
    assert list(plans) == dates
    count = 0
    for d, row, low, high in zip(dates, read('repriced'), optimize(lo), optimize(bad), strict=True):
        assert c.day(row['start']) == d == low[0] == high[0]
        assert yields[d] == int(row['par_bp'])
        check(row['assumed_coupon_bp'], Fraction(2*yields[d]-1,2))
        assert len(plans[d]) == int(row['tranches'])
        full = realized(lo,{d:Q0})
        adverse = realized(bad,{d:Q0})
        assert realized(good,{d:Q0}) > Fraction('2.62')
        assert (full > 0 if d <= c.day('2023-07-19') else adverse < 0)
        chosen = realized(lo,plans[d])
        now = realized(lo,{d:usable(int(row['instant_face_USD']))})
        assert 0 <= low[1] - now < Fraction('0.00001')
        assert 0 <= low[2] - chosen < Fraction('0.00001')
        assert chosen <= low[2] <= high[2] < chosen + Fraction('.76018')
        for col,x in [('full_floor',full), ('full_adverse',adverse),
                      ('instant_floor',now), ('instant_opt_upper',high[1]),
                      ('staged_floor',chosen), ('staged_upper',high[2]),
                      ('staged_minus_instant_upper',chosen-high[1])]:
            check(row[col],x)
        count += chosen > high[1]
    assert count == 22
    print('94 dated plans valued directly. All immediate and staged bounds agree.')
    print('Strict gains over the immediate upper bound on',count,'dates.')

if __name__ == '__main__':
    main()
