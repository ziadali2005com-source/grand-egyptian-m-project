# Grand Egyptian Museum (GEM) - Visits Data Cleaning and Dashboard

Cleaning a 1,000-record visits dataset step by step, then drawing a dashboard with Python (pandas and matplotlib).

## Important: the data is simulated
Complete visit-by-visit records are not published, so the 1,000 records were generated for this exercise.
They are based on real GEM facts:
- Visit dates: October 2026
- Ticket prices in force before 1 November 2026 (Egyptian adult 200 EGP, foreign adult 1,570 EGP, etc.): egypttoday.com, deeparrival.com
- About 60% foreign and 40% Egyptian visitors: ouistarstravel.com

The errors in `gem_visits_raw.csv` were added on purpose.

## Files
- `gem_visits_raw.csv`: unclean data (1,000 rows)
- `clean.py`: cleaning in 9 steps
- `gem_visits_clean.csv`: clean data (988 rows)
- `cleaning_log.csv`: rows fixed in each step
- `charts.py`: draws and shows the dashboard and saves `dashboard.png`
- `requirements.txt`

## Run (VS Code terminal)
    pip install -r requirements.txt
    python clean.py
    python charts.py

## Cleaning steps
1. Remove duplicate rows (12)
2. Remove extra spaces and fix capitals (55)
3. Convert 4 date formats to YYYY-MM-DD (60)
4. Remove `EGP` text and commas from prices and totals (40)
5. Fill missing prices from the price list (10)
6. Fix missing or negative Tickets using Total / Price (15)
7. Fix missing or wrong Total using Tickets x Price (20)
8. Set missing Gallery and Payment_Method to `Unknown` (30), because they cannot be recovered
9. Final checks: no duplicates, no missing values, every total equals Tickets x Price
