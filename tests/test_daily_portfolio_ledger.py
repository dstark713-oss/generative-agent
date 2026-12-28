from __future__ import annotations
import tempfile,unittest
from pathlib import Path
import pandas as pd
from generative_agent.daily.portfolio_ledger import record_allocation,build_portfolio_ledger
class PortfolioLedgerTests(unittest.TestCase):
 def test_records_weights_and_builds_nav(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); data=root/"data"; data.mkdir(); store=root/"p.sqlite"
   pd.DataFrame({"begin":["2025-01-02","2025-01-03","2025-01-06"],"close":[10.,11.,12.]}).to_parquet(data/"asset_a_candles.parquet",index=False)
   record_allocation(store,"2025-01-02",{"ASSET_A":.8,"CASH":.2},1000)
   record_allocation(store,"2025-01-03",{"ASSET_A":.5,"CASH":.5})
   record_allocation(store,"2025-01-03",{"ASSET_A":.5,"CASH":.5})
   result=build_portfolio_ledger(store,data,root/"out")
   self.assertEqual(result["allocation_event_count"],2)
   nav=pd.read_csv(root/"out"/"portfolio_nav.csv")
   self.assertEqual(len(nav),3); self.assertGreater(nav.iloc[-1]["nav"],nav.iloc[0]["nav"])
 def test_rejects_bad_weight_sum(self):
  with tempfile.TemporaryDirectory() as tmp:
   with self.assertRaisesRegex(ValueError,"sum to 1.0"): record_allocation(Path(tmp)/"p.sqlite","2025-01-01",{"A":.8},100)
if __name__=="__main__": unittest.main()
