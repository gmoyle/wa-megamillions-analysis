# Lottery AI Export

This folder contains normalized, AI-friendly datasets (CSV/JSON/JSONL) for GPT-style analysis.

## Files
- draws.csv: one row per draw with 5 main numbers + mega ball.
- draws.jsonl: one JSON object per line for streaming/RAG pipelines.
- frequencies.json: overall frequency counts for main numbers and mega balls.
- draw_features.csv: engineered features per draw (even_count, low_count, sums, ranges, consecutive flags).
- patterns_aggregate.json: aggregate counts for key patterns and sum buckets.
- temporal_yearly.json / temporal_monthly.json / temporal_dow.json: temporal aggregates.
- anomalies.json: expected-vs-actual deviations for each number.
- predictions.json: generated prediction sets.

## Schema
draws.csv columns: draw_date (YYYY-MM-DD), n1..n5 (sorted), mega_ball.
draw_features.csv columns: draw_date, even_count, low_count, has_consecutive_pair (0/1), has_consecutive_triplet (0/1), sum, range.

## Notes for GPT
- Prefer draws.jsonl for chunked ingestion.
- Use frequencies.json and anomalies.json for quick outlier scanning.
- Combine temporal_* files to reason about regime changes (e.g., 2014 format shift).

## Summary
{
  "draw_count": 1663,
  "date_range": {
    "start": "2002-09-10",
    "end": "2024-12-31"
  }
}