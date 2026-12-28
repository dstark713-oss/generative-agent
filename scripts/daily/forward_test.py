from __future__ import annotations
import argparse,json
from pathlib import Path
from generative_agent.daily.forward_tester import export_score_summary,ingest_forecast,score_due_forecasts
ROOT=Path(__file__).resolve().parents[2]
def main()->int:
    parser=argparse.ArgumentParser(description="Ingest immutable forecast vintage and score matured horizons")
    parser.add_argument("--forecast",type=Path,help="Probability Input Contract v0 JSON")
    parser.add_argument("--data-dir",type=Path,default=ROOT/"data/interim")
    parser.add_argument("--store",type=Path,default=ROOT/"data/daily/forward_test.sqlite")
    parser.add_argument("--summary",type=Path,default=ROOT/"data/daily/score_summary.csv")
    args=parser.parse_args()
    if args.forecast: print(json.dumps({"ingested_forecast_id":ingest_forecast(args.forecast,args.store)}))
    scored=score_due_forecasts(args.store,args.data_dir); export_score_summary(args.store,args.summary)
    print(json.dumps({"new_scores":scored,"summary_csv":str(args.summary)},ensure_ascii=False,indent=2)); return 0
if __name__=="__main__": raise SystemExit(main())
