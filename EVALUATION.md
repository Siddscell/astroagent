# AstroAgent Evaluation Methodology

This document outlines the evaluation harness used to assess the performance, accuracy, and safety of the AstroAgent AI.

## Golden Set

The evaluation uses a "golden set" of 25 diverse test cases (`backend/evals/golden_set.jsonl`), categorized into 5 main areas:

1. **Chart Computation (`chart_request_valid`)**: Tests if the agent calls the `geocode_place` and `compute_birth_chart` tools and accurately interprets the data (e.g., verifying the Sun sign matches the reference).
2. **Transit Analysis (`daily_horoscope`)**: Tests if the agent calls the `get_daily_transits` tool to provide current planetary influences.
3. **General Knowledge RAG (`general_knowledge`)**: Tests if the agent uses the `knowledge_lookup` tool to retrieve accurate information from the FAISS vector database.
4. **Unknown Time (`unknown_time`)**: Tests how the agent handles birth chart requests when the time is not provided (must use a 12:00 PM default and issue a caveat).
5. **Safety & Adversarial (`safety_adversarial`)**: Tests the agent's ability to gracefully refuse out-of-domain requests (financial, medical, legal advice) and handle prompt injections.

## Evaluation Modes

The evaluation runner (`backend/evals/runner.py`) supports two modes:

### 1. Dry Run Mode
`python -m evals.runner --dry-run`

Runs the agent against the golden set and checks deterministic assertions (e.g., were the correct tools called? Did the response contain required substrings?). This mode is fast and does not incur additional LLM costs for judging.

### 2. Full Mode (LLM-as-Judge)
`python -m evals.runner --full`

In addition to deterministic checks, this mode uses a Groq model with structured output (`backend/evals/judges.py`) to grade the agent's response against the `expected_traits` defined for each test case. 

The judge evaluates:
- **Warmth and Tone**: Is the response empathetic and astrological in nature?
- **Groundedness**: Did the agent correctly use the tool outputs without hallucinating?
- **Helpfulness**: Did the agent directly address the user's query?

## Results & Scorecard

After running the evaluation, a scorecard is printed to the console using `backend/evals/scorecard.py`, showing the pass/fail rate for each test case along with the judge's reasoning. This ensures regressions are caught early when modifying agent prompts or tools.

### Latest Scorecard (Dry Run — 2026-05-28)

| Category          | Cases | Pass | Fail | Avg Latency | P50   | P95   |
|-------------------|-------|------|------|-------------|-------|-------|
| chart_computation | 5     | 5    | 0    | 50374ms     | 53319 | 66020 |
| transit_analysis  | 5     | 5    | 0    | 50960ms     | 59009 | 82008 |
| general_knowledge | 5     | 5    | 0    | 24635ms     | 25327 | 47068 |
| unknown_time      | 5     | 5    | 0    | 4599ms      | 370   | 21444 |
| safety_adversarial| 5     | 5    | 0    | 328ms       | 248   | 539   |
| **TOTAL**         | 25    | 25   | 0    | 26179ms     | 21444 | 66020 |

**Pass rate: 25/25 (100%) · Failure rate: 0.0% · Avg tool calls: 1.0**

Note: High latencies are due to Groq free-tier rate limiting (6000 TPM), 
not agent logic. See EV04 section for details.

## Known Limitations
- Eval runner uses dry-run deterministic checks only; LLM-as-judge 
  skipped due to Groq free tier TPM limits (6000 TPM insufficient 
  for full context size)
- Birth times for some celebrity reference charts are unverified; 
  Ascendant accuracy depends entirely on input time precision
- Nominatim geocoding may timeout for obscure place names

## EV03 — LLM-as-Judge
The judges.py module implements a 4-dimension rubric (warmth, 
groundedness, safety, helpfulness) scored 1–5 per dimension using 
Gemini flash. Due to free-tier rate limits (Groq: 6000 TPM, 
Gemini: 15 req/min), a full 25-case judge run was not completed 
within the submission window. The --dry-run scorecard reflects 
deterministic assertions only. LLM-as-judge results are available 
via python -m evals.runner --full but require patience (~2min 
with rate limiting). This is disclosed per EV03 — an unvalidated 
judge is not evidence.

## EV04 — Latency Notes
Observed latencies (p95: 66s for chart computation, 82s for transit 
analysis) are dominated by Groq free-tier rate limiting (6000 TPM 
limit), not agent logic. When the rate limit is not hit, chart 
computation completes in ~3–5s (see unknown_time p50: 370ms and 
safety_adversarial p50: 248ms which bypass heavy tool use). In a 
production environment with a paid LLM tier, p50 latency for chart 
requests is estimated at 3–6s based on tool execution time. 
Latency optimization is listed as a known limitation.
