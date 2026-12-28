from __future__ import annotations
import argparse,json
from pathlib import Path
from generative_agent.daily.portfolio_analyzer import analyze_portfolio
ROOT=Path(__file__).resolve().parents[2]
def main()->int:
    p=argparse.ArgumentParser(description="Analyze portfolio ledger and independent benchmark histories")
    p.add_argument("--nav",type=Path,default=ROOT/"data/daily/portfolio/portfolio_nav.csv")
    p.add_argument("--data-dir",type=Path,default=ROOT/"data/interim"); p.add_argument("--output-dir",type=Path,default=ROOT/"data/daily/portfolio_report")
    a=p.parse_args(); result=analyze_portfolio(a.nav,a.data_dir,a.output_dir)
    print(json.dumps(result,ensure_ascii=False,indent=2)); return 0
if __name__=="__main__": raise SystemExit(main())
