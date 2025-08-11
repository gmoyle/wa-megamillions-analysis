# RAG bundle for feeding to an LLM

This folder contains compact, high-signal files suitable for GPT-style analysis:

- context_summary.md: Short human-readable overview and questions to ask
- anomalies.json: Expected-vs-actual deviations for each number
- frequencies.json: Frequency counts for main and mega numbers
- temporal_yearly.json, temporal_monthly.json, temporal_dow.json
- patterns_aggregate.json: Pattern counts, sum buckets
- draws.jsonl: streaming, one draw per line

Suggested system prompt (system_prompt.txt):
You are a forensic lottery data analyst. You are given historical Mega Millions draws from Washington State and precomputed aggregates. Your goal is to:
- Identify unusual structures, regime shifts, or artifacts beyond common heuristics.
- Propose cross-checks, error diagnostics, and data validation tests.
- Generate hypotheses and experiment designs to test non-obvious correlations.
- Avoid gambler’s fallacy: treat draws as independent events unless evidence suggests otherwise.
- Output: key anomalies, likely causes, and concrete next steps for validation.


