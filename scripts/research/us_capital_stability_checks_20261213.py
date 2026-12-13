"""Post-hoc T3 diagnostics for additional account sizes and fees. Archived data only."""
from unittest.mock import patch
from scripts.research import us_capital_stability_20261213 as st

def run():
    assert st.FEE == .0008
    m = st.market()
    control = st.pd.read_csv(st.OUT/'results.csv').query("profile=='T3' and offset==0")
    checks = []
    for fee in (8, 9, 18):
        with patch.object(st, 'FEE', fee / 10000):
            guide = st.simulate(m, 'T3', 100000, 'pilot5')[-1]
            if fee == 8:
                original = guide
            basket = {(j,s) for j,d in enumerate(guide) for s in d}
            ref = {(j,s) for j,d in enumerate(original) for s in d}
            for k in range(2000, 10001, 1000):
                for name, g in [('base',None),('mirror5',guide),('fixed_guide',original)]:
                    if name=='fixed_guide' and fee==8:
                        continue
                    rule = 'base' if g is None else 'mirror5'
                    v = st.simulate(m,'T3',k,rule,g)[0]
                    if fee==8 and k in st.CENTERS:
                        row = control[(control.initial==k)&(control.rule==rule)].iloc[0]
                        assert abs(row.final-v['final'])<1.e-6
                    v.update(test=name,fee_bp=fee,guide_overlap_pct=(
                        None if g is None else (100 if g is original else 100*len(ref&basket)/len(ref|basket))))
                    checks.append(v)
        print(f'{fee} bp completed, {len(checks)} replays',flush=True)
    data = st.pd.DataFrame(checks)
    data.to_csv(st.OUT/'checks.csv',index=False)
    print(data.groupby(['test','fee_bp']).agg(
        median=('return_pct','median'),low=('return_pct','min'),high=('return_pct','max'),
        dd=('dd_pct','median'),worst=('dd_pct','min'),shared=('guide_overlap_pct','mean')).round(2).to_string())

if __name__ == '__main__':
    run()

