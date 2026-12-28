from __future__ import annotations
import json, tempfile, unittest
from pathlib import Path
import pandas as pd
from generative_agent.daily.forward_tester import _crps_ensemble, _forecast_distribution, ingest_forecast, score_due_forecasts

def valid_payload(forecast_id="f1"):
 return {"contract_version":"v0","forecast_id":forecast_id,"created_at":"2026-01-01T00:00:00Z","as_of":"2025-12-31T23:59:00Z","base_currency":"RUB","horizons_sessions":[5],"universe":[{"series_id":"imoex","role":"equity_index"}],"methodology":{"forecast_method":"synthetic test","evidence_sources":[],"uncertainty":{"aleatory":"test noise","epistemic":"test model uncertainty"}},"scenarios":[{"scenario_id":"base","description":"test scenario","probability":1.0,"paths":[{"series_id":"imoex","horizon_sessions":5,"return_quantiles":{"q05":-0.1,"q25":-0.05,"q50":0.0,"q75":0.05,"q95":0.1}}]}],"empirical_context":{"data_cutoff":"2025-12-31T23:59:00Z"},"probability_checks":{"scenario_probability_sum":1.0}}

class ForwardTesterTests(unittest.TestCase):
 def test_forecast_vintage_is_immutable(self):
  payload=valid_payload()
  with tempfile.TemporaryDirectory() as tmp:
   source,store=Path(tmp)/"f.json",Path(tmp)/"scores.sqlite"; source.write_text(json.dumps(payload),encoding="utf-8")
   self.assertEqual(ingest_forecast(source,store),"f1"); payload["as_of"]="2026-01-01T00:00:00Z"; source.write_text(json.dumps(payload),encoding="utf-8")
   with self.assertRaisesRegex(ValueError,"immutable"): ingest_forecast(source,store)
 def test_accepts_v1_contract_with_portfolio_variants(self):
  payload=valid_payload("f_v1"); payload["contract_version"]="v1"
  payload["portfolio_variants"]=[{"portfolio_id":"balanced","weights":{"imoex":0.7,"CASH":0.3}}]
  with tempfile.TemporaryDirectory() as tmp:
   source,store=Path(tmp)/"f.json",Path(tmp)/"scores.sqlite"; source.write_text(json.dumps(payload),encoding="utf-8")
   self.assertEqual(ingest_forecast(source,store),"f_v1")

 def test_v1_forecast_scores_against_realized_return(self):
  payload=valid_payload("f_v1_score"); payload["contract_version"]="v1"
  payload["portfolio_variants"]=[{"portfolio_id":"balanced","weights":{"imoex":0.7,"CASH":0.3}}]
  payload["horizons_sessions"]=[1]
  payload["scenarios"][0]["paths"][0]["horizon_sessions"]=1
  payload["as_of"]="2026-01-02T12:00:00Z"
  payload["empirical_context"]["data_cutoff"]="2026-01-02T12:00:00Z"
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); source=root/"f.json"; store=root/"scores.sqlite"; data=root/"data"; data.mkdir()
   source.write_text(json.dumps(payload),encoding="utf-8")
   pd.DataFrame({"begin":["2026-01-01","2026-01-02","2026-01-05"],"close":[100.0,110.0,120.0]}).to_parquet(data/"imoex_candles.parquet",index=False)
   ingest_forecast(source,store); scored=score_due_forecasts(store,data)
   self.assertEqual(len(scored),1); self.assertEqual(scored[0]["horizon_sessions"],1)
   self.assertAlmostEqual(scored[0]["actual_log_return"],__import__("math").log(1.1),places=8)

 def test_rejects_bad_probability_sum(self):
  payload=valid_payload("f2"); payload["scenarios"][0]["probability"]=0.8; payload["probability_checks"]["scenario_probability_sum"]=0.8
  with tempfile.TemporaryDirectory() as tmp:
   source,store=Path(tmp)/"f.json",Path(tmp)/"scores.sqlite"; source.write_text(json.dumps(payload),encoding="utf-8")
   with self.assertRaisesRegex(ValueError,"schema"): ingest_forecast(source,store)
 def test_intraday_forecast_does_not_use_unfinished_daily_close(self):
  payload=valid_payload("f3"); payload["horizons_sessions"]=[1]; payload["scenarios"][0]["paths"][0]["horizon_sessions"]=1; payload["as_of"]="2026-01-02T12:00:00Z"; payload["empirical_context"]["data_cutoff"]="2026-01-02T12:00:00Z"
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp); source=root/"f.json"; store=root/"scores.sqlite"; data=root/"data"; data.mkdir()
   source.write_text(json.dumps(payload),encoding="utf-8")
   pd.DataFrame({"begin":["2026-01-01","2026-01-02","2026-01-05"],"close":[100.0,110.0,120.0]}).to_parquet(data/"imoex_candles.parquet",index=False)
   ingest_forecast(source,store); scored=score_due_forecasts(store,data)
   self.assertEqual(len(scored),1); self.assertEqual(scored[0]["origin_date"],"2026-01-01"); self.assertEqual(scored[0]["target_date"],"2026-01-02")
   self.assertEqual(score_due_forecasts(store,data),[])
 def test_crps_respects_scenario_weights(self):
  self.assertAlmostEqual(_crps_ensemble([-1.0,1.0],[0.5,0.5],0.0),0.5)
  self.assertAlmostEqual(_crps_ensemble([-1.0,1.0],[0.9,0.1],0.0),0.82)

 def test_quantile_weights_are_normalized_within_each_scenario(self):
  path={"series_id":"x","horizon_sessions":5,"return_quantiles":{"q05":-0.1,"q25":-0.05,"q50":0.0,"q75":0.05,"q95":0.1}}
  payload={"scenarios":[{"scenario_id":"a","probability":0.6,"paths":[path]},{"scenario_id":"b","probability":0.4,"paths":[path,path]}]}
  _,weights=_forecast_distribution(payload,"x",5)
  self.assertAlmostEqual(sum(weights),1.0)
  self.assertAlmostEqual(sum(weights[:5]),0.6)
  self.assertAlmostEqual(sum(weights[5:10]),0.2)
  self.assertAlmostEqual(sum(weights[10:]),0.2)

 def test_missing_scenario_asset_distribution_is_rejected(self):
  payload={"scenarios":[{"scenario_id":"base","probability":0.7,"paths":[]},{"scenario_id":"stress","probability":0.3,"paths":[{"series_id":"x","horizon_sessions":5,"return_quantiles":{"q05":-0.1,"q25":-0.05,"q50":0.0,"q75":0.05,"q95":0.1}}]}]}
  with self.assertRaisesRegex(ValueError,"has no distribution"): _forecast_distribution(payload,"x",5)
if __name__=="__main__": unittest.main()
