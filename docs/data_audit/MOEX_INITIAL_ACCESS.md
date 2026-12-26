# MOEX Initial Data Access Assessment

Assessment date: 2026-12-26.

## Initial instrument map

| Research series | SECID | ISS engine / market | Initial access expectation |
|---|---|---|---|
| IMOEX | IMOEX | stock / index | Public historical index data |
| RGBI | RGBI | stock / index | Public historical index data |
| Gold / RUB | GLDRUB_TOM | currency / selt | Historical security data may require subscription |
| CNY / RUB | CNYRUB_TOM | currency / selt | Historical security data may require subscription |

The exact SECID, market and board availability must be confirmed by the live metadata probe. Registry values are initial hypotheses, not a substitute for exchange instrument-master validation.

## Access distinction

MOEX ISS documentation states that historical index data is publicly available, while historical data for securities is subscription-controlled. Live/delayed market data has a separate access policy. This means the first reproducible public historical batch is expected to cover IMOEX and RGBI; the two currency-market instruments must be probed for actual entitlement.

Official references:
- [MOEX ISS response format and historical data access](https://docshub.moex.com/docs/protocols/ISS/developer_guide/response_format)
- [MOEX ISS request/reference principles](https://docshub.moex.com/docs/protocols/ISS/developer_guide/reference_principles)
- [MOEX ISS Python client example](https://docshub.moex.com/docs/protocols/ISS/developer_guide/example_iss_simple_client)

## Important limitations

- This is an access assessment, not a completed data download.
- The downloader has not been executed on the owner's local machine.
- Do not interpret an HTTP denial as a missing market observation.
- Do not substitute Yahoo Finance, broker exports or another vendor without recording a source change and validating its methodology.
- The initial index series may be price indices rather than total-return indices. Verify index methodology and return type before using them in portfolio simulations.
- RGBI is an index-level representation, not a directly investable bond portfolio.
- Gold/ruble and CNY/ruble instrument quotation conventions, boards, sessions and historical continuity must be verified before modelling.
