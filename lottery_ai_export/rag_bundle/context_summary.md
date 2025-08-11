Washington State Mega Millions analysis bundle. Key artifacts:
- frequencies.json (global counts)
- anomalies.json (expected vs actual deviations)
- temporal_yearly.json/temporal_monthly.json/temporal_dow.json
- patterns_aggregate.json
- draws.jsonl (streaming per-draw records)

Questions to ask:
1) What non-trivial anomalies persist across format changes (e.g., 2014 shift)?
2) Are deviations clustered in ranges (e.g., 60–70) or time windows?
3) Which engineered features (sum, range, parity, consecutive) drive the anomalies?
4) What QC checks could validate or falsify these findings (data sparsity, scraper bias)?
5) If anomalies are real, what mechanisms (machine, reporting, rule changes) might explain them?

