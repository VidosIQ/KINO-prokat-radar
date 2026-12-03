# Saved PDF regression inputs

Six JSON fixtures preserve the words and cell geometry extracted from the main table of saved Fond Kino PDFs (weekends 45, 46, 48 and weeks 45, 46, 47 of 2026). Each includes the original PDF SHA256, reporting dates, published summary and independently checked gross/viewer expectations. The old report expectations are retained from the earlier verified extraction; the new tables were visually inspected and reconciled to their published totals.

The regression tests run without network access. They cover the merged, multiline title cell in the first row, all 72 gross/viewer pairs, certificate-based title matching, and rejection of wrong dates, corrupt totals and incomplete column geometry. Fixtures model pdfplumber output; they do not replace checking the real PDF extraction. Before this change was published, all six actual saved PDFs were parsed locally as well.

The original PDFs and visual checks are kept in the local project materials/trial-2026-11-23 and materials/pdf-parser-2026-12-03 directories outside this repository. No fixture is used as a fallback for live financial data.
