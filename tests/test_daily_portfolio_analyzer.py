from __future__ import annotations
import tempfile,unittest
from pathlib import Path
import pandas as pd
from generative_agent.daily.portfolio_analyzer import _metrics,_read_portfolio_nav,analyze_portfolio
class PortfolioAnalyzerTests(unittest.TestCase):
 def test_metrics_use_daily_returns_and_252_sessions(self):
  idx=pd.date_range("2025-01-01",periods=253,freq="B"); r=pd.Series([.001 if i%2==0 else -.0002 for i in range(253)],index=idx)
  m=_metrics(r); self.assertIsNotNone(m["sharpe_rf0"]); self.assertGreater(m["cagr"],0); self.assertLessEqual(m["mdd"],0); self.assertEqual(m["observations"],253)
 def test_reads_nav_as_returns(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/"nav.csv"; pd.DataFrame({"date":["2025-01-01","2025-01-02","2025-01-03"],"nav":[100,101,100]}).to_csv(p,index=False)
   r=_read_portfolio_nav(p); self.assertAlmostEqual(float(r.iloc[1]),-1/101,places=8)
 def test_cash_flows_are_excluded_from_investment_return(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/"nav.csv"
   pd.DataFrame({"date":["2025-01-01","2025-01-02","2025-01-03"],"nav":[100,110,121],"external_cash_flow":[0,10,0]}).to_csv(p,index=False)
   r=_read_portfolio_nav(p)
   self.assertAlmostEqual(float(r.iloc[0]),0.0,places=8)
   self.assertAlmostEqual(float(r.iloc[1]),0.1,places=8)

 def test_equal_weight_reference_uses_owner_defined_four_legs(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); data=root/"data"; data.mkdir(); out=root/"out"
   dates=["2025-01-02","2025-01-03","2025-01-06","2025-01-07"]
   series={"mcftr":[100.,101.,102.,103.],"rgb_itr":[100.,100.5,101.,101.5],"cny_rub":[10.,10.1,10.2,10.3],"gold_rub":[5000.,5050.,5100.,5150.]}
   for name,values in series.items():
    pd.DataFrame({"begin":dates,"close":values}).to_parquet(data/f"{name}_candles.parquet",index=False)
   pd.DataFrame({"date":dates,"nav":[100.,101.,102.,103.]}).to_csv(root/"nav.csv",index=False)
   result=analyze_portfolio(root/"nav.csv",data,out)
   self.assertIn("EqualWeight_4Series",result["independent_native_history_metrics"])
   self.assertIn("EqualWeight_4Series",result["portfolio_window_comparisons"])
   self.assertEqual(result["independent_native_history_metrics"]["EqualWeight_4Series"]["observations"],3)

 def test_late_starting_asset_keeps_its_own_history(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); data=root/"data"; data.mkdir(); out=root/"out"
   pd.DataFrame({"begin":["2025-01-02","2025-01-03","2025-01-06"],"close":[100.,110.,121.]}).to_parquet(data/"btc_candles.parquet",index=False)
   pd.DataFrame({"date":["2025-01-02","2025-01-03","2025-01-06"],"nav":[100.,105.,110.]}).to_csv(root/"nav.csv",index=False)
   result=analyze_portfolio(root/"nav.csv",data,out)
   self.assertEqual(result["independent_native_history_metrics"]["BTC"]["observations"],2)
   self.assertIn("BTC",result["portfolio_window_comparisons"])

if __name__=="__main__": unittest.main()
