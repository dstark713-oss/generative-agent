from __future__ import annotations
import json, tempfile, unittest
from pathlib import Path
from generative_agent.daily.forward_tester import _crps_ensemble, ingest_forecast

def valid_payload(forecast_id="f1"):
 return {"contract_version":"v0","forecast_id":forecast_id,"created_at":"2026-01-01T00:00:00Z","as_of":"2025-12-31T23:59:00Z","base_currency":"RUB","horizons_sessions":[5],"universe":[{"series_id":"imoex","role":"equity_index"}],"methodology":{"forecast_method":"synthetic test","evidence_sources":[],"uncertainty":{"aleatory":"test noise","epistemic":"test model uncertainty"}},"scenarios":[{"scenario_id":"base","description":"test scenario","probability":1.0,"paths":[{"series_id":"imoex","horizon_sessions":5,"return_quantiles":{"q05":-0.1,"q25":-0.05,"q50":0.0,"q75":0.05,"q95":0.1}}]}],"probability_checks":{"scenario_probability_sum":1.0}}

class ForwardTesterTests(unittest.TestCase):
 def test_forecast_vintage_is_immutable(self):
  payload=valid_payload()
  with tempfile.TemporaryDirectory() as tmp:
   source,store=Path(tmp)/"f.json",Path(tmp)/"scores.sqlite"; source.write_text(json.dumps(payload),encoding="utf-8")
   self.assertEqual(ingest_forecast(source,store),"f1"); payload["as_of"]="2026-01-01T00:00:00Z"; source.write_text(json.dumps(payload),encoding="utf-8")
   with self.assertRaisesRegex(ValueError,"immutable"): ingest_forecast(source,store)
 def test_rejects_bad_probability_sum(self):
  payload=valid_payload("f2"); payload["scenarios"][0]["probability"]=0.8; payload["probability_checks"]["scenario_probability_sum"]=0.8
  with tempfile.TemporaryDirectory() as tmp:
   source,store=Path(tmp)/"f.json",Path(tmp)/"scores.sqlite"; source.write_text(json.dumps(payload),encoding="utf-8")
   with self.assertRaisesRegex(ValueError,"schema"): ingest_forecast(source,store)
 def test_crps_respects_scenario_weights(self):
  self.assertAlmostEqual(_crps_ensemble([-1.0,1.0],[0.5,0.5],0.0),0.5)
  self.assertAlmostEqual(_crps_ensemble([-1.0,1.0],[0.9,0.1],0.0),0.82)
if __name__=="__main__": unittest.main()
