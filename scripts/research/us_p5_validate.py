"""Independent historical parity check. No broker, no forward session writes."""
from scripts.research.us_capital_stability_20261213 import market,pd,np,Path
from scripts.research.us_p5_book import Book,PROFILES,priority,sizes


def main():
    m = market()
    a = Path('artifacts/research')
    inputs = pd.read_parquet(a/'us_t3_p1_risk/20261213-v1/supplement/inputs.parquet')
    bench = a/'us_t3_p4_execution/20261213-v1'
    pilot = Book('pilot')
    books = [Book(name) for name in PROFILES]
    all_nav = []
    raw = inputs[['raw_low20','raw_blend']].to_numpy()
    idx = 0
    for j,(day,i,stamp,n,data,names,ev,ranks,prices,div) in enumerate(m.days):
        expected = m.order('T3',i,names,ev,ranks,pilot.held,pilot.nav)
        returns = {s:m.ret[i-60:i,m.cols[s]] for s in set(names)|set(pilot.held)}
        weights = {s:m.close[i-1,m.cols[s]]*lot['qty']/pilot.nav for s,lot in pilot.held.items()}
        if names and np.isfinite(ev).all() and all(np.isfinite(v).all() for v in returns.values()):
            assert priority(names,dict(zip(names,ev)),returns,weights)==expected
        px = {s:float(x[1][0,0]) for s,x in data.items()}
        px.update(prices)
        args = (day,j,px,{s:x[1] for s,x in data.items()},n,
                [(t.symbol,t.amount_per_share,pd.Timestamp(t.payable_date).date()) for t in div])
        targets = pilot.settle(*args,dict.fromkeys(expected,.2))
        guide = {name:{} for name in PROFILES}
        history = raw[(inputs.session<j)&(inputs.session>=j-252)]
        for s,w in targets.items():
            r = inputs.iloc[idx]
            assert r.symbol==s and r.session==j and abs(w-r.weight)<1e-10
            coeff = sizes(raw[idx],history)
            np.testing.assert_allclose(list(coeff.values()),[1,r.low20_85,r.blend75])
            for name in PROFILES:
                guide[name][s] = w*coeff[name]
            idx += 1
        for book in books:
            book.settle(*args,guide[book.name])
        all_nav.append([b.nav for b in books])
    assert idx==len(inputs)==1066
    base = pd.read_csv(bench/'account4000.csv').query("case=='base'").set_index('profile')
    for j,b in enumerate(books):
        name = b.name.replace('-','')
        d = pd.read_parquet(bench/name/'base/4000/daily.parquet')
        np.testing.assert_allclose(np.array(all_nav)[:,j],d.equity,rtol=0,atol=1e-6)
        assert abs(b.dd*100-base.loc[name,'dd_pct'])<1e-7
        print(b.summary())


if __name__=='__main__':
    main()

