from __future__ import annotations
import tempfile,unittest
from pathlib import Path
import pandas as pd
from generative_agent.daily.portfolio_analyzer import _metrics,_read_portfolio
class PortfolioAnalyzerTests(unittest.TestCase):
 def test_metrics_use_daily_returns_and_252_sessions(self):
  index=pd.date_range("2025-01-01",periods=253,freq="B"); returns=pd.Series([0.001 if i%2==0 else -0.0002 for i in range(253)],index=index); result=_metrics(returns)
  self.assertIsNotNone(result["sharpe_rf0"]); self.assertGreater(result["cagr"],0); self.assertLessEqual(result["mdd"],0); self.assertEqual(result["observations"],253)
 def test_reads_nav_as_daily_returns(self):
  with tempfile.TemporaryDirectory() as tmp:
   path=Path(tmp)/"portfolio.csv"; pd.DataFrame({"date":["2025-01-01","2025-01-02","2025-01-03"],"nav":[100,101,100]}).to_csv(path,index=False)
   values=_read_portfolio(path); self.assertAlmostEqual(float(values.iloc[1]),-1/101,places=8)
if __name__=="__main__": unittest.main()
