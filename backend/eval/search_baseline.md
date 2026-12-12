# Search baseline (before tuning)

Date: 12 Dec 2026 · Chunks stored: 1,000 of 1,304 (infosys_fy25 only)
Settings: gemini-embedding-001, 768 dims, chunk 1,200 chars, overlap 150, top 5

| Question | Expected page | Rank of expected page | Top 5 pages returned |
| --- | --- | --- | --- |
| What was Infosys's profit for the year in FY25? | 276 (consolidated P&L) | 2 | 196, 276, 263, 30, 15 |
| What are Infosys's lease liabilities? | 212 | 1 | 212, 210, 211, 212, 211 |
| How many employees does Infosys have? | (unknown) | - | 134, 77, 78, 22, 149 |

## Observations
- Page 196 (likely the standalone P&L) outranked the consolidated P&L (276).
  Risk: the answer may quote the standalone profit. Tuning idea: prompt should
  prefer consolidated figures, or the question should say "consolidated".
- Same page returned twice (212, 211): duplicate chunks waste top-5 slots.
  Tuning idea: keep only the best chunk per page.
- Relevant summary pages (30 Board's report, 15 five-year summary) also rank high.