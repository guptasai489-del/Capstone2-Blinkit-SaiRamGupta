# E4. AI-Use Log

AI assistance (Gemini, free tier) was used for code drafting, SQL structuring, and documentation formatting. Every number, row count, SQL result, and statistical check was executed locally on Windows PowerShell using Python/pandas and SQLite, and verified against the project brief checkpoints before recording.

| Tool | Task | Prompt Summary | What It Got Wrong | What You Changed |
| :--- | :--- | :--- | :--- | :--- |
| Gemini | A1–A3 | Draft `clean.py` and `sql/01_baseline.sql` matching brief rules | Initially skipped `A4` stakeholders section before moving to Part B | Added `A4` grid, Ask/Need/Build table, and need sentence to `README.md` |
| Gemini | B1–B5 | Draft day-part/cluster SQL and `analysis.py` for CIs | Markdown preview formatting flattened tables on first paste | Re-pasted using clean raw Markdown code block and verified preview |
| Gemini | C1–C3 | Draft `dashboard_spec.md` in text-only format | None — numbers matched local SQL and pandas outputs | Verified every figure against terminal run outputs |
| Gemini | D1–D3 | Draft `pipeline.py`, D1 prompt, and D2 8-error audit | None — pipeline matched A1/A3 checkpoints | Executed `python pipeline.py` locally and confirmed outputs |
| Gemini | E1–E4 | Draft decision memo, explainer, X1 distance SQL, and AI log | None | Verified `sql/04_distance_extension.sql` locally in SQLite |

## Validation Note
- **Sources:** Synthetic dataset generated locally via unchanged `make_data.py` (`dark_stores.csv` and `orders_raw.csv`).
- **AI Usage:** Drafting helper for Python scripts, SQL queries, and Markdown structure.
- **Manual Checks:** Executed every script (`make_data.py`, `clean.py`, `analysis.py`, `pipeline.py`) and SQL file (`01_baseline.sql` to `04_distance_extension.sql`) locally and verified all checkpoints (`20,702` raw, `240` duplicates, `30` test, `20,432` clean, `660` cancelled, `19,772` delivered).
- **Changes Made:** Fixed README Markdown table formatting and added missing A4 section before finalizing Part E.
- **Analysis Limits:** Data is synthetic and lacks rider, traffic, weather, and staffing columns; all root causes remain labeled as hypotheses or "cause unknown."