from __future__ import annotations
import argparse,json
from pathlib import Path
from generative_agent.daily.portfolio_ledger import record_allocation,build_portfolio_ledger
ROOT=Path(__file__).resolve().parents[2]
def main()->int:
    p=argparse.ArgumentParser(description="Record allocation weights and rebuild portfolio NAV")
    p.add_argument("--date",required=True); p.add_argument("--weights",required=True,help='JSON mapping, e.g. {"MCFTR":0.5,"CASH":0.5}')
    p.add_argument("--initial-capital",type=float); p.add_argument("--currency",default="RUB")
    p.add_argument("--data-dir",type=Path,default=ROOT/"data/interim"); p.add_argument("--store",type=Path,default=ROOT/"data/daily/portfolio.sqlite"); p.add_argument("--output-dir",type=Path,default=ROOT/"data/daily/portfolio")
    a=p.parse_args(); event=record_allocation(a.store,a.date,json.loads(a.weights),a.initial_capital,a.currency)
    summary=build_portfolio_ledger(a.store,a.data_dir,a.output_dir)
    print(json.dumps({"allocation_event":event,"ledger":summary},ensure_ascii=False,indent=2)); return 0
if __name__=="__main__": raise SystemExit(main())
