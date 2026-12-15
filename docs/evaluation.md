# FinSight evaluation

## Setup
- 20 questions on the Infosys FY25 annual report: 11 facts, 5 calculations,
  4 that should be refused (answer not in the report)
- Each answer is auto-checked for the expected figure and the cited page
  (`scripts/run_eval.py`; questions in `eval/questions.json`)
- Settings: gemini-embedding-001 (768 dims), 1,200-char chunks with 150 overlap,
  top 5 chunks, gemini-3.5-flash-lite for answers

## Results
| Metric | Baseline | Tuned v1 | Agent (avg of 3 runs) | Agent range |
| --- | --- | --- | --- | --- |
| Answer accuracy | 93.8% | 100% | **100%** | 100% in every run |
| Citation accuracy (primary statement page) | 75.0% | 68.8% | **79.2%** | 68.8-87.5% |
| Retrieval hit rate (primary page in top 5) | 81.2% | 81.2% | **87.5%** | 87.5% in every run |
| Refusal accuracy | 100% | 100% | **100%** | 100% in every run |
| Avg response time | 3.5 s | 3.5 s | 6.7 s | 5.0-8.1 s |

## What changed in each version
**Tuned v1** (fixed pipeline: retrieve 5 chunks, then answer)
1. Prompt rule: prefer consolidated figures unless the question asks for standalone
2. Prompt rule: allow simple arithmetic on figures from the excerpts (fixed the one
   baseline failure, where the model gave both figures but refused to calculate growth)
3. Retrieval keeps one chunk per page, so near-duplicates don't crowd out other pages

All three were changed together to save free-tier quota, so their effects aren't measured
separately. Answers improved; citation accuracy dropped by one question.

**Agent v1** (LangGraph ReAct agent)
- Two tools: `search_reports` (RAG retrieval) and `calculate_ratio` (exact Python maths
  for growth, margins, debt-to-equity, ROE)
- The LLM decides which tools to call and in what order
- Retrieval and citations improved because the agent writes its own search queries and
  searches again when the first results aren't enough (query rewriting)
- Trade-off: 2-3 LLM calls per question instead of 1, so answers are slower

**Agent v2**
- Added a `difference` option to `calculate_ratio`: in v1 the agent had no subtraction
  option, so for Q14 it used growth % and subtracted the figures itself

## Note on citation and retrieval metrics
Key figures appear in several places in an annual report (five-year summary, Board's report,
management discussion, financial statements). These metrics count only citations of the
primary statement page, so a "miss" can still be a correct answer from a summary page.
Example: for Q15 the agent cited the net margin as stated on page 76 (management
discussion) instead of recalculating it from page 276; the answer was correct.

## What I learned
- 4 of the first 5 failures were errors in my test set: I had taken standalone figures
  (page 212) while FinSight correctly answered with consolidated ones (pages 326, 275).
  I verified against the consolidated balance sheet and corrected the tests.
- The model gave correct figures but refused to calculate until the prompt explicitly
  allowed arithmetic on excerpt numbers.
- Tool descriptions guide the agent but aren't always followed exactly: for Q14 it passed
  the two figures in the opposite order from the docstring. Checking final answers
  (not individual steps) catches this.
- The agent is non-deterministic: the same question can lead to different tool calls
  between runs (Q15 calculated the margin in one run and quoted it from page 76 in another).
  The model ignores temperature settings, so I report agent metrics as a range over
  3 runs instead of a single number.

## Known limitations and next steps
- Small test set (20 questions, one report); HDFC Bank questions to be added
- Tables extract one value per line, separating labels from figures
- Free tier allows ~1,000 embeddings/day, limiting how many reports are indexed
- gemini-3.8-flash returned 503 "high demand" errors and took 10-90 s per answer;
  switched to gemini-3.5-flash-lite (all runs above use the same model)
- Retrieval hit rate is below 100%; next ideas: smaller chunks, reranking
- Prompt rules are followed most, not all, of the time (e.g. tool argument order)