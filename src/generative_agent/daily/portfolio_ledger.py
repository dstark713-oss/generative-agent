"""Immutable allocation-event ledger and portfolio NAV reconstruction."""
from __future__ import annotations
import hashlib, json, sqlite3, math
from pathlib import Path
from typing import Any
import pandas as pd

CASH = "CASH"

def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def _connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    con=sqlite3.connect(path)
    con.execute("PRAGMA foreign_keys=ON")
    con.executescript("""
    CREATE TABLE IF NOT EXISTS portfolio_account(account_id INTEGER PRIMARY KEY CHECK(account_id=1),base_currency TEXT NOT NULL,initial_capital REAL NOT NULL CHECK(initial_capital>0),created_at_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS allocation_events(event_id INTEGER PRIMARY KEY AUTOINCREMENT,effective_date TEXT NOT NULL,weights_json TEXT NOT NULL,payload_sha256 TEXT NOT NULL UNIQUE,created_at_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
    CREATE INDEX IF NOT EXISTS idx_allocation_date ON allocation_events(effective_date,event_id);
    CREATE TABLE IF NOT EXISTS cash_flows(flow_id INTEGER PRIMARY KEY AUTOINCREMENT,effective_date TEXT NOT NULL,amount REAL NOT NULL,note TEXT NOT NULL DEFAULT '',created_at_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
    """)
    return con

def initialize_ledger(store: Path, initial_capital: float|None=None, base_currency: str="RUB") -> None:
    with _connect(store) as con:
        row=con.execute("SELECT initial_capital,base_currency FROM portfolio_account WHERE account_id=1").fetchone()
        if row is None:
            if initial_capital is None or initial_capital<=0: raise ValueError("First ledger initialization requires positive --initial-capital")
            con.execute("INSERT INTO portfolio_account(account_id,base_currency,initial_capital) VALUES(1,?,?)",(base_currency,float(initial_capital)))
        elif initial_capital is not None and (float(row[0])!=float(initial_capital) or row[1]!=base_currency):
            raise ValueError("Ledger account already exists; initial capital and currency are immutable")

def record_allocation(store: Path,effective_date: str,weights: dict[str,float],initial_capital: float|None=None,base_currency: str="RUB")->dict[str,Any]:
    initialize_ledger(store,initial_capital,base_currency)
    date=pd.Timestamp(effective_date).date().isoformat()
    normalized={str(k).upper():float(v) for k,v in weights.items()}
    if not normalized or any(not math.isfinite(v) or v<0 for v in normalized.values()): raise ValueError("Weights must be a non-empty mapping of finite non-negative numbers")
    total=sum(normalized.values())
    if abs(total-1.0)>1e-6: raise ValueError(f"Target weights must sum to 1.0; got {total:.10f}")
    normalized={k:v/total for k,v in sorted(normalized.items()) if v>0}
    digest=hashlib.sha256(_canonical({"effective_date":date,"weights":normalized}).encode()).hexdigest()
    with _connect(store) as con:
        con.execute("INSERT OR IGNORE INTO allocation_events(effective_date,weights_json,payload_sha256) VALUES(?,?,?)",(date,_canonical(normalized),digest))
        row=con.execute("SELECT event_id FROM allocation_events WHERE payload_sha256=?",(digest,)).fetchone()
        inserted=con.execute("SELECT changes()").fetchone()[0]
    return {"event_id":int(row[0]),"effective_date":date,"weights":normalized,"duplicate":not bool(inserted)}

def record_cash_flow(store: Path,effective_date: str,amount: float,note: str="")->int:
    if not math.isfinite(float(amount)) or float(amount)==0: raise ValueError("Cash flow must be finite and non-zero")
    with _connect(store) as con:
        cur=con.execute("INSERT INTO cash_flows(effective_date,amount,note) VALUES(?,?,?)",(pd.Timestamp(effective_date).date().isoformat(),float(amount),note))
        return int(cur.lastrowid)

def _load_price_series(data_dir: Path,series_id: str)->pd.Series:
    aliases={"GLDRUB_TOM":"gold_rub","CNYRUB_TOM":"cny_rub","RGBITR":"rgb_itr"}
    file_id=aliases.get(series_id.upper(),series_id.lower())
    path=data_dir/f"{file_id}_candles.parquet"
    if not path.exists(): raise FileNotFoundError(f"Missing price series for held asset {series_id}: {path}")
    frame=pd.read_parquet(path); date_col="begin" if "begin" in frame else "date"
    if date_col not in frame or "close" not in frame: raise ValueError(f"{path}: expected begin/date and close")
    dates=pd.to_datetime(frame[date_col],errors="coerce",utc=True).dt.tz_convert(None).dt.normalize()
    closes=pd.to_numeric(frame["close"],errors="coerce")
    clean=pd.DataFrame({"date":dates,"close":closes}).dropna().sort_values("date").drop_duplicates("date",keep="last")
    if clean.empty or (clean.close<=0).any(): raise ValueError(f"{path}: no valid positive closes")
    return clean.set_index("date").close.astype(float)

def build_portfolio_ledger(store: Path,data_dir: Path,output_dir: Path)->dict[str,Any]:
    with _connect(store) as con:
        account=con.execute("SELECT base_currency,initial_capital FROM portfolio_account WHERE account_id=1").fetchone()
        events=con.execute("SELECT event_id,effective_date,weights_json FROM allocation_events ORDER BY effective_date,event_id").fetchall()
        flows=con.execute("SELECT effective_date,amount,note FROM cash_flows ORDER BY effective_date,flow_id").fetchall()
    if account is None or not events: raise ValueError("Ledger account and at least one allocation event are required")
    asset_ids=sorted({a for _,_,raw in events for a in json.loads(raw) if a!=CASH})
    prices={sid:_load_price_series(data_dir,sid) for sid in asset_ids}
    start=pd.Timestamp(events[0][1])
    dates=sorted(d for d in (set(d for s in prices.values() for d in s.index if d>=start)|{pd.Timestamp(e[1]) for e in events}|{pd.Timestamp(f[0]) for f in flows}) if d>=start)
    if not dates: raise ValueError("No valuation dates available after first allocation")
    event_map={}
    for eid,d,raw in events: event_map.setdefault(pd.Timestamp(d),[]).append((eid,json.loads(raw)))
    flow_map={}
    for d,amount,_ in flows: flow_map[pd.Timestamp(d)]=flow_map.get(pd.Timestamp(d),0.0)+float(amount)
    units={}; last_prices={}; last_dates={}; cash=0.0; capital=float(account[1]); rows=[]; rebalances=[]
    for i,date in enumerate(dates):
        for sid in list(units):
            eligible=prices[sid].loc[prices[sid].index<=date]
            if not eligible.empty: last_prices[sid]=float(eligible.iloc[-1]); last_dates[sid]=eligible.index[-1]
        stale={sid:int((date-last_dates[sid]).days) for sid in units if sid in last_dates}
        if len(stale)!=len(units): raise ValueError(f"Cannot value held assets on {date.date()}: no prior close")
        flow=flow_map.get(date,0.0)
        nav=cash+sum(q*last_prices[sid] for sid,q in units.items())
        if i==0:
            nav=capital
            cash=capital
        if flow:
            adjusted_nav=nav+flow
            if nav<=0 or adjusted_nav<=0: raise ValueError(f"Cash flow would make NAV non-positive on {date.date()}")
            scale=adjusted_nav/nav
            units={sid:quantity*scale for sid,quantity in units.items()}
            cash*=scale
            nav=adjusted_nav
        applied=[]
        for eid,target in event_map.get(date,[]):
            nav=cash+sum(q*last_prices[sid] for sid,q in units.items())
            if i==0 and not units: nav=capital+flow; cash=nav
            if nav<=0: raise ValueError(f"Non-positive NAV at rebalance {date.date()}")
            new_units={}; new_cash=0.0
            for sid,w in target.items():
                value=nav*w
                if sid==CASH: new_cash+=value
                else:
                    eligible=prices[sid].loc[prices[sid].index<=date]
                    if eligible.empty: raise ValueError(f"No price for newly held {sid} on or before {date.date()}")
                    px=float(eligible.iloc[-1]); last_prices[sid]=px; last_dates[sid]=eligible.index[-1]; new_units[sid]=value/px
            units,cash=new_units,new_cash; applied.append(eid)
            rebalances.append({"date":date.date().isoformat(),"event_id":eid,"weights":target,"nav_at_rebalance":nav})
        nav=cash+sum(q*last_prices[sid] for sid,q in units.items())
        stale={sid:int((date-last_dates[sid]).days) for sid in units if sid in last_dates}
        values={sid:q*last_prices[sid] for sid,q in units.items()}
        weights={sid:v/nav for sid,v in values.items()} if nav else {}
        weights[CASH]=cash/nav if nav else 0.0
        rows.append({"date":date.date().isoformat(),"nav":nav,"external_cash_flow":flow,"stale_price_age_days":json.dumps(stale,sort_keys=True),"stale_assets":json.dumps([s for s,a in stale.items() if a>0]),"weights":json.dumps(weights,sort_keys=True),"rebalance_event_ids":applied})
    output_dir.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).to_csv(output_dir/"portfolio_nav.csv",index=False)
    (output_dir/"allocation_events.json").write_text(json.dumps(rebalances,ensure_ascii=False,indent=2),encoding="utf-8")
    summary={"base_currency":account[0],"initial_capital":capital,"first_allocation_date":events[0][1],"last_valuation_date":rows[-1]["date"],"allocation_event_count":len(events),"cash_flow_event_count":len(flows),"valuation_observations":len(rows),"held_instruments":asset_ids,"valuation_calendar":"union of native price dates for assets held plus allocation/cash-flow event dates","missing_price_policy":"latest close is explicitly marked stale with age; no interpolation; missing initial price blocks valuation","stale_mark_observations":sum(bool(row["stale_assets"] and json.loads(row["stale_assets"])) for row in rows),"max_stale_age_days":{sid:max((age.get(sid,0) for row in rows for age in [json.loads(row["stale_price_age_days"])]),default=0) for sid in asset_ids},"nav_file":str(output_dir/"portfolio_nav.csv")}
    (output_dir/"ledger_summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    return summary
