"""Descriptive ON/OFF attribution of frozen Q051 replays, no new strategy fit.

The cycle extrema are ex-post diagnostics, never simulated decision inputs.
Exact boundary marks come from the original 5m tapes or recorded daily fallback.
"""
from functools import lru_cache
from pathlib import Path
import json

import numpy as np
import pandas as pd

from scripts.research import us_q051_adaptive_budget_20261130 as study
from scripts.research import us_q051_price_repair_20261129 as prices
from scripts.research.us_concentrated_historical_tapes import atomic_json, digest


ROOT = study.ROOT/'timing-audit'
CASES = ['CONTROL', 'SWITCH_TREND', 'SWITCH_VOL', 'VOL20', 'VOL20_REGIME']
ANCHOR = pd.Timestamp('2020-12-31')


def session_dates(series):
    return pd.to_datetime(series, utc=True).dt.tz_convert('America/New_York').dt.tz_localize(None).dt.normalize()


class Marks:
    def __init__(self):
        self.close = pd.read_parquet(prices.ROOT/'inputs/close.parquet')
        self.tape = prices.Tape('Q051_TOP10')

    @lru_cache(maxsize=None)
    def intraday(self, day):
        groups = self.tape.day(pd.Timestamp(day).date())
        return {s: float(g.sort_values('timestamp').iloc[-1]['close']) for s, g in groups.items()}


class Account:
    def __init__(self, case, marks):
        self.case, self.marks = case, marks
        self.path = study.result_path(case)
        self.report = study.read(self.path/'report.json')
        self.equity = pd.read_csv(self.path/'equity-daily.csv', index_col=0, parse_dates=True).equity
        self.equity = pd.concat([pd.Series([4000.], index=[ANCHOR]), self.equity])
        self.days = self.equity.index[1:]
        self.events = pd.read_csv(self.path/'events.csv')
        self.events['day'] = session_dates(self.events.time)
        self.closed = pd.read_csv(self.path/'trades.csv')
        self.closed['entry_day'] = session_dates(self.closed.entry_date)
        self.closed['exit_day'] = session_dates(self.closed.exit_date)
        if self.report['dividends_accrued'] != 0 or self.closed.dividends.sum() != 0:
            raise ValueError('This frozen diagnostic requires zero accrued dividends')
        buys = self.events.loc[self.events.event.eq('BUY_FILL')].copy()
        buys['entry_time'] = pd.to_datetime(buys.time, utc=True)
        closed = self.closed.copy()
        closed['entry_time'] = pd.to_datetime(closed.entry_date, utc=True)
        if buys.duplicated(['symbol', 'entry_time']).any() or closed.duplicated(['symbol', 'entry_time']).any():
            raise ValueError('Partial/reinforced lots require separate attribution')
        self.lots = buys[['symbol', 'entry_time', 'day', 'quantity', 'price', 'costs']].rename(
            columns={'day': 'entry_day', 'price': 'entry_price', 'costs': 'entry_fees'}).merge(
                closed[['symbol', 'entry_time', 'exit_day', 'exit_price', 'exit_fees', 'pnl', 'quantity']].rename(
                    columns={'quantity': 'closed_quantity'}), on=['symbol', 'entry_time'], how='left', validate='one_to_one')
        done = self.lots.exit_day.notna()
        if not np.array_equal(self.lots.loc[done, 'quantity'], self.lots.loc[done, 'closed_quantity']):
            raise ValueError('Not an all-or-nothing lot')
        actual_open = self.lots.loc[~done].groupby('symbol').quantity.sum().to_dict()
        expected_open = {p['symbol']: p['quantity'] for p in self.report['open_positions']}
        if actual_open != expected_open:
            raise ValueError('Open quantity reconciliation failed')
        self.financing = self.events.loc[self.events.event.eq('FINANCING')].groupby('day').costs.sum()
        fallback = self.events.loc[self.events.event.eq('DAILY_OHLC_FALLBACK')]
        self.fallback = set(zip(fallback.day, fallback.symbol))
        self.boundary_checks = {}
        self.states = None
        self.effective = pd.Series(False, index=self.days)
        if case.startswith('SWITCH'):
            self.states = pd.read_parquet(study.ROOT/'inputs'/f'{case}-states.parquet')
            full = self.states.active.reindex(marks.close.index).shift(1)
            self.effective = full.reindex(self.days).astype(bool)
        m = pd.read_parquet(self.path/'equity-5m.parquet')
        m['day'] = session_dates(m.timestamp)
        self.exposure = m.groupby('day').gross.last()/self.equity.reindex(self.days)
        self.intraday = m[['timestamp', 'equity']]

    @lru_cache(maxsize=None)
    def contribution(self, day):
        day = pd.Timestamp(day)
        lots = self.lots
        value = pd.Series(0., index=lots.index)
        exited = lots.exit_day.notna() & lots.exit_day.le(day)
        value.loc[exited] = lots.loc[exited, 'pnl']
        held = lots.entry_day.le(day) & ~exited
        for idx, row in lots.loc[held].iterrows():
            if (day, row.symbol) in self.fallback:
                mark = float(self.marks.close.at[day, row.symbol])
            else:
                mark = self.marks.intraday(day).get(row.symbol)
            if mark is None or not np.isfinite(mark) or mark <= 0:
                raise ValueError(f'Missing exact closing mark {day}/{row.symbol}')
            value.loc[idx] = row.quantity*(mark-row.entry_price)-row.entry_fees
        funding = self.financing.loc[:day].sum()
        reconstructed = 4000.+value.sum()-funding
        error = reconstructed-float(self.equity.loc[day])
        if abs(error) > 1e-6:
            raise ValueError(f'Boundary NAV mismatch {self.case}/{day}: {error}')
        self.boundary_checks[str(day.date())] = float(error)
        return value

    def attribution(self, start, end):
        start, end = pd.Timestamp(start), pd.Timestamp(end)
        pnl = self.contribution(end)-self.contribution(start)
        carried = self.lots.entry_day.le(start)
        funding = self.financing.loc[(self.financing.index>start)&(self.financing.index<=end)].sum()
        base = float(self.equity.loc[start])
        delta = float(self.equity.loc[end]-base)
        assert abs(pnl.sum()-funding-delta) < 1e-6
        carried_held = carried & (self.lots.exit_day.isna() | self.lots.exit_day.gt(start))
        return dict(start=str(start.date()), end=str(end.date()), opening_equity=base,
            closing_equity=float(self.equity.loc[end]), change_dollars=delta, return_pct=100*delta/base,
            carried_pnl=float(pnl.loc[carried].sum()), new_entry_pnl=float(pnl.loc[~carried].sum()),
            carried_gross_losses=float(-pnl.loc[carried].clip(upper=0).sum()),
            new_entry_gross_losses=float(-pnl.loc[~carried].clip(upper=0).sum()),
            carried_count=int(carried_held.sum()), financing=float(funding))

    def cycles(self):
        if self.states is None:
            return []
        changed = self.effective.ne(self.effective.shift(1, fill_value=False))
        starts = self.days[changed & self.effective]
        rows = []
        for on in starts:
            later = self.days[(self.days>on)&changed&~self.effective]
            off = later[0] if len(later) else None
            start = self.equity.index[self.equity.index<on][-1]
            end = self.days[self.days<off][-1] if off is not None else self.days[-1]
            row = self.attribution(start, end)
            i = self.days.get_loc(on)
            first3 = self.days[min(i+2, self.days.get_loc(end))]
            first = self.attribution(start, first3)
            row.update(case=self.case, on=str(on.date()), off=str(off.date()) if off is not None else None,
                protected_sessions=int(self.effective.loc[on:end].sum()),
                first3_pnl=first['change_dollars'], first3_carried_pnl=first['carried_pnl'],
                opening_exposure_pct=float(100*self.exposure.loc[start]) if start in self.exposure.index else 0.)
            rows.append(row)
        return rows


def worst(equity, start, end):
    path = equity.loc[:end]
    dd = path/path.cummax()-1
    trough = dd.loc[start:end].idxmin()
    peak = path.loc[:trough].idxmax()
    return peak, trough, float(100*dd.loc[trough])


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    if study.read(study.ROOT/'validation.json')['status'] != 'PASS':
        raise ValueError('Unqualified reference campaign')
    atomic_json(ROOT/'progress.json', dict(status='ATTRIBUTING'))
    marks = Marks()
    accounts = {c: Account(c, marks) for c in CASES}
    sources = {}
    for case, account in accounts.items():
        for name in ['report.json', 'trades.csv', 'events.csv', 'equity-daily.csv', 'equity-5m.parquet']:
            p = account.path/name
            sources[str(p)] = digest(p)
    for p in [Path(__file__), study.ROOT/'protocol.json', prices.ROOT/'inputs/close.parquet', prices.ROOT/'tapes.json',
              *[study.ROOT/'inputs'/f'{c}-states.parquet' for c in ['SWITCH_TREND', 'SWITCH_VOL']]]:
        sources[str(p)] = digest(p)
    atomic_json(ROOT/'protocol.json', dict(files=sources, purpose='Descriptive attribution, no new backtest or threshold tuning',
        attribution='Actual lot PnL over boundary closes, exact recorded 5m/daily marks, fees and financing reconciled',
        outcomes_ex_post=True, trading_decisions_unchanged=True, production_changes=False))
    cycles = []
    for case, account in accounts.items():
        cycles.extend(account.cycles())
        atomic_json(ROOT/'progress.json', dict(status='ATTRIBUTING', last_case=case))
    pd.DataFrame(cycles).to_csv(ROOT/'protection-cycles.csv', index=False)
    ddrows, windowrows, phases, recovery = [], [], [], []
    windows = [('2022', '2022-01-01', '2022-12-31'),
               ('late2024_mid2025', '2024-11-01', '2025-06-30'),
               ('full', '2021-01-01', '2026-10-01')]
    for case, account in accounts.items():
        for label, start, end in windows:
            peak, trough, dd = worst(account.equity, start, end)
            row = dict(case=case, window=label, peak=str(peak.date()), trough=str(trough.date()), closing_dd_pct=dd)
            row.update(account.attribution(peak, trough))
            if account.states is not None:
                effective = account.effective.loc[(account.days>peak)&(account.days<=trough)]
                row['protected_sessions_to_trough'] = int(effective.sum())
                row['sessions_to_trough'] = len(effective)
                on = effective.index[effective]
                row['first_protected_session_in_decline'] = str(on[0].date()) if len(on) else None
            ddrows.append(row)
        for label, start, end in [('2022', '2022-03-29', '2022-07-15'),
                                  ('2024_25', '2024-12-02', '2025-04-04'),
                                  ('trend_2025_own_dd', '2024-11-26', '2025-03-03')]:
            start, end = pd.Timestamp(start), pd.Timestamp(end)
            windowrows.append(dict(case=case, window=label, **account.attribution(start, end)))
            if account.states is None:
                continue
            state = account.effective.loc[(account.days>start)&(account.days<=end)]
            groups = state.ne(state.shift()).cumsum()
            for _, phase in state.groupby(groups):
                anchor = account.equity.index[account.equity.index<phase.index[0]][-1]
                row = dict(case=case, window=label, active=bool(phase.iloc[0]),
                    first_session=str(phase.index[0].date()), sessions=len(phase),
                    **account.attribution(anchor, phase.index[-1]))
                phases.append(row)
        if account.states is not None:
            for cycle in [c for c in cycles if c['case']==case and c['off']]:
                off = pd.Timestamp(cycle['off'])
                start = account.equity.index[account.equity.index<off][-1]
                finish = account.days[min(account.days.get_loc(off)+9, len(account.days)-1)]
                next_on = account.days[(account.days>=off)&account.effective]
                row = dict(case=case, off=str(off.date()),
                    rearm_in_sessions=int(account.days.get_loc(next_on[0])-account.days.get_loc(off)) if len(next_on) else None,
                    **account.attribution(start, finish))
                row['control_return_same_10sessions_pct'] = float(100*(accounts['CONTROL'].equity.loc[finish]/accounts['CONTROL'].equity.loc[start]-1))
                # Recovery observed ex post inside the protection episode; not
                # a proposed implementable entry at the subsequently known low.
                on = pd.Timestamp(cycle['on'])
                local_low = account.equity.loc[on:start].idxmin()
                row['protected_period_low'] = str(local_low.date())
                row['rebound_before_off_pct'] = float(100*(account.equity.loc[start]/account.equity.loc[local_low]-1))
                row['off_signal_danger_also_true'] = bool(account.states.loc[start, 'danger'])
                recovery.append(row)
    pd.DataFrame(ddrows).to_csv(ROOT/'drawdown-attribution.csv', index=False)
    pd.DataFrame(windowrows).to_csv(ROOT/'matched-windows.csv', index=False)
    pd.DataFrame(phases).to_csv(ROOT/'decline-phases.csv', index=False)
    pd.DataFrame(recovery).to_csv(ROOT/'post-protection.csv', index=False)
    effects = []
    for case in ['SWITCH_TREND', 'SWITCH_VOL']:
        account = accounts[case]
        a = pd.read_csv(account.path/'portfolio-risk-decisions.csv')
        a['day'] = session_dates(a.time)
        for cycle in [c for c in cycles if c['case']==case]:
            first, last = pd.Timestamp(cycle['on']), pd.Timestamp(cycle['end'])
            selected = a.loc[a.day.between(first, last)&a.native_quantity.gt(0)]
            effects.append(dict(case=case, on=cycle['on'], approved_native_candidates=len(selected),
                reduced=int(selected.final_quantity.lt(selected.native_quantity).sum()),
                vetoed=int(selected.final_quantity.eq(0).sum()),
                unchanged=int(selected.final_quantity.eq(selected.native_quantity).sum())))
    pd.DataFrame(effects).to_csv(ROOT/'actual-sizing-effects.csv', index=False)
    plot(accounts)
    checks = {c:dict(boundaries=len(a.boundary_checks), max_absolute_error=max(abs(e) for e in a.boundary_checks.values()))
              for c, a in accounts.items()}
    atomic_json(ROOT/'validation.json', dict(status='PASS', accounting=checks, dividends_zero_verified=True,
        shares_and_open_lots_reconciled=True, no_replay_changed=True, source_files=len(sources)))
    atomic_json(ROOT/'progress.json', dict(status='COMPLETED', accounting=checks))
    print(pd.DataFrame(ddrows)[['case', 'window', 'peak', 'trough', 'closing_dd_pct', 'protected_sessions_to_trough']].to_string(index=False), flush=True)
    print('PHASES\n'+pd.DataFrame(phases).to_string(index=False), flush=True)
    print('CYCLES\n'+pd.DataFrame(cycles).to_string(index=False), flush=True)


def plot(accounts):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(3, 2, figsize=(14, 11), sharex='col')
    labels = {'CONTROL': 'Témoin', 'SWITCH_TREND': 'Bascule tendance', 'VOL20': 'Vol20 permanent',
              'VOL20_REGIME': 'Vol20 + régime'}
    colors = {'CONTROL': '#2460b0', 'SWITCH_TREND': '#d34436', 'VOL20': '#8647a8', 'VOL20_REGIME': '#218763'}
    for col, (start, end, title) in enumerate([
            ('2022-03-29', '2022-12-30', 'Baisse et reprise de 2022'),
            ('2024-11-26', '2025-07-31', 'Fin 2024 et premier semestre 2025')]):
        start, end = pd.Timestamp(start), pd.Timestamp(end)
        for case, label in labels.items():
            a = accounts[case]
            e = a.equity.loc[start:end]
            axes[0,col].plot(e.index, 100*e/e.iloc[0], label=label, color=colors[case], lw=1.4)
            axes[1,col].plot(e.index, 100*(e/e.cummax()-1), color=colors[case], lw=1.2)
            axes[2,col].plot(a.exposure.loc[start:end].index, 100*a.exposure.loc[start:end], color=colors[case], lw=1.1)
        state = accounts['SWITCH_TREND'].effective.loc[start:end]
        for ax in axes[:,col]:
            ax.fill_between(state.index, 0, 1, where=state.to_numpy(), transform=ax.get_xaxis_transform(),
                color='#d34436', alpha=.10, step='post')
            ax.grid(alpha=.20)
        axes[0,col].set_title(title)
        axes[0,col].legend(fontsize=8)
    axes[0,0].set_ylabel('Capital, base 100 au début de fenêtre')
    axes[1,0].set_ylabel('DD local aux clôtures (%)')
    axes[2,0].set_ylabel('Exposition brute / capital (%)')
    fig.suptitle('Q051 TOP10 — calendrier de protection et risque effectivement détenu', fontsize=15)
    fig.text(.06,.015,'Fond rouge : protection tendance effective à J+1. Fenêtres et creux descriptifs, connus après coup ; aucune nouvelle règle optimisée.\nMême SL5/open11 ; prix corrigés, frais inclus, intraday partiel. Le DD local du graphique diffère du DD global depuis le sommet historique.', fontsize=9)
    fig.tight_layout(rect=(0,.055,1,.97))
    fig.savefig(ROOT/'timing-comparison.png', dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    try:
        main()
    except BaseException as exc:
        ROOT.mkdir(parents=True, exist_ok=True)
        atomic_json(ROOT/'progress.json', dict(status='FAILED', error=str(exc)))
        raise
