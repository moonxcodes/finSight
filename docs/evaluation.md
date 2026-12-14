# FinSight evaluation

## Setup
- 20 questions on the Infosys FY25 annual report: 11 facts, 5 calculations,
  4 that should be refused (answer not in the report)
- Each answer is auto-checked for the expected figure and the cited page
  (`scripts/run_eval.py`; questions in `eval/questions.json`)
- Settings: gemini-embedding-001 (768 dims), 1,200-char chunks with 150 overlap,
  top 5 chunks, gemini-3.5-flash-lite for answers

## Results
| Metric | Baseline | Tuned v1 |
| --- | --- | --- |
| Answer accuracy | 93.8% | **100%** |
| Citation accuracy (cites the primary statement page) | 75.0% | 68.8% |
| Retrieval hit rate (primary page in top 5) | 81.2% | 81.2% |
| Refusal accuracy | 100% | 100% |
| Avg response time | 3.5 s | 3.5 s |

## What changed in tuned v1
1. Prompt rule: prefer consolidated figures unless the question asks for standalone
2. Prompt rule: allow simple arithmetic on figures from the excerpts
   (fixed the one baseline failure: profit growth %, where the model gave both
   figures but refused to calculate)
3. Retrieval keeps one chunk per page, so near-duplicates don't crowd out other pages

All three were changed together to save free-tier quota, so their effects aren't
measured separately. Answer accuracy improved; citation accuracy dropped by one
question, because the wider set of pages sometimes led the model to cite a summary
page instead of the primary financial statement.

## Note on citation and retrieval metrics
Key figures appear in several places in an annual report (five-year summary,
Board's report, financial statements). These metrics count only citations of the
primary statement page, so a "miss" can still be a correct answer from a summary page.

## What I learned
- 4 of the first 5 failures were errors in my test set: I had taken standalone
  figures (page 212) while FinSight correctly answered with consolidated ones
  (pages 326, 275). I verified against the consolidated balance sheet and
  corrected the tests before comparing.
- The model gave correct figures but refused to calculate growth until the prompt
  explicitly allowed arithmetic on excerpt numbers.

## Known limitations and next steps
- Small test set (20 questions, one report); HDFC Bank questions to be added
- Tables extract one value per line, separating labels from figures
- Free tier allows ~1,000 embeddings/day, limiting how many reports are indexed
- gemini-3.8-flash returned 503 "high demand" errors and took 10-90 s per answer;
  switched to gemini-3.5-flash-lite for speed (both runs above use the same model)
- Arithmetic is done by the LLM; moving it to a Python ratio tool (Day 6-7)
- Retrieval hit rate unchanged by tuning; next ideas: smaller chunks, reranking