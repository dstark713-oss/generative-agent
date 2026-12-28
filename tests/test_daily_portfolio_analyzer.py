from __future__ import annotations
import tempfile,unittest
from pathlib import Path
import pandas as pd
from generative_agent.daily.portfolio_analyzer import _metrics,_read_portfolio_nav
class PortfolioAnalyzerTests(unittest.TestCase):
 def test_metrics_use_daily_returns_and_252_sessions(self):
  idx=pd.date_range("2025-01-01",periods=253,freq="B"); r=pd.Series([.001 if i%2==0 else -.0002 for i in range(253)],index=idx)
  m=_metrics(r); self.assertIsNotNone(m["sharpe_rf0"]); self.assertGreater(m["cagr"],0); self.assertLessEqual(m["mdd"],0); self.assertEqual(m["observations"],253)
 def test_reads_nav_as_returns(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/"nav.csv"; pd.DataFrame({"date":["2025-01-01","2025-01-02","2025-01-03"],"nav":[100,101,100]}).to_csv(p,index=False)
   r=_read_portfolio_nav(p); self.assertAlmostEqual(float(r.iloc[1]),-1/101,places=8)
if __name__=="__main__": unittest.main()
