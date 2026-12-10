# Where the financial statements are

All are consolidated statements (Ind AS for Infosys). Page = PDF page number
(what a PDF viewer shows), not the number printed on the page.

| Report | P&L page | Balance sheet page | Status |
| --- | --- | --- | --- |
| infosys_fy25 | 276 | 274-275 | confirmed |
| infosys_fy24 | 272 | 270-271 | confirmed |
| hdfcbank_fy25 | 442 | 441 | confirmed |
| hdfcbank_fy24 | 413 | 412 | confirmed |

## Key figures (₹ crore) - answers for the eval set
| Company | Line item | FY25 | FY24 | FY23 | Source |
| --- | --- | --- | --- | --- | --- |
| Infosys | Profit for the year | 26,750 | 26,248 | 24,108 | infosys_fy25 p276, infosys_fy24 p272 |
| HDFC Bank | Consolidated net profit before minority interest | 73,440.17 | 65,446.50 | 46,148.70 | hdfcbank_fy25 p442, hdfcbank_fy24 p413 |

Cross-check: each FY24 figure matches in both reports (Infosys 26,248; HDFC Bank 65,446.50).

## Extraction results (Day 2)
| Report | Total pages | Kept with text |
| --- | --- | --- |
| hdfcbank_fy24 | 585 | 570 |
| hdfcbank_fy25 | 590 | 583 |
| infosys_fy24 | 352 | 348 |
| infosys_fy25 | 369 | 366 |
| Total | | 1,867 |

## Notes
- PDF page numbers differ from printed page numbers. infosys_fy25 PDF page 276 is
  printed as 304 (offset 28); hdfcbank_fy25 PDF page 442 is printed as 447 (offset 5).
  FinSight cites PDF page numbers.
- Tables extract as one value per line: a label, then its figures on the next lines
  (e.g. "Profit for the year" / 26,750 / 26,248). Seen on infosys_fy25 page 212 too.
- HDFC Bank headings extract letter-spaced ("c o n s o l i d at e d b a l a n c e
  s h e e t"), so exact-phrase search misses them. Semantic search should cope better.
- Search for statement titles also hits the Board's report (Infosys pp. 29-31),
  schedules (HDFC pp. 424, 453) and notes (Infosys FY24 p. 338).

## How HDFC Bank's statements differ from Infosys's
- P&L starts with "Interest earned", not "Revenue from operations": a bank's main
  income is interest on loans.
- Profit is reported "before minority interest": HDFC Bank owns subsidiaries that
  are partly owned by others, so part of the group profit belongs to them.
- Balance sheet uses "Capital and liabilities" (including customer deposits) and
  "Assets" (including advances, the loans it has given), not "Equity and liabilities".
- Most line items are broken down in numbered "Schedules" on later pages.