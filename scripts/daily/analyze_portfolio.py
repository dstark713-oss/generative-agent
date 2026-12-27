from __future__ import annotations
import argparse,json
from pathlib import Path
from generative_agent.daily.portfolio_analyzer import analyze_portfolio
ROOT=Path(__file__).resolve().parents[2]
def main()->int:
    parser=argparse.ArgumentParser(description="Compare portfolio history with MOEX total-return and equal-weight benchmarks")
    parser.add_argument("portfolio_csv",type=Path,help="CSV with date + nav or date + daily return")
    parser.add_argument("--data-dir",type=Path,default=ROOT/"data/interim")
    parser.add_argument("--output-dir",type=Path,default=ROOT/"data/daily/portfolio_report")
    args=parser.parse_args(); result=analyze_portfolio(args.portfolio_csv,args.data_dir,args.output_dir)
    print(json.dumps(result,ensure_ascii=False,indent=2)); print(f"Artifacts: {args.output_dir}"); return 0
if __name__=="__main__": raise SystemExit(main())
