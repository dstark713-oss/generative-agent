# Working Probability Input JSONs

Place owner/reasoning-approved working forecast payloads here, named by forecast vintage, for example:

`forecast_2026-12-28T120000Z_v0.json`

These are the only external inputs supplied to the Joint Future Generator. The JSON must validate against `schemas/probability_input/v0.schema.json`. Do not place EDA reports, source datasets, feature panels or other research artifacts here. Keep reusable schema examples under `examples/probability_input/`.

Each forecast file is an immutable vintage after it is used by a generation run. Create a new file and forecast ID for a revised forecast; do not overwrite a consumed vintage.
