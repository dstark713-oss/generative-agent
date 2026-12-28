from __future__ import annotations
import argparse
from pathlib import Path
from generative_agent.daily.portfolio_ledger import record_cash_flow,build_portfolio_ledger
ROOT=Path(__file__).resolve().parents[2]
def main()->int:
    p=argparse.ArgumentParser(description="Record an external portfolio deposit or withdrawal")
    p.add_argument("--date",required=True); p.add_argument("--amount",required=True,type=float,help="Positive deposit, negative withdrawal")
    p.add_argument("--note",default=""); p.add_argument("--data-dir",type=Path,default=ROOT/"data/interim")
    p.add_argument("--store",type=Path,default=ROOT/"data/daily/portfolio.sqlite"); p.add_argument("--output-dir",type=Path,default=ROOT/"data/daily/portfolio")
    a=p.parse_args(); flow_id=record_cash_flow(a.store,a.date,a.amount,a.note)
    summary=build_portfolio_ledger(a.store,a.data_dir,a.output_dir)
    print({"cash_flow_id":flow_id,"ledger":summary}); return 0
if __name__=="__main__": raise SystemExit(main())
