"""Prospective E6. Independent frozen decisions and simulated books. No trading endpoints."""
from datetime import UTC, date, datetime, timedelta
import hashlib
import json
import logging
from math import isfinite
from pathlib import Path
import re

import pandas as pd

from backtesting import winner_pilot_book, winner_mixed
from common import mixed_protection
from common.market_calendar import get_market_calendar
from common.virtual_portfolios import DEFAULT_CAPITAL, journal
from service.q051_paper import pilot_journal
from service.long_us import monitor, data as long_data, detector
from scripts.research import us_p5_inputs as prices, us_p5_forward as storage
from scripts.research.us_news_embedding_cache import exclusive

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"artifacts/research/us_e6_forward/20261223-v1"
SELECTIONS=ROOT/"artifacts/q051_paper"
IV_ROOT=ROOT/monitor.MORNING_ROOT
START=date(2026,12,23)
END=date(2027,3,22)
BATCH="model-factory-20261213163023-2320eb"
PROFILE="q051_p2_p4_v1"
CAPITAL=4000.
FEES=(8,18)
SOURCES=("b29","p2","iv")
MODES=("B29-E6","IV-E6","FUSION-E6","B29-P2-P4","B29-P2-P4-MIXED",
       "IV-MIXED","FUSION-P2-P4-MIXED")
PRIMARY="FUSION-P2-P4-MIXED"
LOG=logging.getLogger(__name__)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stamp(*paths):
    return datetime.fromtimestamp(max(p.stat().st_mtime for p in paths),UTC)


def utc(value):
    dt=datetime.fromisoformat(value)
    if dt.tzinfo is None:
        raise ValueError("Horodatage source sans UTC")
    return dt.astimezone(UTC)


def symbols_valid(values, maximum):
    return len(values)<=maximum and len(values)==len(set(values)) and all(
        isinstance(s,str) and re.fullmatch(r"[A-Z][A-Z0-9.-]{0,14}",s) for s in values)


def read_table(path):
    return pd.read_parquet(path)


def find_selection(previous,session,now,folder=SELECTIONS):
    found=[]
    for path in folder.glob("q051-*/selection.json"):
        report=json.loads(path.read_bytes())
        if (report.get("trade_date")!=str(previous.session_date) or report.get("status")!="COMPLETED"
                or report.get("batch_id")!=BATCH or report.get("strategy_profile")!=PROFILE):
            continue
        seal,parquet=path.with_name("seal.json"),path.with_name("selection.parquet")
        if not seal.is_file() or not parquet.is_file():
            continue
        published=stamp(path,seal,parquet)
        cutoff=utc(report["cutoff"])
        if not previous.close_at_utc<=cutoff<=published<=now<session.open_at_utc:
            continue
        if (report["run_id"]!=path.parent.name or sha(path)!=json.loads(seal.read_bytes())["report_sha256"]
                or sha(parquet)!=report["selection_sha256"]):
            raise ValueError("Empreinte de sélection B29 incorrecte")
        found.append((published,path,report,parquet))
    return max(found,key=lambda v:(v[0],v[1].parent.name)) if found else None


def load_b29(previous,session,now,folder=SELECTIONS):
    found=find_selection(previous,session,now,folder)
    if found is None:
        return None
    published,path,report,parquet=found
    frame=read_table(parquet)
    selected=frame.loc[frame.selected_before_pilot.eq(True)].sort_values(["b_rank","symbol"])
    names=selected.symbol.tolist()
    if (not symbols_valid(names,10) or (len(names) and not
            (selected.b_rank.tolist()==list(range(1,len(names)+1))
             and selected.long_probability.gt(.5).all() and selected.long_auc.ge(.5).all()
             and selected.oracle_rank.between(1,179).all()))):
        raise ValueError("Liste B29 avant pilote incohérente")
    return dict(status="FROZEN" if names else "EMPTY_SELECTION",names=names,
                run_id=report["run_id"],report_sha256=sha(path),selection_sha256=sha(parquet),
                protocol_sha256=report["protocol_sha256"],p2_sha256=report["p2_sha256"],
                published=published.isoformat())


def load_p2(previous,session,now,b29,folder=SELECTIONS):
    if b29 is None or b29["status"]=="NO_PREOPEN_SNAPSHOT":
        return None
    day=str(previous.session_date)
    path=journal(folder,"P2-P4",DEFAULT_CAPITAL)/(day+".json")
    source=folder/"p2-signals-v1"/(day+".json")
    if not path.is_file() or not source.is_file():
        return None
    published=stamp(path,source)
    if not previous.close_at_utc<=published<=now<session.open_at_utc:
        return None
    rec,src=pilot_journal.read_record(path),pilot_journal.read_record(source)
    data,signal=rec["data"],src["data"]
    contract=data["inputs"]
    eligible=set(b29["names"])
    for item in (data,signal):
        if (item["entry"]!=str(session.session_date) or item["inputs"]["batch"]!=BATCH
                or item["inputs"]["protocol_sha256"]!=b29["protocol_sha256"]
                or item["inputs"]["p2_sha256"]!=b29["p2_sha256"]
                or {r["symbol"] for r in json.loads(item["inputs"]["candidates"])}!=eligible):
            raise ValueError("Filiation B29 et P2-P4 incohérente")
    if (contract["mode"]!="P2-P4" or contract["capital"]!=DEFAULT_CAPITAL
            or contract["source_sha256"]!=src["sha256"]
            or contract["ev_sha256"]!=signal["inputs"]["ev_sha256"]):
        raise ValueError("Contrat de cibles P2-P4 incorrect")
    targets=data["targets"]
    allowed={t["symbol"] for t in signal["targets"]}
    names=[t["symbol"] for t in targets]
    if (not symbols_valid(names,5) or any(t["symbol"] not in eligible&allowed
            or not isfinite(t["weight"]) or not 0<t["weight"]<=.2 for t in targets)):
        raise ValueError("Cibles P2-P4 incorrectes")
    return dict(status="FROZEN" if targets else "EMPTY_SELECTION",
                weights=[[t["symbol"],t["weight"]] for t in targets],
                follower_sha256=rec["sha256"],source_sha256=src["sha256"],
                p2_sha256=contract["p2_sha256"],ev_sha256=contract["ev_sha256"],
                published=published.isoformat(),b29_report_sha256=b29["report_sha256"])


def load_iv(session,now,root=IV_ROOT):
    key=root/"prospectif"/str(session.session_date)
    manifest,scores=key/"manifest.json",key/"scores.csv"
    cutoff=long_data.morning_cutoff(pd.Timestamp(session.session_date)).tz_localize("UTC").to_pydatetime()
    if now<cutoff or not manifest.is_file() or not scores.is_file():
        return None
    published=stamp(manifest,scores)
    if not cutoff<=published<=now<session.open_at_utc:
        return None
    report,frame=monitor.read(key)
    created=utc(report["created_utc"])
    if not cutoff==utc(report["cutoff_utc"]) or not cutoff<=created<=published:
        raise ValueError("Coupure ou création LONG matin incorrecte")
    if report["status"]=="ABSTENTION_COUVERTURE":
        if len(frame) or report["eligible"]>=50:
            raise ValueError("Abstention LONG contradictoire")
        names=[]
        status="ABSTENTION_COUVERTURE"
    else:
        if report["status"] not in ("OBSERVATION","ABSTENTION_SCORE") or len(frame)<50:
            raise ValueError("Statut LONG matin incorrect")
        rank=pd.to_numeric(frame.dip_iv_rank,errors="raise")
        if not rank.is_unique or sorted(rank.tolist())!=list(range(1,len(frame)+1)):
            raise ValueError("Rang IV + repli incorrect")
        # E6 uses the IV+dip benchmark, including a valid score-threshold abstention.
        names=frame.assign(_rank=rank).sort_values("_rank").head(20).index.tolist()
        if not symbols_valid(names,20) or len(names)!=20:
            raise ValueError("Sélection IV + repli incorrecte")
        status="FROZEN"
    return dict(status=status,names=names,eligible=report["eligible"],coverage=report["coverage_iv"],
                detector_status=report["status"],manifest_sha256=sha(manifest),scores_sha256=sha(scores),
                published=published.isoformat(),cutoff=cutoff.isoformat())


def plan(root):
    modules=[Path(__file__),Path(prices.__file__),Path(storage.__file__),Path(winner_pilot_book.__file__),
             Path(winner_mixed.__file__),Path(mixed_protection.__file__),Path(pilot_journal.__file__),
             Path(monitor.__file__),Path(long_data.__file__),Path(detector.__file__)]
    spec=dict(version=1,start=str(START),end=str(END),sessions=60,model=BATCH,profile=PROFILE,
              capital=CAPITAL,fees_bp=list(FEES),modes=list(MODES),primary=PRIMARY,
              primary_references=["B29-P2-P4-MIXED","IV-MIXED","IV-E6"],
              signal_sources="sealed step10 raw B29, P2-P4 virtual guide 100000 USD, LONG morning top20 IV+dip",
              fusion="daily parity round-robin, five shared slots; P2-P4 target weights, IV .20; duplicate uses B29 weight",
              same_rule="SL5, open H11, whole shares, own mixed protection where specified, SIP 5Min, no extra slippage",
              missing="capture each source independently before opening; available source alone may buy; never reconstruct",
              code={p.name:hashlib.sha256(p.read_bytes().replace(b"\r\n",b"\n")).hexdigest() for p in modules})
    path=root/"protocol.json"
    if not path.exists():
        storage.freeze(path,spec)
    if json.loads(path.read_bytes())!=spec:
        raise ValueError("Protocole E6 modifié")
    return spec


def source_path(root,session,kind):
    return root/f"{session.session_date}.{kind}.json"


def read_receipt(root,session,kind):
    path=source_path(root,session,kind)
    if not path.exists():
        return None
    rec=json.loads(path.read_bytes())
    fingerprint=rec.get("fingerprint")
    if fingerprint!=pilot_journal.fingerprint({k:v for k,v in rec.items() if k!="fingerprint"}):
        raise ValueError("Empreinte du reçu E6 incorrecte")
    at=utc(rec["at"])
    if (rec["source"]!=kind or rec["day"]!=str(session.session_date)
            or rec["status"] not in ("FROZEN","EMPTY_SELECTION","ABSTENTION_COUVERTURE","NO_PREOPEN_SNAPSHOT")
            or (rec["status"]=="NO_PREOPEN_SNAPSHOT")!=(at>=session.open_at_utc)):
        raise ValueError("Reçu E6 invalide")
    if rec["status"]!="NO_PREOPEN_SNAPSHOT" and utc(rec["published"])>at:
        raise ValueError("Publication E6 postérieure à la décision")
    return rec


def capture(root,previous,session,kind,loader,*,clock=lambda:datetime.now(UTC)):
    record=read_receipt(root,session,kind)
    if record is not None:
        return record
    now=clock()
    if now<previous.close_at_utc:
        return None
    payload=loader(now) if now<session.open_at_utc else None
    at=clock()
    if at>=session.open_at_utc:
        payload=dict(status="NO_PREOPEN_SNAPSHOT",names=[],weights=[])
    if payload is None:
        return None
    rec=dict(day=str(session.session_date),source=kind,at=at.isoformat(),**payload)
    rec["fingerprint"]=pilot_journal.fingerprint(rec)
    return storage.freeze(source_path(root,session,kind),rec)


def capture_all(root,previous,session,*,clock=lambda:datetime.now(UTC),b_loader=load_b29,p_loader=load_p2,i_loader=load_iv):
    def attempt(kind,loader):
        try:
            return capture(root,previous,session,kind,loader,clock=clock)
        except Exception:
            LOG.exception("Capture E6 %s indisponible pour %s",kind,session.session_date)
            return None
    b=attempt("b29",lambda now:b_loader(previous,session,now))
    p=attempt("p2",lambda now:p_loader(previous,session,now,b))
    i=attempt("iv",lambda now:i_loader(session,now))
    return dict(b29=b,p2=p,iv=i)


def fused(b,i,index):
    first,second=(b,i) if index%2==0 else (i,b)
    out={}
    for j in range(max(len(first),len(second))):
        for group in (first,second):
            names=list(group)
            if j<len(names):
                s=names[j]
                out.setdefault(s,b[s] if s in b else i[s])
    return out


def targets(records,index):
    b=dict.fromkeys(records["b29"].get("names",[]),.2)
    p=dict(records["p2"].get("weights",[]))
    i=dict.fromkeys(records["iv"].get("names",[]),.2)
    return {"B29-E6":b,"IV-E6":i,"FUSION-E6":fused(b,i,index),
            "B29-P2-P4":p,"B29-P2-P4-MIXED":p,"IV-MIXED":i,
            "FUSION-P2-P4-MIXED":fused(p,i,index)}


def books():
    result={}
    for mode in MODES:
        cfg=winner_pilot_book.PilotSettings(sizing="P2-P4",mixed_protection=mode.endswith("MIXED"))
        for bp in FEES:
            result[mode,bp]=winner_pilot_book.Book(mode,cfg,CAPITAL,bp/10000,.065)
    return result


def fetch(session,symbols):
    # Bound provider request size for the seven independent books.
    names=sorted(symbols)
    bars,events={},[]
    for start in range(0,len(names),40):
        payload=prices.fetch(session,names[start:start+40])
        bars.update(payload["bars"])
        events.extend(payload["events"])
    unique={}
    for kind,e in events:
        unique[(kind,e.get("id") or json.dumps(e,sort_keys=True))]=[kind,e]
    return dict(bars=bars,events=list(unique.values()))


def corporate_dividends(payload,held,day):
    out=[]
    for kind,event in payload["events"]:
        names={event.get(k) for k in ("symbol","acquiree_symbol","source_symbol","old_symbol")}
        if not names&held:
            continue
        if kind!="cash_dividends" or not event.get("payable_date"):
            raise ValueError(f"Opération sur titres E6 à qualifier le {day}: {kind}")
        amount=float(event["rate"])
        pay=date.fromisoformat(event["payable_date"])
        if not isfinite(amount) or amount<=0 or pay<day:
            raise ValueError("Dividende E6 invalide")
        out.append((event["symbol"],amount,pay))
    return out


def settle(root,session,index,records,accounts,last,*,fetcher=fetch):
    day=session.session_date
    guides=targets(records,index)
    held=set().union(*(b.held for b in accounts.values()))
    symbols=held|set().union(*(g for g in guides.values()))|{"SPY"}
    fingerprint={k:sha(source_path(root,session,k)) for k in SOURCES}
    path=root/f"{day}.sip.json"
    if not path.exists():
        feed=fetcher(session,symbols)
        prices.quote_grid(session,feed,held)
        corporate_dividends(feed,held,day)
        storage.freeze(path,dict(signals=fingerprint,observed=datetime.now(UTC).isoformat(),**feed))
    payload=json.loads(path.read_bytes())
    if payload["signals"]!=fingerprint or set(payload["bars"])!=symbols:
        raise ValueError("Reçu prix E6 incompatible avec les signaux")
    n,tape,missing=prices.quote_grid(session,payload,held)
    opening={s:float(x[0,0]) for s,x in tape.items()}
    for s in held:
        if abs(opening[s]/last[s]-1)>.45:
            raise ValueError(f"Discontinuité SIP E6 {day} {s}")
    marks={s:float(x[-1,2]) for s,x in tape.items()}
    dividends=corporate_dividends(payload,held,day)
    for (mode,bp),book in accounts.items():
        guide=guides[mode]
        if book.mixed:
            guide={s:w*book.mixed.factor for s,w in guide.items()}
        offset=len(book.orders)
        book.settle(day,index,opening,tape,n,dividends,guide)
        if book.mixed:
            book.mixed.observe(book,marks["SPY"],{s:marks[s] for s in book.held})
        source_b={s for s,_ in records["p2"].get("weights",[])} if "P2-P4" in mode else set(records["b29"].get("names",[]))
        source_i=set(records["iv"].get("names",[])) if not mode.startswith("B29") else set()
        if mode.startswith("IV"):
            source_b=set()
        for order in book.orders[offset:]:
            if order["reason"]=="OPEN":
                s=order["symbol"]
                order["detector"]="BOTH" if s in source_b&source_i else "B29" if s in source_b else "IV"
    last.update(marks)
    return dict(day=str(day),b29=records["b29"]["status"],p2=records["p2"]["status"],iv=records["iv"]["status"],
                b29_n=len(records["b29"].get("names",[])),p2_n=len(records["p2"].get("weights",[])),
                iv_n=len(records["iv"].get("names",[])),overlap=len(set(records["b29"].get("names",[]))&set(records["iv"].get("names",[]))),
                active_overlap=len({s for s,_ in records["p2"].get("weights",[])}&set(records["iv"].get("names",[]))),
                missing_symbols=len(symbols-set(tape)),missing_bars=sum(missing.values()),
                spy_open=opening["SPY"],spy_close=marks["SPY"],sip_sha256=sha(path))


def stats(mode,bp,book):
    return dict(profile=mode,bp=bp,capital=book.nav,return_pct=100*(book.nav/CAPITAL-1),
                max_dd_pct=100*book.dd,closed=book.closed,stops=book.stops,
                win_pct=100*book.wins/book.closed if book.closed else None,fees=book.fees,
                financing=book.interest,positions=len(book.held),
                exposure_pct=100*book.exposure/book.bars if book.bars else 0.,
                mixed_active=book.mixed.active if book.mixed else False,
                buys=sum(o["reason"]=="OPEN" for o in book.orders))


def summarize(accounts,details,status,focus,reason=None):
    results=[stats(mode,bp,book) for (mode,bp),book in accounts.items()]
    counts={kind:sum(d[kind]=="NO_PREOPEN_SNAPSHOT" for d in details) for kind in SOURCES}
    complete=sum(all(d[k]!="NO_PREOPEN_SNAPSHOT" for k in SOURCES) for d in details)
    common=sum(d["b29"]!="NO_PREOPEN_SNAPSHOT" and d["p2"]!="NO_PREOPEN_SNAPSHOT" and d["iv"]=="FROZEN" for d in details)
    result=dict(status=status,focus=focus,updated=datetime.now(UTC).isoformat(),start=str(START),end=str(END),
                batch=BATCH,primary=PRIMARY,sessions=len(details),total_sessions=60,through=details[-1]["day"] if details else None,
                missing_sources=counts,complete_source_days=complete,common_eligible_days=common,
                iv_abstentions=sum(d["iv"]=="ABSTENTION_COUVERTURE" for d in details),
                p2_empty=sum(d["p2"]=="EMPTY_SELECTION" for d in details),
                incomplete_price_days=sum(bool(d["missing_bars"] or d["missing_symbols"]) for d in details),
                overlap=sum(d["overlap"] for d in details),accounts=results)
    if reason:
        result["reason"]=reason
    for bp in FEES:
        by={a["profile"]:a for a in results if a["bp"]==bp}
        result[f"delta_vs_B29_mixed_{bp}"]=by[PRIMARY]["return_pct"]-by["B29-P2-P4-MIXED"]["return_pct"]
        result[f"delta_vs_IV_mixed_{bp}"]=by[PRIMARY]["return_pct"]-by["IV-MIXED"]["return_pct"]
    return result


def run():
    OUT.mkdir(parents=True,exist_ok=True)
    logging.basicConfig(filename=OUT/"run.log",level=logging.INFO,encoding="utf-8",
                        format="%(asctime)s %(levelname)s %(message)s")
    with exclusive(OUT/"run.lock"):
        accounts=books()
        details,daily,last=[],[],{}
        status,focus="FINISHED",None
        try:
            plan(OUT)
            cal=get_market_calendar("US_EQ",allow_us_weekday_fallback=False)
            sessions=[s for s in cal.sessions(START-timedelta(days=14),END) if s.is_open]
            if sum(s.session_date>=START for s in sessions)!=60:
                raise ValueError("Calendrier E6 différent des 60 séances")
            # Capture before settling any older session, so delayed market data never
            # prevents timely recording of a new signal.
            now=datetime.now(UTC)
            for j,session in enumerate(sessions):
                if session.session_date>=START and sessions[j-1].close_at_utc<=now<session.open_at_utc:
                    capture_all(OUT,sessions[j-1],session)
            for j,session in enumerate(sessions):
                if session.session_date<START:
                    continue
                focus=str(session.session_date)
                records={k:read_receipt(OUT,session,k) for k in SOURCES}
                if datetime.now(UTC)<sessions[j-1].close_at_utc:
                    status="WAITING_FOR_WINDOW"
                    break
                if any(v is None for v in records.values()) and datetime.now(UTC)>=session.open_at_utc:
                    records=capture_all(OUT,sessions[j-1],session)
                if any(v is None for v in records.values()):
                    status="WAITING_FOR_SIGNALS"
                    break
                if datetime.now(UTC)<session.close_at_utc+timedelta(minutes=30):
                    status="WAITING_FOR_CLOSE"
                    break
                details.append(settle(OUT,session,len(details),records,accounts,last))
                daily.extend(dict(day=focus,**stats(mode,bp,book)) for (mode,bp),book in accounts.items())
            if details:
                storage.csv(OUT,"daily",daily)
                storage.csv(OUT,"sessions",details)
                orders=[dict(profile=mode,bp=bp,**o) for (mode,bp),book in accounts.items() for o in book.orders]
                if orders:
                    storage.csv(OUT,"orders",orders)
            result=summarize(accounts,details,status,focus)
            storage.save(OUT/"summary.json",result)
            LOG.info("E6 %s, %d séances valorisées",status,len(details))
            print(json.dumps(result,ensure_ascii=False))
        except Exception as exc:
            LOG.exception("E6 interrompu %s",focus)
            # Preserve the last successfully published ledger and clearly report interruption.
            storage.save(OUT/"status.json",dict(status="BLOCKED",focus=focus,updated=datetime.now(UTC).isoformat(),reason=type(exc).__name__))
            raise
        storage.save(OUT/"status.json",dict(status=status,focus=focus,updated=datetime.now(UTC).isoformat()))


if __name__=="__main__":
    run()
