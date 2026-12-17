# 📊 Data Dashboard Generator

Upload a CSV or Excel file and instantly get an interactive dashboard: auto-generated charts, data-quality checks, a cleaning toolkit, filters, and a custom chart builder. No code needed.

**Live demo:** _coming soon_

## Features

- **🚀 Auto dashboard**: detects column types (numeric, date, categorical) and suggests up to 6 relevant charts automatically
- **📋 Overview**: row/column counts, missing values, duplicate rows, numeric summary
- **🧹 Cleaning**: remove duplicates, fill or drop missing values (mean, median, mode, constant), change column types, drop columns, with a change log and one-click reset
- **📊 Chart builder**: bar, line, scatter, histogram, box and pie charts with your choice of X, Y, aggregation and colour
- **🔎 Sidebar filters**: numeric ranges, date ranges and category filters, plus a CSV download of the filtered data
- **🛡️ Validation**: friendly errors for unsupported, empty or oversized files (50 MB limit)

## Tech stack

Python · Streamlit · Pandas · Plotly · pytest · ruff · GitHub Actions

## Getting started

```bash
git clone https://github.com/gaikwadshubham994/data-dashboard-generator.git
cd data-dashboard-generator

python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac / Linux

pip install -r requirements.txt
streamlit run app.py
```

Try it with the files in `sample_data/` (`demo_sales.csv` has missing values and duplicates on purpose).

## Running the tests

```bash
python -m pytest -v
ruff check .
```

Tests run automatically on every push via GitHub Actions.

## Project structure

```
├── app.py              # Streamlit UI (tabs, sidebar)
├── src/
│   ├── loader.py       # file loading + validation
│   ├── analysis.py     # column types, KPIs, data quality
│   ├── cleaning.py     # data cleaning functions
│   ├── filters.py      # row filters
│   ├── charts.py       # Plotly chart builder
│   ├── dashboard.py    # auto-dashboard chart suggestions
│   └── ui.py           # theme / CSS
├── tests/              # pytest tests for every module
├── scripts/            # demo data generator
├── sample_data/        # demo CSV files
└── .github/workflows/  # CI
```

Logic lives in `src/` and is tested independently of the UI; `app.py` only wires it together.

## Roadmap

- [ ] AI-generated insights using a local LLM (Ollama)
- [ ] Date-aware trend charts (monthly / weekly grouping)
- [ ] Export the full dashboard as a PDF / HTML report

## Author

**Shubham Gaikwad**: [LinkedIn](https://www.linkedin.com/in/shubhamg8805/) · [GitHub](https://github.com/gaikwadshubham994)