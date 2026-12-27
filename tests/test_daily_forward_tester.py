from __future__ import annotations
import json, tempfile, unittest
from pathlib import Path
from generative_agent.daily.forward_tester import _crps_ensemble, ingest_forecast
class ForwardTesterTests(unittest.TestCase):
 def test_forecast_vintage_is_immutable(self):
  payload={"contract_version":"v0","forecast_id":"f1","created_at":"2026-01-01T00:00:00Z","as_of":"2025-12-31T23:59:00Z","horizons_sessions":[5],"universe":[{"series_id":"imoex"}],"scenarios":[{"scenario_id":"base","probability":1.0,"paths":[]}]}
  with tempfile.TemporaryDirectory() as tmp:
   source,store=Path(tmp)/"f.json",Path(tmp)/"scores.sqlite"; source.write_text(json.dumps(payload),encoding="utf-8")
   self.assertEqual(ingest_forecast(source,store),"f1"); payload["as_of"]="2026-01-01T00:00:00Z"; source.write_text(json.dumps(payload),encoding="utf-8")
   with self.assertRaisesRegex(ValueError,"immutable"): ingest_forecast(source,store)
 def test_rejects_bad_probability_sum(self):
  payload={"contract_version":"v0","forecast_id":"f2","created_at":"2026-01-01T00:00:00Z","as_of":"2025-12-31T23:59:00Z","horizons_sessions":[5],"universe":[{"series_id":"imoex"}],"scenarios":[{"scenario_id":"base","probability":0.8,"paths":[]}]}
  with tempfile.TemporaryDirectory() as tmp:
   source,store=Path(tmp)/"f.json",Path(tmp)/"scores.sqlite"; source.write_text(json.dumps(payload),encoding="utf-8")
   with self.assertRaisesRegex(ValueError,"sum"): ingest_forecast(source,store)
 def test_crps_respects_scenario_weights(self):
  self.assertAlmostEqual(_crps_ensemble([-1.0,1.0],[0.5,0.5],0.0),0.5)
  self.assertAlmostEqual(_crps_ensemble([-1.0,1.0],[0.9,0.1],0.0),0.82)
if __name__=="__main__": unittest.main()
